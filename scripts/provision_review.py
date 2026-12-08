"""Compare provision candidates without conflating wording or legal versions.

Use the previously checksummed release and exact row/heading locators.
Recover structured provision navigation for old source notes in the review
queue. Do not overwrite damaged notes or infer equivalence from similarity.
"""
import argparse
import collections
import functools
import hashlib
import json
import re
import tempfile
import unicodedata
from pathlib import Path
import pyarrow.parquet as pq
from import_structured_law import VERSION, BASE, fetch, aliases
from reconcile_instruments import HEAD_RE, fingerprint, number

ROOT=Path("vault")
OUT=ROOT/"Legal Graph/Provision Review"
DATA=Path("data/provision-review")
GRAPH=Path("data/legal-graph")
def read_jsonl(p):
    for l in p.read_text(encoding="utf-8").splitlines():
        if l.strip():yield json.loads(l)
def write(p,s):
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding="utf-8")
def dump(p,x):write(p,json.dumps(x,ensure_ascii=False,indent=2)+"\n")
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def norm(s):return " ".join(unicodedata.normalize("NFC",s or "").split())
def esc(s):return norm(s).replace("|","/").replace("[","(").replace("]",")").replace("<","&lt;").replace(">","&gt;")
def layout(s):
    # Preserve words, digits, parentheses and punctuation, normalize only
    # explicitly selected typography and whitespace. No OCR spelling repair.
    s=norm(s).translate(str.maketrans({"“":'"',"”":'"',"‘":"'","’":"'","–":"-","—":"-","\u00ad":"","\ufb01":"fi","\ufb02":"fl"}))
    return re.sub(r"\s*([,.;:()\[\]])\s*",r"\1",s)
def strip_heading(s,n,heading):
    s=norm(s)
    s=re.sub(r"^(?:(?:section|rule|regulation)\s+)?"+re.escape(n)+r"\s*[.)]\s+", "",s,count=1,flags=re.I)
    h=norm(heading).rstrip(".:—–- ").strip()
    if len(h)>3:
        m=re.match(re.escape(h)+r"(?:\s*[.:—–-]+\s*|\s+|$)",s,re.I)
        if m:s=s[m.end():]
    return s.strip()
def compare(old,new,n,heading):
    if not old or not new:return "missing_text",None
    if norm(old)==norm(new):return "exact_normalized_text",1.0
    a,b=strip_heading(old,n,heading),strip_heading(new,n,heading)
    if not a or not b:return "heading_only_or_missing_body",None
    if a==b:return "equal_after_known_heading_removed",1.0
    aa,bb=layout(a),layout(b)
    if aa==bb:return "equal_after_layout_normalization",1.0
    ta=re.findall(r"\w+|[^\w\s]",aa.casefold(),re.UNICODE)
    tb=re.findall(r"\w+|[^\w\s]",bb.casefold(),re.UNICODE)
    if not ta or not tb:return "missing_text",None
    short,long=sorted((aa,bb),key=len)
    # Containment does NOT prove equivalent full provisions.
    if len(short)>=80 and short in long:return "contained_text_review",round(len(short)/len(long),4)
    ca,cb=collections.Counter(ta),collections.Counter(tb)
    similarity=2*sum((ca&cb).values())/(len(ta)+len(tb))
    nums_a=re.findall(r"\d+",aa);nums_b=re.findall(r"\d+",bb)
    if similarity>=.95 and nums_a!=nums_b:kind="high_overlap_numeric_difference_review"
    elif similarity>=.95:kind="high_overlap_review"
    elif similarity>=.70:kind="partial_overlap_review"
    else:kind="different_text_review"
    return kind,round(similarity,4)
@functools.lru_cache(maxsize=512)
def parts(note):
    p=ROOT/(note+".md")
    if not p.is_file():raise ValueError("missing provision note "+note)
    s=p.read_text(encoding="utf-8");ms=list(HEAD_RE.finditer(s))
    freq=collections.Counter(m[1] for m in ms)
    return {m[1]:s[m.end():ms[i+1].start() if i+1<len(ms) else len(s)].split("\n**Citation candidates**",1)[0].strip()
            for i,m in enumerate(ms) if freq[m[1]]==1}
def self_test():
    assert compare("2. Definitions.— A B.","A B.","2","Definitions")[0]=="equal_after_known_heading_removed"
    assert compare("A  B","A B","2","")[0]=="exact_normalized_text"
    assert compare("The amount is 100.","The amount is 200.","2","")[0]!="equal_after_layout_normalization"
    assert compare("A “person” .","A \"person\".","1","")[0]=="equal_after_layout_normalization"
def run():
    prior=json.loads((GRAPH/"manifest.json").read_text())
    release=json.loads((ROOT/"Structured Law Sources/manifest.json").read_text())
    if release["version"]!=VERSION or prior["release"]!=VERSION:raise ValueError("release mismatch")
    backlog={r["source"]:r for r in read_jsonl(Path("data/third-pass-coverage.jsonl")) if r["status"]=="source_review"}
    expected=json.loads(Path("data/third-pass-manifest.json").read_text())["targeted_requiring_review"]
    if len(backlog)!=expected:raise ValueError("review queue count mismatch")
    groups={};targets=collections.defaultdict(dict)
    for g in read_jsonl(GRAPH/"instrument-candidates.jsonl"):
        if g["status"]!="identity_candidate" or not g["structured_sources"]:continue
        matched=sorted({x["note"] for x in g["existing_sources"] if x["note"] in backlog})
        if not matched:continue
        groups[g["id"]]={"group":g,"backlog":matched,"sources":{}}
        for s in g["structured_sources"]:
            key=(s["file"],s["id"])
            if key in targets:raise ValueError("source ID belongs to multiple groups")
            targets[key]=g["id"]
    by_file=collections.defaultdict(dict)
    for p in sorted((GRAPH/"provision-matches").glob("*.jsonl")):
        for rec in read_jsonl(p):
            loc=rec["source_locator"];n=loc["row_1_based"]
            if loc["release"]!=VERSION or n in by_file[loc["file"]]:raise ValueError("invalid or duplicate row locator")
            by_file[loc["file"]][n]=rec
    target_files=sorted(set(by_file)|{f for f,_ in targets})
    counts=collections.Counter();quality=collections.Counter();classified_by_scope=collections.defaultdict(list)
    with tempfile.TemporaryDirectory() as td:
        for f in target_files:
            meta=release["files"][f];p=Path(td)/f;fetch(f,meta,p);pf=pq.ParquetFile(p)
            m=aliases(pf);cols=list(dict.fromkeys(v for k,v in m.items() if v and k in {"id","number","heading","body"}))
            if not m["body"]:raise ValueError("missing structured text column")
            offset=0
            for batch in pf.iter_batches(batch_size=2048,columns=cols):
                for row in batch.to_pylist():
                    offset+=1;ident=str(row.get(m["id"]) or "").strip()
                    body=str(row.get(m["body"]) or "");heading=str(row.get(m["heading"]) or "")
                    rawnum=str(row.get(m["number"]) or "").strip()
                    if rec:=by_file[f].get(offset):
                        if rec["source_instrument_id"]!=ident:raise ValueError("instrument mismatch")
                        if body and fingerprint(body)!=rec["structured_text_sha256_nfc_whitespace"]:raise ValueError("structured text fingerprint mismatch")
                        out=[]
                        for match in rec["matches"]:
                            target=match["target"];note,_,n=target.partition("#Provision ")
                            old=parts(note).get(n)
                            if old is None or fingerprint(old)!=match["existing_chunk_sha256_nfc_whitespace"]:raise ValueError("old text fingerprint changed: "+target)
                            klass,score=compare(old,body,n,heading);quality[klass]+=1
                            out.append({"target":target,"classification":klass,"token_overlap_or_containment_ratio":score,
                                        "existing_sha256":match["existing_chunk_sha256_nfc_whitespace"]})
                        counts["source_rows_compared"]+=1;counts["anchor_pairs_compared"]+=len(out)
                        classified_by_scope[meta["scope"]].append({"source":rec["source"],"source_locator":rec["source_locator"],
                            "source_instrument_id":ident,"number":rec["number"],"structured_sha256":rec["structured_text_sha256_nfc_whitespace"],"matches":out})
                    if gid:=targets.get((f,ident)):
                        item=groups[gid]["sources"].setdefault((f,ident),[])
                        item.append({"row":offset,"number":number(rawnum),"has_text":bool(body.strip()),"text_sha256":fingerprint(body) if body.strip() else None})
            if offset!=meta["rows"]:raise ValueError("row count mismatch")
            p.unlink();print(f,offset,flush=True)
    if counts["anchor_pairs_compared"]!=prior["counts"]["number_anchor_matches"]:raise ValueError("anchor comparison count mismatch")
    if counts["source_rows_compared"]!=prior["counts"]["structured_rows_with_existing_number_candidate"]:raise ValueError("comparison source row count mismatch")
    for scope,rows in sorted(classified_by_scope.items()):
        write(DATA/"comparisons"/(scope+".jsonl"),"".join(json.dumps(x,ensure_ascii=False)+"\n" for x in rows))
    # Public source-number navigation: every row kept with locator/hash, but
    # only simple labels that occur once and have text are called navigable.
    by_jur=collections.defaultdict(list);queue=[];recovered=set()
    for gid,x in sorted(groups.items()):
        g=x["group"];notes=x["backlog"];j=g["jurisdiction"]
        rel="Legal Graph/Provision Review/Recovery/"+j+"/"+gid.split(":")[-1]
        recs=[];lines=["# "+esc(g["title_key"])+" — alternative source navigation","",
            "[["+g["note"]+"|Instrument candidate group]]","","Candidate alternative sources for damaged or unparsed notes. No text has been replaced or merged.","","## Existing source-review notes",""]
        lines.extend("- [["+n+"]]" for n in notes)
        usable=False
        for (f,ident),rows in sorted(x["sources"].items()):
            freq=collections.Counter(r["number"] for r in rows if r["number"])
            simple=[r for r in rows if r["number"] and freq[r["number"]]==1 and r["has_text"]]
            usable|=bool(simple);counts["structured_rows_indexed_for_review"]+=len(rows)
            counts["unique_numbered_rows_for_review"]+=len(simple)
            counts["ambiguous_or_unnumbered_rows_for_review"]+=len(rows)-len(simple)
            lines.extend(["","## Structured source "+esc(ident),"",f"[Source file]({BASE+f}) — {len(rows):,} source rows, {len(simple):,} unique simple labels with text.","",
                          "| Provision label | 1-based Parquet row |","|---|---:|"])
            for rr in simple:lines.append(f"| {rr['number']} | {rr['row']} |")
            recs.append({"file":f,"id":ident,"rows":rows,"unique_simple_labels":len(simple)})
        if usable:
            recovered.update(notes);counts["review_groups_with_number_navigation"]+=1
            write(ROOT/(rel+".md"),"\n".join(lines)+"\n")
            by_jur[j].append((rel,g["title_key"],len(notes)))
        else:counts["review_groups_without_number_navigation"]+=1
        queue.append({"candidate_id":gid,"existing_review_notes":notes,"status":"alternative_number_navigation" if usable else "no_unique_number_navigation",
                      "note":rel if usable else None,"sources":recs})
    counts["original_review_backlog"]=len(backlog)
    counts["review_notes_with_alternative_number_navigation"]=len(recovered)
    counts["review_notes_without_alternative_number_navigation"]=len(set(backlog)-recovered)
    write(DATA/"recovery-queue.jsonl","".join(json.dumps(x,ensure_ascii=False)+"\n" for x in queue))
    write(DATA/"unresolved-review.jsonl","".join(json.dumps(backlog[n],ensure_ascii=False)+"\n" for n in sorted(set(backlog)-recovered)))
    lines=["# Provision review and alternative source recovery","","Original source notes are preserved. Number matches and similarity classes do not establish legal equivalence. Comparisons use pinned row and heading hashes.","","## Text comparison results",""]
    for k,v in sorted(quality.items()):lines.append(f"- {k.replace('_',' ')}: {v:,}")
    lines.extend(["","## Alternative source navigation","",f"- Original statutory review queue: {len(backlog):,}",f"- Notes with alternative uniquely numbered source rows: {len(recovered):,}",f"- Remaining without this form of navigation: {len(set(backlog)-recovered):,}",""])
    for j,items in sorted(by_jur.items()):
        rel="Legal Graph/Provision Review/Jurisdictions/"+j
        write(ROOT/(rel+".md"),"# "+j+"\n\n"+"\n".join(f"- [[{p}|{esc(label)}]] — {n} original review notes" for p,label,n in items)+"\n")
        lines.append(f"- [[{rel}|{j}]] — {len(items):,} instrument groups")
    lines.extend(["","Review evidence: data/provision-review/. Full text is available from the pinned source files or private importer.",""])
    write(OUT/"Index.md","\n".join(lines))
    result={"release":VERSION,"counts":dict(counts),"comparison_classes":dict(quality),
            "verification":"mechanical_source_comparison_not_legal_equivalence"}
    dump(DATA/"manifest.json",result);print(json.dumps(result),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");a=p.parse_args();self_test()
    if not a.self_test:run()
