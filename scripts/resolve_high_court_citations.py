"""Resolve High Court reporter mentions against the imported eSCR metadata.

Uses the same pinned row groups and reporter parser as precedent_evidence.py.
Exports only court/year and metadata-reference aggregates; no individual High
Court case metadata or text. A citation-key match is not verified precedent.
"""
import argparse
import collections
import json
import os
from pathlib import Path
import pyarrow.parquet as pq
from precedent_evidence import REV,HC,hits,sha,year,fsopen,parse_loc,local_cues
from index_high_courts import classify

DATA=Path("data/citation-resolution");OUT=Path("vault/Judgments/Precedent Evidence")
def write(p,s):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding="utf-8")
def dump(p,d):write(p,json.dumps(d,ensure_ascii=False,indent=2)+"\n")
def jsonl(p,d):write(p,"".join(json.dumps(x,ensure_ascii=False)+"\n" for x in d))
def load_index():
    p=Path(os.environ.get("CITATION_INDEX_PATH",str(DATA/"citation-index.json")))
    raw=p.read_text();m=json.loads(raw)
    if m["revision"]!=REV or not m["keys"]:raise ValueError("missing pinned citation metadata index")
    return m["keys"],sha(raw)
def scan(split,shard,shards,out):
    idx,index_hash=load_index();stats=collections.Counter();groups=collections.Counter();refs=collections.Counter();targets=collections.Counter()
    with fsopen("high_courts",split) as f:
        pf=pq.ParquetFile(f);base=0
        for g in range(pf.num_row_groups):
            size=pf.metadata.row_group(g).num_rows
            if g%shards!=shard:base+=size;continue
            offset=base
            for b in pf.iter_batches(row_groups=[g],batch_size=512,columns=["year","court_name","court_code","full_text"]):
                for row in b.to_pylist():
                    court,_=classify(row);y=year(row.get("year"));yr=str(y or "Unknown")
                    stats["rows_scanned"]+=1;groups[(court,yr,"rows")]+=1
                    body=row.get("full_text") or "";keys={k for _,_,k,_ in hits(body)}
                    if keys:stats["citation_bearing_rows"]+=1;groups[(court,yr,"citation_bearing_rows")]+=1
                    seen=set()
                    for k in keys:
                        stats["citation_mentions"]+=1;groups[(court,yr,"citation_mentions")]+=1
                        h=sha(k);m=idx.get(h)
                        if not m:stats["no_unique_metadata_key"]+=1;continue
                        if y and m["target_year"] and m["target_year"]>y:
                            stats["chronology_conflicts"]+=1;continue
                        stats["resolved_citation_mentions"]+=1;groups[(court,yr,"resolved_citation_mentions")]+=1
                        refs[(court,yr,h)]+=1
                        target=(m["metadata_locator"]["year"],m["metadata_locator"]["row_1_based"])
                        seen.add(target)
                        if m.get("target"):stats["mentions_with_pinned_row_candidate"]+=1
                    if seen:stats["rows_with_resolved_citations"]+=1;groups[(court,yr,"rows_with_resolved_citations")]+=1
                    for m in seen:targets[(court,yr,*m)]+=1;stats["distinct_source_row_to_metadata_pairs"]+=1
                    offset+=1
            if offset!=base+size:raise ValueError("row group mismatch")
            base+=size
            if g%20==shard:print(split,shard,g,stats["rows_scanned"],flush=True)
    dump(out,{"revision":REV,"citation_index_sha256":index_hash,"split":split,"shard":shard,"shards":shards,"counts":dict(stats),
              "groups":[[*k,n] for k,n in groups.items()],"reporter_refs":[[*k,n] for k,n in refs.items()],"metadata_targets":[[*k,n] for k,n in targets.items()]})
def combine(folder):
    idx,index_hash=load_index();stats=collections.Counter();seen=set();splits=collections.Counter();groups=collections.Counter();refs=collections.Counter();targets=collections.Counter()
    for p in sorted(folder.glob("*.json")):
        r=json.loads(p.read_text());k=(r["split"],r["shard"])
        if r["revision"]!=REV or r["citation_index_sha256"]!=index_hash or k in seen:raise ValueError("inconsistent source revision, index or shard")
        seen.add(k);stats.update(r["counts"]);splits[r["split"]]+=r["counts"]["rows_scanned"]
        for c,y,k,n in r["groups"]:groups[(c,y,k)]+=n
        for c,y,h,n in r["reporter_refs"]:refs[(c,y,h)]+=n
        for c,y,ty,tr,n in r["metadata_targets"]:targets[(c,y,ty,tr)]+=n
    if len(seen)!=12 or dict(splits)!=HC:raise ValueError("incomplete HC coverage")
    if sum(refs.values())!=stats["resolved_citation_mentions"]:raise ValueError("reporter totals mismatch")
    if sum(targets.values())!=stats["distinct_source_row_to_metadata_pairs"]:raise ValueError("metadata target totals mismatch")
    old=json.loads(Path("data/precedent-evidence/hc-manifest.json").read_text())
    if stats["citation_mentions"]!=old["counts"]["source_row_citation_candidates"]:raise ValueError("reporter candidate baseline mismatch")
    # Choose a preferred reporter label for each metadata record; keep all
    # parallel citation keys in the source index.
    meta={}
    for h,m in idx.items():
        k=(m["metadata_locator"]["year"],m["metadata_locator"]["row_1_based"])
        old_label=meta.get(k)
        label=m["citation"]
        rank=lambda s: (0 if " INSC " in s else 1 if " SCR " in s else 2 if " SCC " in s else 3,s)
        if not old_label or rank(label)<rank(old_label["citation"]):meta[k]={"citation":label,"target":m.get("target")}
    jsonl(DATA/"high-court-resolved-targets.jsonl",({"court":c,"source_year":y,"metadata_locator":{"year":ty,"row_1_based":tr},
           "citation":meta[(ty,tr)]["citation"],"target_pinned_row":meta[(ty,tr)]["target"],"source_row_mentions":n,"verification":"metadata_reference_candidate"} for (c,y,ty,tr),n in sorted(targets.items())))
    jsonl(DATA/"high-court-reporter-refs.jsonl",({"court":c,"source_year":y,"citation_key_sha256":h,"citation":idx[h]["citation"],"count":n} for (c,y,h),n in sorted(refs.items())))
    courts=sorted({c for c,_,_ in groups});stats["courts"]=len(courts);stats["distinct_metadata_target_records"]=len({(ty,tr) for _,_,ty,tr in targets})
    lines=["# High Court citation metadata resolution","","All 14,600,029 pinned source rows scanned. Explicit Supreme Court reporter mentions joined to uniquely matching eSCR-derived metadata keys. No judgment text or High Court case identity exported; matches are not verified precedent.",""]
    lines.extend(f"- {k.replace('_',' ')}: {v:,}" for k,v in sorted(stats.items()))
    lines.extend(["","| Court | Source rows | Citation mentions | Metadata-resolved mentions |","|---|---:|---:|---:|"])
    for c in courts:
        count=lambda kind:sum(n for (cc,y,k),n in groups.items() if cc==c and k==kind)
        lines.append(f"| {c} | {count('rows'):,} | {count('citation_mentions'):,} | {count('resolved_citation_mentions'):,} |")
    write(OUT/"High Court Citation Metadata Resolution.md","\n".join(lines)+"\n")
    dump(DATA/"hc-manifest.json",{"revision":REV,"citation_index_sha256":index_hash,"counts":dict(stats),"split_rows":dict(splits),
                                 "verification":"aggregate_reporter_metadata_candidate_matches_not_legal_precedent"})
    print(dict(stats),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--split",choices=list(HC));p.add_argument("--shard",type=int,default=0);p.add_argument("--shards",type=int,default=1)
    p.add_argument("--out",type=Path);p.add_argument("--combine",type=Path);a=p.parse_args()
    if a.combine:combine(a.combine)
    else:
        if not a.split or not a.out or not 0<=a.shard<a.shards:p.error("invalid shard parameters")
        scan(a.split,a.shard,a.shards,a.out)
