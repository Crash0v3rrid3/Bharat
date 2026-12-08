"""Scan the pinned High Court dataset in row-group shards; export only citation aggregates."""
import argparse
import collections
import json
import re
from pathlib import Path
from huggingface_hub import HfFileSystem
import pyarrow.parquet as pq
DATASET="overthelex/indian-court-decisions"
REV="30e604222ae94c9881dd42626b2cd07294cf1e56"
REF=re.compile(r"\barticle\s+(\d{1,3}[A-Z-]{0,5})(?:\s*\([^)]{1,12}\))*\s+of\s+(?:the\s+)?constitution\b",re.I)
def scan(split,shard,shards,out):
    fs=HfFileSystem()
    path=f"datasets/{DATASET}@{REV}/high_courts/{split}.parquet"
    valid={p.stem.removeprefix("Article ").upper().replace("-",""):p.stem.removeprefix("Article ") for p in Path("vault/Constitution/Articles").glob("Article *.md")}
    counts=collections.Counter();links=collections.Counter();scanned=0;linked=0
    with fs.open(path,"rb",block_size=8*1024*1024,cache_type="readahead") as f:
        pf=pq.ParquetFile(f)
        for g in range(shard,pf.num_row_groups,shards):
            for batch in pf.iter_batches(row_groups=[g],batch_size=1024,columns=["court_name","year","full_text"]):
                for r in batch.to_pylist():
                    court=str(r["court_name"] or "Unknown")
                    year=str(r["year"] or "Unknown")
                    key=(court,year);counts[key]+=1;scanned+=1
                    articles={valid[a] for m in REF.finditer(r.get("full_text") or "") if (a:=m.group(1).upper().replace("-","")) in valid}
                    if articles:linked+=1
                    for article in articles:links[(court,year,article)]+=1
            if g%20==shard:print(split,shard,g,scanned,flush=True)
    result=dict(split=split,shard=shard,shards=shards,scanned=scanned,linked=linked,
                groups=[[c,y,n] for (c,y),n in counts.items()],
                citations=[[c,y,a,n] for (c,y,a),n in links.items()])
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result),encoding="utf-8")
def combine(inputs):
    expected={"train":11682776,"validation":1459319,"test":1457934}
    seen=set();counts=collections.Counter();links=collections.Counter();splits=collections.Counter();linked=0
    for p in sorted(inputs.rglob("*.json")):
        r=json.loads(p.read_text());key=(r["split"],r["shard"])
        if key in seen:raise ValueError(f"duplicate shard {key}")
        seen.add(key);splits[r["split"]]+=r["scanned"];linked+=r["linked"]
        for c,y,n in r["groups"]:counts[(c,y)]+=n
        for c,y,a,n in r["citations"]:links[(c,y,a)]+=n
    if dict(splits)!=expected:raise ValueError(f"incomplete splits: {splits}")
    if len(seen)!=12:raise ValueError(f"expected 12 shards, found {len(seen)}")
    root=Path("vault/Judgments/High Courts");root.mkdir(parents=True,exist_ok=True)
    courtmap=collections.defaultdict(list)
    for (c,y),n in counts.items():courtmap[c].append((y,n))
    title="# High Courts — constitutional citation index\n\nSource: "+DATASET+" at revision "+REV+" (CC BY 4.0). Aggregate counts, not case text or holdings.\n\n"
    by_group=collections.defaultdict(list)
    for (c,y,a),n in links.items():by_group[(c,y)].append((a,n))
    for c,years in sorted(courtmap.items()):
        slug=re.sub(r"[^a-z0-9]+","-",c.lower()).strip("-")
        title+=f"- [[Judgments/High Courts/{slug}|{c}]] ({sum(n for y,n in years):,} records)\n"
        body=f"# {c}\n\n[[Judgments/High Courts/Index|All High Courts]]\n\n"
        for y,n in sorted(years):
            body+=f"## {y}\n\n{n:,} source records.\n\n"
            for a,nn in sorted(by_group[(c,y)]):
                body+=f"- [[Constitution/Articles/Article {a}|Article {a}]]: {nn:,} records\n"
            body+="\n"
        (root/(slug+".md")).write_text(body,encoding="utf-8")
    (root/"Index.md").write_text(title,encoding="utf-8")
    (root/"manifest.json").write_text(json.dumps(dict(records_scanned=sum(splits.values()),splits=dict(splits),records_with_citations=linked,citation_candidates=sum(links.values()),court_labels=len(courtmap),revision=REV,verification="aggregate_textual_mentions"),indent=2)+"\n")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--split",choices=["train","test","validation"]);p.add_argument("--shard",type=int,default=0);p.add_argument("--shards",type=int,default=1);p.add_argument("--out",type=Path);p.add_argument("--combine",type=Path);a=p.parse_args()
    if a.combine:combine(a.combine)
    else:scan(a.split,a.shard,a.shards,a.out)
