"""Reconcile the checksummed regulatory corpus without republishing case metadata.

A source ID is scoped to its Parquet file; agency labels describe the collection,
not verified issuers. Publish row navigation, hashes, uniquely matched existing
source-note candidates and explicit statutory/constitutional citation evidence.
No raw regulatory titles, names, text or source URLs are exported.
"""
import argparse
import collections
import hashlib
import json
import re
import tempfile
from pathlib import Path
import pyarrow.parquet as pq
from import_structured_law import VERSION, BASE, fetch, aliases
from reconcile_instruments import (
    JURS, jurisdiction, title_info, group_key, REF_RE, CONST_RE, number,
    fingerprint, parse_note, txt
)
from gazette_evidence import AUTH, COMM, PUB, DEFER, APPOINT
from provision_review import read_jsonl

ROOT=Path("vault")
OUT=ROOT/"Legal Graph/Regulatory Evidence"
DATA=Path("data/regulatory-evidence")
AGENCIES={
    "cbic":r"\b(?:central board of indirect taxes(?: and customs)?|cbic|central board of excise and customs|cbec)\b",
    "cpcb":r"\b(?:central pollution control board|cpcb)\b",
    "dfs":r"\b(?:department of financial services|dfs)\b",
    "dgft":r"\b(?:directorate general of foreign trade|dgft)\b",
    "irdai":r"\b(?:insurance regulatory and development authority(?: of india)?|irdai|irda)\b",
    "law-commission":r"\b(?:law commission of india|law commission)\b",
    "mca":r"\b(?:ministry of corporate affairs|mca)\b",
    "moefcc":r"\b(?:ministry of environment(?: forest(?: and climate change)?)?|moefcc|moef)\b",
    "rbi":r"\b(?:reserve bank of india|rbi)\b",
    "sebi":r"\b(?:securities and exchange board of india|sebi)\b",
    "state-gst":r"\b(?:goods and services tax|gst|commercial taxes)\b",
    "trai":r"\b(?:telecom regulatory authority of india|trai)\b",
}
# Explicit normative instrument words, not generic 'Order' or report titles.
NORMATIVE=re.compile(r"\b(?:rules|regulations|master directions?|directions|circular|notification|guidelines|scheme|policy|bye-laws)\b",re.I)
CASE_TITLE=re.compile(r"\b(?:versus|vs\.?|v\.|in the matter of|show cause|adjudication order|penalty order|appeal no|complaint no|settlement order|recovery certificate)\b",re.I)
YEAR_END=re.compile(r"(?:^|[ ,(])((?:18|19|20)\d{2})[ ).,]*$")
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def write(p,s):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding="utf-8")
def dump(p,x):write(p,json.dumps(x,ensure_ascii=False,indent=2)+"\n")
def jsonl(p,items):write(p,"".join(json.dumps(x,ensure_ascii=False)+"\n" for x in items))
def norm(s):
    return " ".join(re.findall(r"[^\W_]+",txt(s).casefold(),re.UNICODE))
def label(s):
    return norm(re.sub(r"^\s*the\s+","",txt(s),flags=re.I))
def agency_matches(s):
    return {a for a,p in AGENCIES.items() if re.search(p,s,re.I)}
def yr(v):
    try:
        n=int(v)
        return n if 1700<=n<=2026 else None
    except (ValueError,TypeError):return None
def date_year(v):
    m=re.match(r"^((?:18|19|20)\d{2})-\d{2}-\d{2}$",txt(v))
    return int(m[1]) if m else None
def note_key(title,year):
    t=txt(title);m=YEAR_END.search(t);ty=int(m[1]) if m else None
    if ty and year and ty!=year:return None
    y=ty or year
    if not y or not t or not NORMATIVE.search(t) or CASE_TITLE.search(t):return None
    # Keep all punctuation-delimited words, years, identifiers and qualifiers.
    return y,label(t)
def region(title,meta,scope):
    if scope!="state-gst":return "central"
    # Require a single state mentioned explicitly in source metadata/title.
    s=norm(title+" "+meta)
    states={j for j in JURS-{"central"} if re.search(r"\b"+re.escape(j.replace("-"," "))+r"\b",s)}
    return next(iter(states)) if len(states)==1 else None
def locator(name,row):return {"release":VERSION,"file":name,"row_1_based":row}
def existing_index():
    idx=collections.defaultdict(set);stats=collections.Counter()
    for folder in ("Statutes","Additional Documents"):
        for p in sorted((ROOT/folder).rglob("*.md")):
            item=parse_note(p)
            if not item:continue
            m,_=item;stats["existing_notes_scanned"]+=1
            title=txt(m.get("title") or m.get("document_title"))
            j=jurisdiction(m.get("jurisdiction") or m.get("document_jurisdiction") or m.get("state"))
            if not j:continue
            # Only explicit year in title or source's year metadata; issuance
            # date is NOT assumed to be enactment year for a consolidated note.
            key=note_key(title,yr(m.get("year")))
            if not key:continue
            agencies=agency_matches(txt(m.get("issuing_authority"))+" "+title)
            if not agencies:continue
            rel=p.relative_to(ROOT).with_suffix("").as_posix()
            for a in agencies:
                idx[(a,j,*key)].add(rel)
            stats["eligible_existing_regulatory_notes"]+=1
    return idx,stats
def target_index():
    rows={}
    for g in read_jsonl(Path("data/legal-graph/instrument-candidates.jsonl")):
        k=(g["jurisdiction"],g["kind"],g["year"],g["title_key"])
        rows[k]=g
    return rows
def resolve(idx,j,title,y):
    if j is None:return None
    t,_,bad=title_info(title,y)
    if not t or bad:return None
    keys={k for k in (group_key(j,t),group_key("central",t)) if k in idx}
    if len(keys)!=1:return None
    g=idx[next(iter(keys))]
    return g["note"] if g["status"]=="identity_candidate" else None
def self_test():
    assert note_key("The Example Rules, 2020",2020)==note_key("Example Rules 2020",2020)
    assert note_key("Example Rules, 2020",2021) is None
    assert note_key("In the matter of X: notification 2020",2020) is None
    assert region("Telangana GST Rules","", "state-gst")=="telangana"
    assert region("GST Rules","", "state-gst") is None
    assert "rbi" in agency_matches("Reserve Bank of India")
def run():
    manifest=json.loads((ROOT/"Structured Law Sources/manifest.json").read_text())
    if manifest["version"]!=VERSION:raise ValueError("release mismatch")
    files={n:m for n,m in manifest["files"].items() if m["kind"]=="regulations"}
    if len(files)!=12 or sum(m["rows"] for m in files.values())!=554191:raise ValueError("regulatory baseline mismatch")
    existing,counts=existing_index();idx=target_index()
    backlog={r["source"] for r in read_jsonl(Path("data/provision-review/unresolved-review.jsonl"))}
    articles={p.stem.removeprefix("Article ").upper().replace("-",""):p.relative_to(ROOT).with_suffix("").as_posix()
              for p in (ROOT/"Constitution/Articles").glob("Article *.md")}
    recovered=set();matches=set();file_stats={};by_kind=collections.Counter()
    index=["# Regulatory source reconciliation","","Pinned regulatory source files include normative instruments, notifications, reports and potentially case-specific orders. Source IDs are not unique laws. Only hashes, row locators, numeric labels and existing note candidates are published. No raw case metadata or text is copied.",""]
    with tempfile.TemporaryDirectory() as td:
        for name,meta in sorted(files.items()):
            scope=meta["scope"];p=Path(td)/name;fetch(name,meta,p)
            pf=pq.ParquetFile(p);m=aliases(pf)
            cols=list(dict.fromkeys(v for k,v in m.items() if v and k in {"id","title","year","publisher","number","heading","body"}))
            instruments={};offset=0;st=collections.Counter();edges=[];dates=[];rows_index=[]
            for batch in pf.iter_batches(batch_size=2048,columns=cols):
                for row in batch.to_pylist():
                    offset+=1;ident=txt(row.get(m["id"]))
                    if not ident:raise ValueError("missing source ID")
                    item=instruments.setdefault(ident,{"titles":set(),"keys":set(),"regions":set(),"rows":[],"hashes":set()})
                    title=txt(row.get(m["title"]));publisher=txt(row.get(m["publisher"]));y=yr(row.get(m["year"]))
                    if title:item["titles"].add(sha(norm(title)))
                    j=region(title,publisher,scope);item["regions"].add(j)
                    key=note_key(title,y)
                    item["keys"].add(key)
                    raw_n=txt(row.get(m["number"]));n=number(raw_n)
                    body=txt(row.get(m["body"]));h=fingerprint(body) if body else None
                    item["rows"].append({"row":offset,"number":n,"text_sha256":h,"has_text":bool(body)})
                    if h:item["hashes"].add(h)
                    loc=locator(name,offset)
                    if not body:st["rows_without_text"]+=1;continue
                    seen=set()
                    for pattern,kind in ((REF_RE,"statutory_reference"),(AUTH,"explicit_delegated_authority_reference")):
                        for hit in pattern.finditer(body):
                            if pattern is AUTH:num,title_ref,y_ref=hit[1],hit[2],hit[3]
                            else:num,title_ref,y_ref=hit[2],hit[3],hit[4]
                            target=resolve(idx,j,title_ref,int(y_ref))
                            if not target:st["unresolved_"+kind]+=1;continue
                            k=(kind,target,num.upper())
                            if k in seen:continue
                            seen.add(k);edges.append({"source_locator":loc,"kind":kind,"target":target,"target_provision":num.upper(),"span_sha256":sha(hit.group()),"verification":"textual_reference_candidate"})
                    for hit in CONST_RE.finditer(body):
                        target=articles.get(hit[1].upper().replace("-",""))
                        k=("constitutional_reference",target)
                        if not target or k in seen:continue
                        seen.add(k);edges.append({"source_locator":loc,"kind":k[0],"target":target,"span_sha256":sha(hit.group()),"verification":"textual_reference_candidate"})
                    for pat,kind in ((COMM,"explicit_commencement_date"),(PUB,"publication_trigger"),(DEFER,"date_to_be_appointed"),(APPOINT,"appointed_date_notice_candidate")):
                        for hit in pat.finditer(body):
                            dates.append({"source_locator":loc,"kind":kind,"date_as_stated":hit[1] if hit.lastindex else None,"span_sha256":sha(hit.group()),"verification":"source_clause_candidate"})
            if offset!=meta["rows"] or len(instruments)!=meta["source_instruments"]:raise ValueError("source totals mismatch "+name)
            st["source_rows"]=offset;st["source_instrument_ids"]=len(instruments)
            catalogue=["# "+scope+" — regulatory evidence","","File: [checksummed source Parquet]("+BASE+name+"). Instrument labels below are anonymous hashes; source title and body remain in the original file.","","| Source ID hash | Source rows | Unique numbered rows | Existing-note candidate |","|---|---:|---:|---|"]
            link_notes=[]
            for ident,item in sorted(instruments.items()):
                ih=sha(name+"\0"+ident)[:24];freq=collections.Counter(r["number"] for r in item["rows"] if r["number"])
                simple=[r for r in item["rows"] if r["number"] and freq[r["number"]]==1 and r["has_text"]]
                candidates=set()
                if len(item["keys"])==1 and len(item["regions"])==1 and len(item["titles"])==1:
                    k=next(iter(item["keys"]));j=next(iter(item["regions"]))
                    if k and j:candidates=existing.get((scope,j,*k),set())
                target=next(iter(candidates)) if len(candidates)==1 else None
                if len(candidates)>1:st["ambiguous_existing_matches"]+=1
                if target:
                    st["instrument_match_candidates"]+=1;matches.add(target)
                if target and simple and target in backlog:
                    recovered.add(target);st["review_notes_with_candidate_navigation"]+=1
                st["unique_numbered_rows"]+=len(simple)
                st["duplicate_or_unnumbered_rows"]+=len(item["rows"])-len(simple)
                row_record={"source_id_hash":ih,"source_file":name,"title_hashes":sorted(item["titles"]),"rows":item["rows"],
                            "existing_note_candidate":target,"unique_numbered_rows":len(simple),"verification":"source_identity_candidate_not_legal_equivalence"}
                rows_index.append(row_record)
                link="—"
                if target:
                    rel="Legal Graph/Regulatory Evidence/Matches/"+scope+"/"+ih
                    lines=["# Regulatory source "+ih,"",f"[[{target}|Existing note candidate]]","",f"[Pinned source file]({BASE+name})","",
                           "Identity and provision numbers are candidates only. No claim of equivalent wording.","","| Unique provision number | Source row |","|---|---:|"]
                    lines.extend(f"| {r['number']} | {r['row']} |" for r in simple)
                    write(ROOT/(rel+".md"),"\n".join(lines)+"\n");link=f"[[{rel}|Compare]]";link_notes.append(rel)
                catalogue.append(f"| {ih} | {len(item['rows']):,} | {len(simple):,} | {link} |")
            # Deduplicate identical evidence records; validate target paths.
            edges=list({json.dumps(e,sort_keys=True):e for e in edges}.values())
            dates=list({json.dumps(e,sort_keys=True):e for e in dates}.values())
            for e in edges:
                if not (ROOT/(e["target"]+".md")).is_file():raise ValueError("missing target "+e["target"])
            st["relationship_candidates"]=len(edges);st["commencement_clause_candidates"]=len(dates)
            by_kind.update(e["kind"] for e in edges)
            jsonl(DATA/"rows"/(scope+".jsonl"),rows_index)
            jsonl(DATA/"relationships"/(scope+".jsonl"),edges)
            jsonl(DATA/"commencement"/(scope+".jsonl"),dates)
            rel="Legal Graph/Regulatory Evidence/Collections/"+scope
            pair=collections.Counter((e["target"],e["kind"]) for e in edges)
            catalogue.extend(["","## Referenced legal instruments and articles",""])
            catalogue.extend(f"- [[{t}]] — {k.replace('_',' ')} ({n:,} source-row evidence records)" for (t,k),n in sorted(pair.items()))
            write(ROOT/(rel+".md"),"\n".join(catalogue)+"\n")
            index.append(f"- [[{rel}|{scope}]] — {offset:,} rows; {len(instruments):,} source IDs; {st['instrument_match_candidates']:,} existing-note matches; {len(edges):,} citation candidates")
            file_stats[scope]=dict(st);counts.update(st);p.unlink()
            print(scope,dict(st),flush=True)
    counts["files_processed"]=len(files);counts["distinct_existing_note_candidates"]=len(matches)
    counts["prior_unresolved_review_notes"]=len(backlog)
    counts["additional_review_notes_with_navigation"]=len(recovered)
    counts["remaining_without_alternative_navigation"]=len(backlog-recovered)
    if counts["source_rows"]!=554191:raise ValueError("incomplete scan")
    dump(DATA/"recovered-review-note-paths.json",sorted(recovered))
    dump(DATA/"manifest.json",{"release":VERSION,"counts":dict(counts),"relationships_by_kind":dict(by_kind),"files":file_stats,
        "verification":"mechanical_regulatory_source_evidence_not_legal_validation"})
    index.extend(["","## Scan totals",""])
    index.extend(f"- {k.replace('_',' ')}: {v:,}" for k,v in sorted(counts.items()))
    write(OUT/"Index.md","\n".join(index)+"\n")
    print(json.dumps(dict(counts)),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");a=p.parse_args();self_test()
    if not a.self_test:run()
