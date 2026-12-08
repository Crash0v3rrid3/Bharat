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

# Upstream Dattam Labs court-codes table (STATE~COURT):
# https://github.com/vanga/indian-high-court-judgments#court-codes
CODES = {
    "9~13":"Allahabad", "27~1":"Bombay", "19~16":"Calcutta",
    "18~6":"Gauhati", "36~29":"Telangana", "28~2":"Andhra Pradesh",
    "22~18":"Chhattisgarh", "7~26":"Delhi", "24~17":"Gujarat",
    "2~5":"Himachal Pradesh", "1~12":"Jammu and Kashmir", "20~7":"Jharkhand",
    "29~3":"Karnataka", "32~4":"Kerala", "23~23":"Madhya Pradesh",
    "14~25":"Manipur", "17~21":"Meghalaya", "21~11":"Orissa",
    "3~22":"Punjab and Haryana", "8~9":"Rajasthan", "11~24":"Sikkim",
    "16~20":"Tripura", "5~15":"Uttarakhand", "33~10":"Madras", "10~8":"Patna",
}
def norm(value):
    return re.sub(r"[^a-z0-9]+", " ", str(value or "").lower().replace("&"," and ")).strip()

ALIASES = {v: [v] for v in CODES.values()}
ALIASES["Jammu and Kashmir"] += ["Jammu Kashmir", "Jammu Kashmir and Ladakh", "Jammu and Kashmir and Ladakh"]
ALIASES["Orissa"] += ["Odisha"]
ALIASES["Gauhati"] += ["Guwahati"]
ALIASES["Telangana"] += ["State of Telangana"]
ALIASES["Andhra Pradesh"] += ["State of Andhra Pradesh"]
ALIASES["Uttarakhand"] += ["Uttaranchal"]
ALIASES["Chhattisgarh"] += ["Chattisgarh"]
# Only exact whitelist matches from metadata. Never emit raw source labels.
NAMES = {}
for label, variants in ALIASES.items():
    for v in variants:
        for s in [v, v+" High Court", "High Court of "+v, "High Court for "+v,
                  "High Court of Judicature at "+v, "High Court at "+v,
                  "High Court for the "+v, "High Court of the "+v]:
            NAMES[norm(s)] = label

def classify(row):
    name=NAMES.get(norm(row.get("court_name")))
    raw_code=str(row.get("court_code") or "").strip().replace("_","~")
    code=CODES.get(raw_code)
    if name and code and name != code:
        return "Unknown", "metadata_conflict"
    if name: return name, "court_name"
    if code: return code, "documented_court_code"
    # Fallback: only explicit court caption at the very beginning; no party names,
    # case identifiers, or arbitrary matched text are ever stored or logged.
    body=row.get("full_text") or ""
    candidates=set()
    for line in body[:900].splitlines()[:10]:
        s=norm(line)
        if not s or len(s)>120: continue
        s=re.sub(r"^in the ", "", s)
        s=re.sub(r"^the ", "", s)
        if "high court" not in s: continue
        if s in NAMES:
            candidates.add(NAMES[s]); continue
        for prefix in ("high court of judicature at ", "high court of ", "high court at ",
                       "high court for the ", "high court for "):
            if not s.startswith(prefix): continue
            rest=s[len(prefix):]
            # Only established bench suffixes after an exact court name.
            for label, variants in ALIASES.items():
                for alias in variants:
                    if rest==norm(alias) or re.fullmatch(re.escape(norm(alias))+r" (?:at [a-z ]{2,40}|(?:[a-z ]{2,40} )?bench)",rest):
                        candidates.add(label)
    if len(candidates)==1: return next(iter(candidates)), "caption_candidate"
    return "Unknown", "ambiguous_caption" if candidates else "unresolved"

def self_test():
    assert classify({"court_code":"27_1"}) == ("Bombay","documented_court_code")
    assert classify({"court_name":"High Court for State of Telangana"}) == ("Telangana","court_name")
    assert classify({"court_name":"Madras High Court","court_code":"27~1"}) == ("Unknown","metadata_conflict")
    assert classify({"full_text":"IN THE HIGH COURT OF JUDICATURE AT BOMBAY\nCase details"}) == ("Bombay","caption_candidate")
    assert classify({"full_text":"The Supreme Court referred to Madras High Court."})[0] == "Unknown"
    assert classify({"court_code":"1"})[0] == "Unknown"
    assert classify({"full_text":"IN THE HIGH COURT OF DELHI\nIN THE HIGH COURT OF BOMBAY"})[0] == "Unknown"

def probe():
    self_test()
    fs=HfFileSystem()
    methods=collections.Counter(); courts=collections.Counter(); fields=collections.Counter()
    for split in ("test","validation","train"):
        path=f"datasets/{DATASET}@{REV}/high_courts/{split}.parquet"
        with fs.open(path,"rb",block_size=8*1024*1024,cache_type="readahead") as f:
            pf=pq.ParquetFile(f)
            for g in sorted({0,pf.num_row_groups//2,pf.num_row_groups-1}):
                batch=next(pf.iter_batches(row_groups=[g],batch_size=128,columns=["court_name","court_code","year","full_text"]))
                for row in batch.to_pylist():
                    label,method=classify(row);methods[method]+=1;courts[label]+=1
                    for field in ("court_name","court_code","year"):
                        fields[field]+=bool(row.get(field))
    n=sum(methods.values())
    print(json.dumps({"sample_rows":n,"methods":methods,"courts":courts,"nonempty_metadata":fields},indent=2),flush=True)
    if not n or (n-courts["Unknown"])/n<.25:
        raise RuntimeError("Insufficient classification coverage in sample; preserve existing aggregates")

def scan(split,shard,shards,out):
    fs=HfFileSystem()
    path=f"datasets/{DATASET}@{REV}/high_courts/{split}.parquet"
    valid={p.stem.removeprefix("Article ").upper().replace("-",""):p.stem.removeprefix("Article ") for p in Path("vault/Constitution/Articles").glob("Article *.md")}
    counts=collections.Counter();links=collections.Counter();methods=collections.Counter();scanned=0;linked=0
    with fs.open(path,"rb",block_size=8*1024*1024,cache_type="readahead") as f:
        pf=pq.ParquetFile(f)
        for g in range(shard,pf.num_row_groups,shards):
            for batch in pf.iter_batches(row_groups=[g],batch_size=1024,columns=["court_name","court_code","year","full_text"]):
                for r in batch.to_pylist():
                    court,method=classify(r);methods[method]+=1
                    year=str(r["year"] or "Unknown")
                    key=(court,year);counts[key]+=1;scanned+=1
                    articles={valid[a] for m in REF.finditer(r.get("full_text") or "") if (a:=m.group(1).upper().replace("-","")) in valid}
                    if articles:linked+=1
                    for article in articles:links[(court,year,article)]+=1
            if g%20==shard:print(split,shard,g,scanned,flush=True)
    result=dict(split=split,shard=shard,shards=shards,scanned=scanned,linked=linked,classification_methods=dict(methods),
                groups=[[c,y,n] for (c,y),n in counts.items()],
                citations=[[c,y,a,n] for (c,y,a),n in links.items()])
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result),encoding="utf-8")
def combine(inputs):
    expected={"train":11682776,"validation":1459319,"test":1457934}
    seen=set();counts=collections.Counter();links=collections.Counter();splits=collections.Counter();methods=collections.Counter();linked=0
    for p in sorted(inputs.rglob("*.json")):
        r=json.loads(p.read_text());key=(r["split"],r["shard"])
        if key in seen:raise ValueError(f"duplicate shard {key}")
        seen.add(key);splits[r["split"]]+=r["scanned"];linked+=r["linked"]
        if sum(r["classification_methods"].values())!=r["scanned"]:raise ValueError("classification totals mismatch")
        methods.update(r["classification_methods"])
        for c,y,n in r["groups"]:counts[(c,y)]+=n
        for c,y,a,n in r["citations"]:links[(c,y,a)]+=n
    if dict(splits)!=expected:raise ValueError(f"incomplete splits: {splits}")
    if len(seen)!=12:raise ValueError(f"expected 12 shards, found {len(seen)}")
    unknown=sum(n for (court,_),n in counts.items() if court=="Unknown")
    if (sum(splits.values())-unknown)/sum(splits.values())<.25:raise ValueError("Classification coverage below gate; preserve existing output")
    root=Path("vault/Judgments/High Courts");root.mkdir(parents=True,exist_ok=True)
    courtmap=collections.defaultdict(list)
    for (c,y),n in counts.items():courtmap[c].append((y,n))
    title="# High Courts — constitutional citation index\n\nSource: "+DATASET+" at revision "+REV+" (CC BY 4.0). Aggregate counts, not case text or holdings. Court labels inferred from whitelisted metadata or explicit leading captions; caption matches require review.\n\n"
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
    (root/"manifest.json").write_text(json.dumps(dict(records_scanned=sum(splits.values()),splits=dict(splits),records_with_citations=linked,citation_candidates=sum(links.values()),court_labels=len(courtmap)-int("Unknown" in courtmap),unknown_records=unknown,classification_methods=dict(methods),revision=REV,verification="aggregate_textual_mentions"),indent=2)+"\n")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--split",choices=["train","test","validation"]);p.add_argument("--shard",type=int,default=0);p.add_argument("--shards",type=int,default=1);p.add_argument("--out",type=Path);p.add_argument("--combine",type=Path);p.add_argument("--probe",action="store_true");p.add_argument("--self-test",action="store_true");a=p.parse_args()
    if a.self_test:self_test()
    elif a.probe:probe()
    elif a.combine:combine(a.combine)
    else:scan(a.split,a.shard,a.shards,a.out)

