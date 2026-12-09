"""Citation-evidence graph for the pinned Indian court corpus.

Recognise explicit Supreme Court reporter/neutral citations. Resolve to a
dataset row only when a unique self-citation header candidate exists. Context
words are lexical treatment cues, not findings that a judgment was followed,
distinguished or overruled. Export no names, case titles, CNRs or judgment text.
High Court output aggregates row-level matches, with an optional private edge file.
"""
import argparse
import collections
import hashlib
import json
import re
from pathlib import Path
from huggingface_hub import HfFileSystem
import pyarrow.parquet as pq
from index_high_courts import DATASET,REV,CODES,classify

ROOT=Path("vault/Judgments/Precedent Evidence")
DATA=Path("data/precedent-evidence")
SC={"train":40044,"test":5019,"validation":4990}
HC={"train":11682776,"test":1457934,"validation":1459319}
# Reporter strings are normalised only within a known citation format.
# SCC supplements, criminal/other specialist reporters and ambiguous short
# citations are deliberately not collapsed into the main SCC reporter.
PATTERNS=[
    ("INSC",re.compile(r"(?<![\w\d])[\[(]?(?P<y>(?:19|20)\d{2})[\])]?\s+INSC\s+(?P<p>\d{1,6})\b",re.I)),
    ("AIR",re.compile(r"\bAIR\s+[\[(]?(?P<y>(?:19|20)\d{2})[\])]?\s+S\.?\s*C\.?\s+(?P<p>\d{1,6})\b",re.I)),
    ("SCCONLINE",re.compile(r"(?<!\w)[\[(]?(?P<y>(?:19|20)\d{2})[\])]?\s+SCC\s+OnLine\s+SC\s+(?P<p>\d{1,6})\b",re.I)),
    ("SCC",re.compile(r"(?<!\w)[\[(]?(?P<y>(?:19|20)\d{2})[\])]?\s+[\[(]?(?P<v>\d{1,2})[\])]?\s+SCC\s+(?P<p>\d{1,6})\b",re.I)),
    ("SCR",re.compile(r"(?<!\w)[\[(]?(?P<y>(?:19|20)\d{2})[\])]?\s+(?:[\[(]?(?P<v>\d{1,2})[\])]?\s+)?S\.?\s*C\.?\s*R\.?\s+(?P<p>\d{1,6})\b",re.I)),
]
LEGACY_AIR=re.compile(r"(?<!\w)(?P<y>(?:19|20)\d{2})\s+AIR\s+(?P<p>\d{1,6})\b",re.I)
CUES={
    "overruling_word":re.compile(r"\b(?:overrule[ds]?|overruling|no longer good law)\b",re.I),
    "distinguishing_word":re.compile(r"\b(?:distinguish(?:ed|es|ing)?|distinguishable)\b",re.I),
    "following_word":re.compile(r"\b(?:follow(?:ed|s|ing)?|relied upon|approved)\b",re.I),
    "doubt_word":re.compile(r"\b(?:doubt(?:ed|s)?|disapproved|not followed|per incuriam)\b",re.I),
    "reference_word":re.compile(r"\b(?:referred to|considered|cited|observed|held)\b",re.I),
}
HEADER=re.compile(r"^\s*(?:neutral\s+citation(?:\s+number)?|citation(?:s)?)\s*[:\-]\s*",re.I)
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def write(p,s):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding="utf-8")
def dump(p,x):write(p,json.dumps(x,ensure_ascii=False,indent=2)+"\n")
def jsonl(p,items):write(p,"".join(json.dumps(x,ensure_ascii=False)+"\n" for x in items))
def year(v):
    try:
        n=int(v);return n if 1950<=n<=2026 else None
    except (TypeError,ValueError):return None
def key(kind,m):
    y=int(m["y"]);v=m.groupdict().get("v");p=int(m["p"])
    return f"{kind}:{y}:{int(v or 0)}:{p}"
def hits(body,legacy=False):
    all_hits=[]
    for k,pat in PATTERNS:
        for m in pat.finditer(body):
            all_hits.append((m.start(),m.end(),key(k,m),k))
    if legacy:
        for m in LEGACY_AIR.finditer(body):all_hits.append((m.start(),m.end(),key("AIR",m),"AIR"))
    # Longest match first at same offset, avoiding SCC Online/other overlap.
    out=[];end=-1
    for x in sorted(all_hits,key=lambda t:(t[0],-t[1])):
        if x[0]<end:continue
        out.append(x);end=x[1]
    return out
def header_keys(body,yr):
    """Only explicit self-citation labels or citation-only header lines."""
    result=set();header_end=0;pos=0
    for line in body[:3000].splitlines(keepends=True)[:30]:
        raw=line.strip();pos+=len(line)
        if re.match(r"^(?:JUDGMENT|JUDGEMENT|ORDER|ACT|HEADNOTE|CORAM)\s*[:.]?\s*$",raw,re.I):break
        head=HEADER.match(raw)
        text=raw[head.end():] if head else raw
        matches=hits(text,legacy=True)
        if not matches:continue
        rest=text
        for a,b,_,_ in reversed(matches):rest=rest[:a]+rest[b:]
        # Standalone citation-only lines or explicitly marked citation fields.
        if not head and not re.fullmatch(r"[\s,;:.\[\]()=/\-]*",rest):continue
        if head and not re.fullmatch(r"[\s,;:.\[\]()=/\-]*",rest):continue
        for _,_,k,_ in matches:
            y=int(k.split(":")[1])
            if yr and abs(y-yr)>1:continue
            result.add(k);header_end=max(header_end,pos)
    return result,header_end
def local_cues(body,a,b):
    window=body[max(0,a-110):min(len(body),b+90)]
    # Do not infer direction, negation, quote speaker, majority/dissent or
    # treatment correctness. Multiple co-occurring cue labels are retained.
    return sorted(k for k,p in CUES.items() if p.search(window))
def loc(split,offset):return f"{split}:{offset}"
def parse_loc(s):
    split,row=s.split(":",1);return {"split":split,"source_row_0_based":int(row)}
def fsopen(court,split):
    fs=HfFileSystem();p=f"datasets/{DATASET}@{REV}/{court}/{split}.parquet"
    return fs.open(p,"rb",block_size=8*1024*1024,cache_type="readahead")
def scan_sc():
    # Two passes on the immutable pinned dataset. Self-citation candidates
    # contain a hashed standardized citation, never raw case identifiers.
    headers=collections.defaultdict(list);years={};stats=collections.Counter();splits={}
    for split,n_expected in SC.items():
        offset=0
        with fsopen("supreme_court",split) as f:
            pf=pq.ParquetFile(f)
            for batch in pf.iter_batches(batch_size=512,columns=["year","full_text"]):
                for row in batch.to_pylist():
                    y=year(row.get("year"));body=row.get("full_text") or ""
                    case=loc(split,offset);years[case]=y
                    keys,_=header_keys(body,y)
                    if keys:stats["rows_with_header_identity_candidates"]+=1
                    for k in keys:headers[k].append(case)
                    offset+=1
        if offset!=n_expected:raise ValueError(f"SC row count mismatch {split}: {offset}")
        splits[split]=offset
    unique={k:rows[0] for k,rows in headers.items() if len(rows)==1}
    stats["header_citation_keys"]=len(headers);stats["unique_header_citation_keys"]=len(unique)
    stats["ambiguous_header_citation_keys"]=len(headers)-len(unique)
    target_rows={k:{"source_locator":parse_loc(v),"year":years[v]} for k,v in unique.items()}
    # Store hashed keys only. A locator is a pointer to public source data,
    # not a claim that the original record has been independently redacted.
    dump(DATA/"sc-header-index.json",{"revision":REV,"keys":{sha(k):v for k,v in target_rows.items()}})
    refs=[];reporters=collections.Counter();cues=collections.Counter();by_year=collections.Counter();year_rows=collections.Counter()
    for split,n_expected in SC.items():
        offset=0
        with fsopen("supreme_court",split) as f:
            pf=pq.ParquetFile(f)
            for batch in pf.iter_batches(batch_size=512,columns=["year","full_text"]):
                for row in batch.to_pylist():
                    y=year(row.get("year"));body=row.get("full_text") or ""
                    own,header_end=header_keys(body,y);source=loc(split,offset)
                    yr=str(y or "Unknown");year_rows[yr]+=1
                    rowrefs={}
                    for a,b,k,reporter in hits(body):
                        if k in own or a<header_end:continue
                        item=rowrefs.setdefault(k,{"reporter":reporter,"cues":set(),"occurrences":0})
                        item["occurrences"]+=1;item["cues"].update(local_cues(body,a,b))
                    if rowrefs:stats["rows_with_reporter_mentions"]+=1
                    for k,x in sorted(rowrefs.items()):
                        stats["source_row_citation_candidates"]+=1;reporters[x["reporter"]]+=1
                        target=unique.get(k);status="unresolved"
                        if k in headers and k not in unique:status="ambiguous_header"
                        elif target==source:status="self_reference_excluded";target=None
                        elif target and y and years[target] and years[target]>y:status="source_year_conflict";target=None
                        elif target:status="unique_header_candidate"
                        stats[status]+=1
                        for cue in x["cues"]:cues[cue]+=1
                        by_year[(yr,status)]+=1
                        refs.append({"source":parse_loc(source),"source_year":y,"citation_key_sha256":sha(k),"reporter":x["reporter"],
                                     "target":parse_loc(target) if target else None,"resolution":status,"lexical_cues":sorted(x["cues"]),
                                     "occurrences":x["occurrences"],"verification":"citation_mention_not_precedent_treatment"})
                    offset+=1
        if offset!=n_expected:raise ValueError("SC second pass mismatch")
        print("SC",split,offset,flush=True)
    stats["source_rows_scanned"]=sum(splits.values())
    stats["distinct_resolved_target_rows"]=len({(r["target"]["split"],r["target"]["source_row_0_based"]) for r in refs if r["target"]})
    by_split=collections.defaultdict(list)
    for r in refs:by_split[r["source"]["split"]].append(r)
    for split in SC:jsonl(DATA/"Supreme Court"/(split+".jsonl"),by_split[split])
    lines=["# Supreme Court reporter-citation evidence","","Source revision: "+REV+". Source-row locators are zero-based. Reporter keys are hashed. Unique self-citation headers are candidate identities, and nearby words are lexical cues only.","",
           "## Coverage",""]
    lines.extend(f"- {k.replace('_',' ')}: {v:,}" for k,v in sorted(stats.items()))
    lines.extend(["","## Source years","","| Source year | Scanned rows | Citation candidates | Header-resolved candidates |","|---|---:|---:|---:|"])
    for y,n in sorted(year_rows.items()):
        lines.append(f"| {y} | {n:,} | {sum(v for (yy,_),v in by_year.items() if yy==y):,} | {by_year[(y,'unique_header_candidate')]:,} |")
    lines.extend(["","## Lexical cues (not holdings)",""])
    lines.extend(f"- {k.replace('_',' ')}: {v:,}" for k,v in sorted(cues.items()))
    write(ROOT/"Supreme Court.md","\n".join(lines)+"\n")
    result={"revision":REV,"counts":dict(stats),"split_rows":splits,"reporter_counts":dict(reporters),"lexical_cue_counts":dict(cues),
            "year_rows":dict(year_rows),"verification":"source_citation_header_candidates_not_legal_precedent"}
    dump(DATA/"sc-manifest.json",result)
    print(json.dumps(result,ensure_ascii=False),flush=True)
def scan_hc(split,shard,shards,output,private=None):
    m=json.loads((DATA/"sc-header-index.json").read_text())
    if m["revision"]!=REV:raise ValueError("target index revision mismatch")
    targets=m["keys"];stats=collections.Counter();by_year=collections.Counter();target_counts=collections.Counter();cues=collections.Counter()
    if private:
        if not private.resolve().is_relative_to(Path("local").resolve()):raise ValueError("private edge file must stay under local/")
        private.parent.mkdir(parents=True,exist_ok=True)
    handle=private.open("w",encoding="utf-8") if private else None
    try:
        with fsopen("high_courts",split) as f:
            pf=pq.ParquetFile(f);base=0
            for rg in range(pf.num_row_groups):
                size=pf.metadata.row_group(rg).num_rows
                if rg%shards!=shard:base+=size;continue
                offset=base
                for batch in pf.iter_batches(row_groups=[rg],batch_size=512,columns=["year","court_name","court_code","full_text"]):
                    for r in batch.to_pylist():
                        court,_=classify(r);y=year(r.get("year"));yr=str(y or "Unknown")
                        body=r.get("full_text") or "";stats["source_rows_scanned"]+=1;by_year[(court,yr,"rows")]+=1
                        rowrefs={}
                        for a,b,k,reporter in hits(body):
                            x=rowrefs.setdefault(k,{"reporter":reporter,"cues":set()});x["cues"].update(local_cues(body,a,b))
                        if rowrefs:stats["rows_with_reporter_mentions"]+=1;by_year[(court,yr,"linked_rows")]+=1
                        for k,x in rowrefs.items():
                            stats["source_row_citation_candidates"]+=1;by_year[(court,yr,"citation_candidates")]+=1
                            kh=sha(k);t=targets.get(kh);status="unresolved"
                            if t and y and t["year"] and t["year"]>y:t=None;status="source_year_conflict"
                            elif t:status="unique_header_candidate"
                            stats[status]+=1;by_year[(court,yr,status)]+=1
                            for cue in x["cues"]:cues[(court,yr,cue)]+=1
                            if t:
                                # Aggregate public output by court and anonymous
                                # target row, not individual High Court case.
                                v=t["source_locator"];target_counts[(court,v["split"],v["source_row_0_based"])]+=1
                            if handle:
                                handle.write(json.dumps({"source":parse_loc(loc(split,offset)),"court":court,"year":y,
                                    "citation_key_sha256":kh,"target":t["source_locator"] if t else None,"resolution":status,
                                    "lexical_cues":sorted(x["cues"])})+"\n")
                        offset+=1
                if offset!=base+size:raise ValueError("row group mismatch")
                base+=size
                if rg%20==shard:print(split,shard,rg,stats["source_rows_scanned"],flush=True)
    finally:
        if handle:handle.close()
    out={"revision":REV,"split":split,"shard":shard,"shards":shards,"counts":dict(stats),
         "year_counts":[[*k,n] for k,n in by_year.items()],"targets":[[*k,n] for k,n in target_counts.items()],
         "cues":[[*k,n] for k,n in cues.items()]}
    dump(output,out)
def combine_hc(folder):
    seen=set();stats=collections.Counter();split_counts=collections.Counter();years=collections.Counter();targets=collections.Counter();cues=collections.Counter()
    for p in sorted(folder.rglob("*.json")):
        m=json.loads(p.read_text())
        if m["revision"]!=REV:raise ValueError("wrong source revision")
        k=(m["split"],m["shard"])
        if k in seen:raise ValueError("duplicate shard")
        seen.add(k);stats.update(m["counts"]);split_counts[m["split"]]+=m["counts"]["source_rows_scanned"]
        for court,y,kind,n in m["year_counts"]:years[(court,y,kind)]+=n
        for court,split,row,n in m["targets"]:targets[(court,split,row)]+=n
        for court,y,cue,n in m["cues"]:cues[(court,y,cue)]+=n
    if dict(split_counts)!=HC or len(seen)!=12:raise ValueError(f"incomplete scan {dict(split_counts)} {len(seen)}")
    if sum(targets.values())!=stats["unique_header_candidate"]:raise ValueError("target count mismatch")
    court_names=sorted({c for c,_,_ in years})
    lines=["# High Court reporter-citation evidence","","All source splits scanned. Reporter-citation mentions are aggregated by High Court, source year and unique Supreme Court header target candidates; no High Court individual case metadata is published. Nearby lexical cues are not precedent classifications.",""]
    lines.extend(f"- {k.replace('_',' ')}: {v:,}" for k,v in sorted(stats.items()))
    for c in court_names:
        rel="High Court Collections/"+re.sub(r"[^a-z0-9]+","-",c.lower()).strip("-")
        n=sum(v for (cc,y,k),v in years.items() if cc==c and k=="rows")
        b=["# "+c,"",f"{n:,} source records scanned.","","| Source year | Records | Citation-bearing rows | Citation candidates | Header-resolved candidates |","|---|---:|---:|---:|---:|"]
        for y in sorted({y for cc,y,k in years if cc==c}):
            b.append(f"| {y} | {years[(c,y,'rows')]:,} | {years[(c,y,'linked_rows')]:,} | {years[(c,y,'citation_candidates')]:,} | {years[(c,y,'unique_header_candidate')]:,} |")
        b.extend(["","## Most frequently mentioned resolved Supreme Court source rows (up to 100)",""])
        top=sorted([(n,sp,row) for (cc,sp,row),n in targets.items() if cc==c],reverse=True)[:100]
        b.extend(f"- {sp} / {row}: {n:,} source-row mention candidates" for n,sp,row in top)
        b.extend(["","All aggregate target counts: data/precedent-evidence/high-court-targets.jsonl."])
        write(ROOT/(rel+".md"),"\n".join(b)+"\n")
        lines.append(f"- [[Judgments/Precedent Evidence/{rel}|{c}]] — {n:,} records")
    jsonl(DATA/"high-court-targets.jsonl",({"court":c,"target":{"split":sp,"source_row_0_based":r},"source_row_citation_candidates":n} for (c,sp,r),n in sorted(targets.items())))
    jsonl(DATA/"high-court-years.jsonl",({"court":c,"year":y,"kind":k,"count":n} for (c,y,k),n in sorted(years.items())))
    jsonl(DATA/"high-court-cues.jsonl",({"court":c,"year":y,"lexical_cue":k,"count":n} for (c,y,k),n in sorted(cues.items())))
    write(ROOT/"High Courts.md","\n".join(lines)+"\n")
    dump(DATA/"hc-manifest.json",{"revision":REV,"counts":dict(stats),"split_rows":dict(split_counts),"courts":len(court_names),"target_aggregate_pairs":len(targets),
                                "verification":"aggregate_citation_mentions_not_legal_precedent"})
    print(dict(stats),flush=True)
def self_test():
    assert hits("(2020) 5 SCC 12")[0][2]=="SCC:2020:5:12"
    assert hits("AIR 1980 SC 1789")[0][2]=="AIR:1980:0:1789"
    assert hits("2024 INSC 123")[0][2]=="INSC:2024:0:123"
    assert hits("2020 SCC OnLine SC 42")[0][2]=="SCCONLINE:2020:0:42"
    assert not hits("(2020) 5 SCC (Cri) 12")
    assert header_keys("CITATION: AIR 1980 SC 1789\nJUDGMENT\nThis is text",1980)[0]=={"AIR:1980:0:1789"}
    assert not header_keys("This decision refers to AIR 1980 SC 1789.",1980)[0]
    assert "distinguishing_word" in local_cues("We distinguished (2020) 5 SCC 12 in another judgment",17,32)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--self-test",action="store_true");p.add_argument("--supreme",action="store_true")
    p.add_argument("--split",choices=list(HC));p.add_argument("--shard",type=int,default=0);p.add_argument("--shards",type=int,default=1)
    p.add_argument("--out",type=Path);p.add_argument("--combine",type=Path);p.add_argument("--private-edges",type=Path)
    a=p.parse_args();self_test()
    if a.self_test:pass
    elif a.supreme:scan_sc()
    elif a.combine:combine_hc(a.combine)
    else:
        if not a.split or not a.out or not 0<=a.shard<a.shards:p.error("invalid shard arguments")
        scan_hc(a.split,a.shard,a.shards,a.out,a.private_edges)
