"""Recover alternative statutory source navigation from existing corpus groups.

Normalise only documented jurisdiction aliases and explicit trailing jurisdiction
qualifiers. Keep amending titles, dates, and Act-number conflicts distinct.
No document is deleted, merged, or declared equivalent. Duplicate structured
labels are exposed as source-row locators, not verified sections.
"""
import argparse
import collections
import hashlib
import json
import re
import tempfile
from pathlib import Path
import pyarrow.parquet as pq
from import_structured_law import VERSION,BASE,fetch,aliases
from reconcile_instruments import JURS,jurisdiction,slug,title_info,parse_note,provision_path,HEAD_RE,ACT_NO,TYPES,number,fingerprint,txt
from provision_review import read_jsonl

ROOT=Path("vault")
OUT=ROOT/"Legal Graph/Statutory Recovery"
DATA=Path("data/statutory-recovery")
YEAR=re.compile(r"\b((?:18|19|20)\d{2})\b\s*$")
EXTRA_JUR={"state-odisha":"odisha","nct-delhi":"delhi","union-territory-of-delhi":"delhi","andaman-and-nicobar":"andaman-nicobar"}
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def write(p,s):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding="utf-8")
def dump(p,x):write(p,json.dumps(x,ensure_ascii=False,indent=2)+"\n")
def jsonl(p,items):write(p,"".join(json.dumps(x,ensure_ascii=False)+"\n" for x in items))
def safe(s):return txt(s).replace("|","/").replace("[","(").replace("]",")").replace("<","&lt;").replace(">","&gt;").replace("\n"," ")
def jnorm(v):
    k=slug(v)
    if k in EXTRA_JUR:return EXTRA_JUR[k]
    j=jurisdiction(v)
    if j:return j
    # Explicit formatting variants only; no geographical guesses.
    for prefix in ("state-of-","state-","union-territory-of-"):
        if k.startswith(prefix) and jurisdiction(k[len(prefix):]):return jurisdiction(k[len(prefix):])
    if k.endswith("-india") and jurisdiction(k[:-6]):return jurisdiction(k[:-6])
    return None
def clean_title(title,j):
    t=txt(title)
    # Remove an explicit parenthetical jurisdiction only if it agrees with
    # source metadata. Retain all amendment, adaptation and repeal qualifiers.
    m=re.search(r"\s*\(([^()]+)\)\s*$",t)
    if m and jnorm(m[1])==j:t=t[:m.start()].strip(" ,;")
    return t
def hint_year(meta,title):
    y=meta.get("year")
    if y:return y
    # An explicit title year is preferred. Do not substitute issue date for
    # enactment year; issuance and consolidation are distinct legal events.
    m=YEAR.search(title)
    return int(m[1]) if m else None
def identity(meta,path):
    j=jnorm(meta.get("jurisdiction") or meta.get("document_jurisdiction") or meta.get("state"))
    if not j:
        bits=path.split("/")
        j=jnorm(bits[1 if bits[0]=="Statutes" else 2])
    if not j:return None,"unknown_jurisdiction",None
    title=clean_title(meta.get("title") or meta.get("document_title"),j)
    hint=TYPES.get(txt(meta.get("kind") or meta.get("document_type")).casefold())
    # Compound Act/Rules and unspecified legislation remain unclassified unless
    # the title makes the class clear.
    t,n,conflict=title_info(title,hint_year(meta,title),hint)
    if not t:return None,"title_or_year_conflict" if conflict else "missing_identity",None
    if n and t[0]!="act":n=None
    return (j,*t),None,n
def source_meta(path):
    p=ROOT/(path+".md")
    item=parse_note(p)
    if not item:return None,None,None
    m,head=item;k,why,n=identity(m,path)
    nums=set()
    if n:nums.add(n)
    if k and k[1]=="act":
        # Act-number headings from the opening source area only.
        for hit in ACT_NO.finditer(head[:2500]):
            if int(hit[2])==k[2]:nums.add(int(hit[1]))
    return k,why,nums
def anchors(path):
    p=ROOT/(provision_path(path)+".md")
    if not p.is_file():return []
    s=p.read_text(encoding="utf-8")
    a=[m[1] for m in HEAD_RE.finditer(s)]
    c=collections.Counter(a)
    return [n for n in a if c[n]==1]
def self_test():
    assert jnorm("Andhra Pradesh, India")=="andhra-pradesh"
    assert clean_title("The Motor Vehicles Act, 1939 (Andaman and Nicobar Islands)","andaman-nicobar")=="The Motor Vehicles Act, 1939"
    assert clean_title("Companies (Amendment) Act, 2013","central")=="Companies (Amendment) Act, 2013"
    k,_,_=identity({"title":"The Example Act, 2000 (Odisha)","jurisdiction":"State of Odisha","kind":"act"},"Statutes/odisha/n")
    assert k==("odisha","act",2000,"example act")
def main():
    graph=list(read_jsonl(Path("data/legal-graph/instrument-candidates.jsonl")))
    backlog={x["source"]:x for x in read_jsonl(Path("data/provision-review/unresolved-review.jsonl"))}
    if len(backlog)!=10804:raise ValueError("review queue baseline mismatch")
    counts=collections.Counter();skips=collections.Counter()
    idx=collections.defaultdict(list);legacy={}
    conflicts=[]
    for g in graph:
        if g["status"]!="identity_candidate":
            conflicts.append(g);continue
        base=(g["jurisdiction"],g["kind"],g["year"],g["title_key"])
        idx[base].append(g)
        for old in g["existing_sources"]:
            legacy[old["note"]]=g
            k,_,_=source_meta(old["note"])
            if k and k!=base:idx[k].append(g)
    # Index existing strict provision notes even if the earlier identity graph
    # excluded a source due to a metadata alias.
    old_anchors=collections.defaultdict(list);cache={}
    for folder in ("Statutes","Additional Documents"):
        for p in sorted((ROOT/folder).rglob("*.md")):
            rel=p.relative_to(ROOT).with_suffix("").as_posix()
            if rel.endswith("/Index"):continue
            pp=ROOT/(provision_path(rel)+".md")
            if not pp.is_file():continue
            k,_,nums=source_meta(rel)
            if not k or len(nums or [])>1:continue
            a=anchors(rel)
            if a:old_anchors[k].append((rel,a,nums or set()))
    # Resolve unique normalized candidate group; reject collisions, including
    # conflicting Act-number metadata in either source.
    selected={};targets=collections.defaultdict(set)
    for path in sorted(backlog):
        k,why,nums=source_meta(path)
        if not k:skips[why or "unreadable_source"]+=1;continue
        if len(nums or [])>1:skips["conflicting_source_act_numbers"]+=1;continue
        groups={g["id"]:g for g in idx.get(k,[])}
        if path in legacy:groups[legacy[path]["id"]]=legacy[path]
        # If a title-normalized alias finds several groups, retain the
        # ambiguity instead of arbitrarily selecting a structured source.
        if len(groups)>1:skips["ambiguous_identity_groups"]+=1;continue
        g=next(iter(groups.values()),None)
        if g and nums and g["act_numbers"] and not (set(g["act_numbers"])&nums):
            skips["act_number_conflict"]+=1;continue
        old=[{"note":provision_path(n),"source_note":n,"numbers":a} for n,a,nn in old_anchors.get(k,[])
             if n!=path and not (nums and nn and nums.isdisjoint(nn))]
        if g:
            for o in g["existing_sources"]:
                rel=o["note"]
                if rel==path or any(x["source_note"]==rel for x in old):continue
                a=anchors(rel);nn=set(o.get("act_numbers") or [])
                if a and not(nums and nn and nums.isdisjoint(nn)):old.append({"note":provision_path(rel),"source_note":rel,"numbers":a})
        structured=g["structured_sources"] if g else []
        if not old and not structured:skips["no_alternative_source_candidate"]+=1;continue
        selected[path]={"identity_key":k,"candidate_id":g["id"] if g else None,"existing_provision_notes":old,"structured_sources":structured}
        for sr in structured:targets[(sr["file"],sr["id"])].add(path)
    release=json.loads((ROOT/"Structured Law Sources/manifest.json").read_text())
    files=sorted({f for f,_ in targets});records=collections.defaultdict(list)
    with tempfile.TemporaryDirectory() as td:
        for name in files:
            meta=release["files"][name];p=Path(td)/name;fetch(name,meta,p);pf=pq.ParquetFile(p);m=aliases(pf)
            cols=list(dict.fromkeys(v for k,v in m.items() if v and k in {"id","number","body"}));offset=0
            for batch in pf.iter_batches(batch_size=4096,columns=cols):
                for row in batch.to_pylist():
                    offset+=1;ident=txt(row.get(m["id"]));key=(name,ident)
                    if key not in targets:continue
                    body=txt(row.get(m["body"]));raw_num=txt(row.get(m["number"]))
                    records[key].append({"row_1_based":offset,"number":number(raw_num),"has_text":bool(body),"text_sha256":fingerprint(body) if body else None})
            if offset!=meta["rows"]:raise ValueError("row count mismatch")
            counts["structured_rows_scanned"]+=offset;p.unlink();print(name,offset,flush=True)
    # One compact note per original note; multiple source rows with identical
    # labels remain distinct. No copied statutory or personal text.
    recovered_strict=set();recovered_rows=set();out=[];jur=collections.defaultdict(list)
    for path,x in sorted(selected.items()):
        old=x["existing_provision_notes"];src=[]
        for r in x["structured_sources"]:
            key=(r["file"],r["id"]);rows=records[key]
            if len(rows)!=r["rows"]:raise ValueError("source instrument row count mismatch")
            freq=collections.Counter(y["number"] for y in rows if y["number"])
            src.append({"file":key[0],"id":key[1],"rows":rows,
                        "unique_numbered_text_rows":sum(bool(y["number"] and freq[y["number"]]==1 and y["has_text"]) for y in rows)})
        unique=sum(y["unique_numbered_text_rows"] for y in src)
        has_text=any(y["has_text"] for s in src for y in s["rows"])
        if old or unique:recovered_strict.add(path)
        elif has_text:recovered_rows.add(path)
        else:skips["matched_sources_without_usable_navigation"]+=1;continue
        rel="Legal Graph/Statutory Recovery/Notes/"+sha(path)[:24]
        lines=["# Alternative statutory source navigation","",f"[[{path}|Original source note]]","",
               "Candidate source identity only. The original text has not been repaired or merged.",""]
        for o in old:lines.extend([f"- [[{o['note']}|Alternative existing provision index]] — {len(o['numbers']):,} candidate anchors"])
        for s in src:
            lines.extend(["",f"## Structured source {safe(s['id'])}",f"[Pinned file]({BASE+s['file']})","",
                          f"{len(s['rows']):,} source rows; {s['unique_numbered_text_rows']:,} unique numbered text rows. Repeated labels and missing numbers are not section boundaries.","","| Label | Source row |","|---|---:|"])
            lines.extend(f"| {r['number'] or 'Unnumbered'} | {r['row_1_based']} |" for r in s["rows"] if r["has_text"])
        write(ROOT/(rel+".md"),"\n".join(lines)+"\n")
        out.append({"source":path,"note":rel,"identity_key":x["identity_key"],"candidate_id":x["candidate_id"],
                    "status":"alternative_provision_navigation" if path in recovered_strict else "alternative_source_row_navigation",
                    "existing_provision_notes":old,"structured_sources":src})
        jur[x["identity_key"][0]].append((path,rel))
    # Six prior Act-number conflicts remain explicit. Provide source-number
    # evidence by file/note rather than selecting a canonical number.
    conflict_index=["# Act-number conflict review","","Conflicting metadata requires review of the original instrument. No automatic merge is performed.",""]
    for g in conflicts:
        rel="Legal Graph/Statutory Recovery/Conflicts/"+g["id"].split(":")[-1]
        lines=["# "+safe(g["title_key"])+" — Act-number conflict","",f"[[{g['note']}|Existing candidate group]]","",
               "Conflicting numbers: "+", ".join(map(str,g["act_numbers"])),""]
        for x in g["existing_sources"]:
            lines.append(f"- [[{x['note']}]] — numbers as recorded: {', '.join(map(str,x.get('act_numbers',[]))) or 'unknown'}")
        for x in g["structured_sources"]:
            lines.append(f"- [Source Parquet]({BASE+x['file']}) — ID {safe(x['id'])}; reported numbers: {', '.join(map(str,x.get('act_numbers',[]))) or 'unknown'}")
        write(ROOT/(rel+".md"),"\n".join(lines)+"\n");conflict_index.append(f"- [[{rel}]]")
    write(OUT/"Act Number Conflicts.md","\n".join(conflict_index)+"\n")
    unresolved=set(backlog)-recovered_strict-recovered_rows
    jsonl(DATA/"recovered.jsonl",out);jsonl(DATA/"unresolved.jsonl",(backlog[x] for x in sorted(unresolved)))
    counts.update({"original_review_notes":len(backlog),"additional_provision_navigation_notes":len(recovered_strict),
                   "additional_source_row_only_notes":len(recovered_rows),"remaining_without_any_alternative_navigation":len(unresolved),
                   "remaining_without_alternative_provision_navigation":len(set(backlog)-recovered_strict),"act_number_conflict_groups_indexed":len(conflicts)})
    dump(DATA/"manifest.json",{"counts":dict(counts),"unresolved_reasons":dict(skips),"release":VERSION,
                               "verification":"candidate_source_navigation_not_legal_equivalence"})
    lines=["# Statutory source recovery","","Alternative source pointers, not repaired source wording or merged instruments.","",
           "- [[Legal Graph/Statutory Recovery/Act Number Conflicts|Act-number conflict review]]",""]
    lines.extend(f"- {k.replace('_',' ')}: {v:,}" for k,v in sorted(counts.items()))
    for j,items in sorted(jur.items()):
        rel="Legal Graph/Statutory Recovery/Jurisdictions/"+j
        write(ROOT/(rel+".md"),"# "+j+"\n\n"+"\n".join(f"- [[{n}|Alternative]] — [[{p}|Original]]" for p,n in items)+"\n")
        lines.append(f"- [[{rel}|{j}]] — {len(items):,} notes")
    write(OUT/"Index.md","\n".join(lines)+"\n")
    print(dict(counts),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");a=p.parse_args();self_test()
    if not a.self_test:main()
