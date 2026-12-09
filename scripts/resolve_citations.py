"""Resolve reporter mentions using explicit eCourts-derived metadata fields.

Dattam Labs/Vanga, Indian Supreme Court Judgments, CC BY 4.0:
https://registry.opendata.aws/indian-supreme-court-judgments/
Annual Parquet bytes are fingerprinted. No raw titles, parties, CNRs, paths,
or judgment text are published. Reporter citations are public reference labels;
matching a citation or source record is not a holding or precedent finding.
"""
import argparse
import collections
import datetime as dt
import hashlib
import json
import re
import tempfile
from pathlib import Path
import requests
import pyarrow.parquet as pq
from precedent_evidence import DATASET, REV, SC, fsopen, hits, sha, parse_loc, loc

DATA=Path("data/citation-resolution")
PRE=Path("data/precedent-evidence")
OUT=Path("vault/Judgments/Precedent Evidence")
BASE="https://indian-supreme-court-judgments.s3.ap-south-1.amazonaws.com/metadata/parquet/"
REGISTRY="https://registry.opendata.aws/indian-supreme-court-judgments/"
def write(p,s):
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding="utf-8")
def dump(p,v):write(p,json.dumps(v,ensure_ascii=False,indent=2)+"\n")
def rows(p):
    with p.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():yield json.loads(line)
def strv(v):
    if v is None:return ""
    if isinstance(v,(list,tuple)):return " ; ".join(strv(x) for x in v)
    if isinstance(v,dict):return " ; ".join(strv(x) for x in v.values())
    return str(v).strip()
def title(v):
    s=strv(v).casefold()
    s=re.sub(r"\b(?:versus|vs\.?|v\.)\b"," v ",s)
    return " ".join(re.findall(r"[^\W_]+",s,re.UNICODE))
def date(v):
    s=strv(v)
    for fmt in ("%Y-%m-%d","%d-%m-%Y","%d/%m/%Y","%d.%m.%Y","%d %B %Y","%d %b %Y","%d-%b-%Y"):
        try:return dt.datetime.strptime(s[:10] if fmt=="%Y-%m-%d" else s,fmt).date().isoformat()
        except ValueError:pass
    return None
def cnr(v):
    s=re.sub(r"[^A-Z0-9]","",strv(v).upper())
    return s if re.fullmatch(r"[A-Z]{4}\d{12}",s) else None
def source_stem(v):
    # The pinned dataset stores an eSCR source filename stem in its cnr
    # column for historical SC rows, rather than a modern case CNR.
    s=strv(v).replace("\\","/").rsplit("/",1)[-1]
    s=re.sub(r"\.(?:pdf|json|txt)$","",s,flags=re.I)
    return s.upper() if re.fullmatch(r"(?:[A-Z]_)?(?:19|20)\d{2}_\d{1,3}_\d{1,7}_\d{1,7}_(?:EN|ENG|ENGLISH)",s,re.I) else None
def printed_scr_key(row):
    # Corroborate the year and first page encoded in an ordinary eSCR
    # filename with the printed reporter header in the extracted first page.
    # Supplement-prefixed filenames are not interpreted as ordinary volumes.
    stem=source_stem(row.get("cnr"))
    m=re.fullmatch(r"((?:19|20)\d{2})_(\d{1,3})_(\d{1,7})_(\d{1,7})_(?:EN|ENG|ENGLISH)",stem or "")
    if not m:return None
    y,v,p,end=map(int,m.groups())
    if end<p or not v or not p or y!=row.get("year"):return None
    head=strv(row.get("full_text"))[:240]
    reporter=re.search(r"(?:\bS\s*[.;:]\s*C\s*[.;:]\s*R\b|\bSUPREME\s+COURT\s+REPORTS\b)",head,re.I)
    if not reporter:return None
    nearby=head[max(0,reporter.start()-75):min(len(head),reporter.end()+90)]
    if not re.search(r"(?<!\d)"+str(p)+r"(?!\d)",nearby):return None
    return f"SCR:{y}:{v}:{p}"
def keys(row):
    d=date(row.get("decision_date"));c=cnr(row.get("cnr"));t=title(row.get("title"))
    result=[]
    stems={v for k in ("cnr","path","case_id") if (v:=source_stem(row.get(k)))}
    for v in sorted(stems):result.append(("escr_source_stem",v))
    if d and c:result.append(("cnr_date",c,d))
    if d and len(t)>=12:result.append(("title_date",t,d))
    return result
def key_label(k):
    r,y,v,p=k.split(":")
    if r=="AIR":return f"AIR {y} SC {p}"
    if r=="INSC":return f"{y} INSC {p}"
    if r=="SCCONLINE":return f"{y} SCC OnLine SC {p}"
    return f"({y}) "+(v+" " if v!="0" else "")+r+" "+p
def citations(row):
    result=set()
    for field in ("citation","nc_display"):
        s=strv(row.get(field))
        # Known reporter citation forms only. Exclude non-SC neutral citations.
        for a,b,k,r in hits(s,legacy=True):
            if r in {"SCR","INSC","AIR","SCC","SCCONLINE"}:result.add(k)
    return result
def fetch_year(year,path):
    url=BASE+f"year={year}/metadata.parquet"
    h=hashlib.sha256();n=0
    with requests.get(url,timeout=(12,60),stream=True) as r:
        if r.status_code==404:return None
        r.raise_for_status()
        with path.open("wb") as f:
            for b in r.iter_content(1024*1024):
                h.update(b);n+=len(b)
                if n>100*1024*1024:raise ValueError("metadata size cap exceeded")
                f.write(b)
        return {"url":url,"sha256":h.hexdigest(),"bytes":n,"etag":r.headers.get("ETag"),"last_modified":r.headers.get("Last-Modified")}
def self_test():
    assert date("21-01-2023")=="2023-01-21"
    assert cnr("ABCD012345678901")=="ABCD012345678901"
    assert citations({"citation":"[2020] 5 S.C.R. 12","nc_display":"2024 INSC 123"})=={"SCR:2020:5:12","INSC:2024:0:123"}
    assert key_label("SCR:1950:0:1")=="(1950) SCR 1"
    assert source_stem("data/pdf/year=1950/english/1950_1_123_456_EN.pdf")=="1950_1_123_456_EN"
    assert source_stem("ABCD012345678901") is None
    assert printed_scr_key({"cnr":"1950_1_747_754_EN","year":1950,"full_text":"S.C.R. SUPREME COURT REPORTS 747"})=="SCR:1950:1:747"
    assert printed_scr_key({"cnr":"A_1950_1_747_754_ENG","year":1950,"full_text":"S.C.R. SUPREME COURT REPORTS 747"}) is None
    assert printed_scr_key({"cnr":"1950_1_747_754_EN","year":1950,"full_text":"S.C.R. SUPREME COURT REPORTS 748"}) is None
def run():
    files={};missing=[];meta={};metadata_keys=collections.defaultdict(set);citation_map=collections.defaultdict(set);stats=collections.Counter()
    with tempfile.TemporaryDirectory() as td:
        for year in range(1950,2027):
            p=Path(td)/"metadata.parquet";f=fetch_year(year,p)
            if f is None:
                missing.append(year);continue
            pf=pq.ParquetFile(p);cols=[c for c in ("title","cnr","decision_date","citation","nc_display","path","case_id") if c in pf.schema_arrow.names]
            if not {"citation","nc_display"}.intersection(cols):raise ValueError("metadata lacks reporter fields")
            f["rows"]=pf.metadata.num_rows;f["columns_used"]=cols;files[str(year)]=f
            n=0
            for batch in pf.iter_batches(batch_size=2048,columns=cols):
                for row in batch.to_pylist():
                    n+=1;stats["metadata_rows"]+=1
                    mid=f"{year}:{n}"
                    cs=citations(row)
                    if cs:stats["metadata_rows_with_reporter_keys"]+=1
                    # A unique metadata row is a candidate, not necessarily a unique
                    # judgment. Do not merge duplicates based on caption/date alone.
                    meta[mid]={"year":year,"keys":cs,"join_keys":keys(row)}
                    for k in meta[mid]["join_keys"]:
                        metadata_keys[k].add(mid);stats["metadata_identity_key_"+k[0]]+=1
                    for c in cs:citation_map[c].add(mid)
            if n!=f["rows"]:raise ValueError("metadata count mismatch")
            p.unlink();print("metadata",year,n,flush=True)
    unique_citations={k:next(iter(v)) for k,v in citation_map.items() if len(v)==1}
    stats["distinct_reporter_keys"]=len(citation_map);stats["unique_reporter_keys"]=len(unique_citations)
    stats["ambiguous_reporter_keys"]=len(citation_map)-len(unique_citations)
    matches=collections.defaultdict(list);row_meta={};source_keys={}
    for split,expected in SC.items():
        n=0
        with fsopen("supreme_court",split) as f:
            pf=pq.ParquetFile(f);cols=[c for c in ("title","cnr","decision_date","year","full_text") if c in pf.schema_arrow.names]
            for batch in pf.iter_batches(batch_size=2048,columns=cols):
                for row in batch.to_pylist():
                    rr=loc(split,n);n+=1;stats["pinned_sc_rows_scanned"]+=1
                    k=keys(row);found=[]
                    for x in k:stats["pinned_identity_key_"+x[0]]+=1
                    for x in k:
                        candidates=metadata_keys.get(x,set())
                        if candidates:found.append(candidates)
                    printed=printed_scr_key(row)
                    if printed:stats["pinned_rows_with_corroborated_printed_reporter_key"]+=1
                    if printed and printed in unique_citations:found.append({unique_citations[printed]})
                    if not found:continue
                    intersection=set.intersection(*(set(x) for x in found))
                    if len(intersection)!=1:stats["source_identity_ambiguous_or_conflicting"]+=1;continue
                    mid=next(iter(intersection))
                    # CNR/date preferred; title/date must be an exact unique
                    # normalized pair. Do not publish the input identity fields.
                    method=next((kind for kind in ("escr_source_stem","cnr_date","title_date") if any(x[0]==kind and mid in metadata_keys[x] for x in k)),None)
                    if not method and printed and unique_citations.get(printed)==mid:method="filename_and_printed_scr_page"
                    if not method:raise ValueError("missing identity method")
                    row_meta[rr]=mid;matches[mid].append((rr,method));stats["source_identity_"+method]+=1
        if n!=expected:raise ValueError(f"pinned SC count mismatch {split}: {n}")
        print("SC identity scan",split,n,flush=True)
    key_index={}
    for k,mid in sorted(unique_citations.items()):
        m=meta[mid];linked=matches.get(mid,[])
        key_index[sha(k)]={"citation":key_label(k),"metadata_locator":{"year":m["year"],"row_1_based":int(mid.split(":")[1])},
                          "target":parse_loc(linked[0][0]) if len(linked)==1 else None,
                          "identity_method":linked[0][1] if len(linked)==1 else None,"target_year":m["year"]}
    stats["reporter_keys_linked_to_unique_pinned_row"]=sum(v["target"] is not None for v in key_index.values())
    stats["unique_metadata_rows_linked_to_pinned_row"]=sum(len(v)==1 for v in matches.values())
    if not key_index:raise ValueError("no usable explicit reporter citations")
    # Existing Supreme Court citation hashes can be resolved without rescanning
    # full judgment texts. Chronology and self-reference checks are retained.
    result=[]
    for split in SC:
        for r in rows(PRE/"Supreme Court"/(split+".jsonl")):
            stats["prior_sc_mention_candidates"]+=1
            target=key_index.get(r["citation_key_sha256"])
            src=loc(r["source"]["split"],r["source"]["source_row_0_based"])
            if not target:stats["mentions_without_unique_metadata_key"]+=1;continue
            mid=f"{target['metadata_locator']['year']}:{target['metadata_locator']['row_1_based']}"
            if row_meta.get(src)==mid:stats["self_mentions_excluded"]+=1;continue
            if r.get("source_year") and target["target_year"]>r["source_year"]:
                stats["chronology_conflicts"]+=1;continue
            stats["mentions_resolved_to_metadata_candidate"]+=1
            if target["target"]:stats["mentions_resolved_to_pinned_row_candidate"]+=1
            own=row_meta.get(src)
            own_keys=sorted(k for k in meta[own]["keys"] if unique_citations.get(k)==own) if own else []
            result.append({"source":r["source"],"source_year":r["source_year"],"source_citation":key_label(own_keys[0]) if own_keys else None,
                "citation_key_sha256":r["citation_key_sha256"],"target_citation":target["citation"],"target_metadata":target["metadata_locator"],
                "target_pinned_row":target["target"],"lexical_cues":r["lexical_cues"],"verification":"unique_explicit_metadata_citation_candidate_not_holding"})
    dump(DATA/"citation-index.json",{"source":REGISTRY,"revision":REV,"keys":key_index})
    write(DATA/"supreme-court-resolved.jsonl","".join(json.dumps(r,ensure_ascii=False)+"\n" for r in result))
    dump(DATA/"manifest.json",{"sources":{"metadata":REGISTRY,"license":"CC BY 4.0","pinned_text_dataset":DATASET,"text_revision":REV},
        "files":files,"missing_year_files":missing,"counts":dict(stats),"verification":"explicit_metadata_reporter_key_matches_not_verified_precedent"})
    lines=["# Supreme Court citation metadata resolution","","Source: [Dattam Labs / Indian Supreme Court Judgments]("+REGISTRY+") (CC BY 4.0). Annual metadata files are fingerprinted; the text dataset remains pinned. No identifying party information or raw text is copied.","",
           "Unique reporter keys identify candidate source records. Exact eSCR source stems, corroborated printed SCR page/filename keys, or title/date and CNR/date joins are candidate identity matches, not verified legal holdings.",""]
    lines.extend(f"- {k.replace('_',' ')}: {v:,}" for k,v in sorted(stats.items()))
    lines.extend(["","## Most cited metadata-resolved reporter references",""])
    counts=collections.Counter(r["target_citation"] for r in result)
    lines.extend(f"- {k}: {n:,} source-row mention candidates" for k,n in counts.most_common(100))
    write(OUT/"Citation Metadata Resolution.md","\n".join(lines)+"\n")
    print(json.dumps(dict(stats)),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");a=p.parse_args();self_test()
    if not a.self_test:run()
