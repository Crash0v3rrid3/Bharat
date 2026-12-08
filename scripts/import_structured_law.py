"""Import checksummed public Open India Law release without republishing sensitive case data.

Public output: legislation source catalogue, per-file counts and tribunal year
aggregates. Optional private output: source provision text, stored outside Git.
Never treat distinct source IDs as deduplicated laws or operative text.
"""
import argparse
import collections
import hashlib
import json
import re
import tempfile
import time
from pathlib import Path
from urllib.parse import urlsplit
import requests
import pyarrow.parquet as pq

VERSION="v2026.08.1"
BASE="https://oss-data-in.vaquill.ai/"+VERSION+"/"
ROOT=Path("vault")
OUT=ROOT/"Structured Law Sources"
SOURCES="https://github.com/Vaquill-AI/open-india-law"
LICENSE="https://creativecommons.org/licenses/by/4.0/"
NAME=re.compile(r"in_[a-z0-9_-]+_(?:legislation|regulations|tribunal_matters)\.parquet")
FORUMS={"cat_cis":"Central Administrative Tribunal (CIS)","cat":"Central Administrative Tribunal","cestat":"CESTAT","itat":"Income Tax Appellate Tribunal","drt":"Debt Recovery Tribunals","nclt":"National Company Law Tribunal","ngt":"National Green Tribunal","sat":"Securities Appellate Tribunal","atfp":"Appellate Tribunal for Forfeited Property","cci":"Competition Commission of India","aptel":"Appellate Tribunal for Electricity","gst_aar":"GST Authority for Advance Ruling","ibbi":"Insolvency and Bankruptcy Board of India","rera":"Real Estate Regulatory Authority","tdsat":"Telecom Disputes Settlement and Appellate Tribunal"}
def safe(s):
    return str(s or "").replace("\n"," ").replace("\r"," ").replace("|","/").replace("[","(").replace("]",")").replace("<","&lt;").replace(">","&gt;")
def slug(s):
    return re.sub(r"[^a-z0-9]+","-",str(s).lower()).strip("-")
def norm(s):
    return re.sub(r"[^a-z0-9]+","",str(s or "").casefold().removeprefix("the "))
def text(s):
    return "" if s is None else str(s).strip()
def year(s):
    try:
        n=int(s)
        return str(n) if 1700<=n<=2026 else "Unknown"
    except (ValueError,TypeError):return "Unknown"
def source_url(s):
    s=text(s)
    try:
        p=urlsplit(s)
        return s if p.scheme in ("https","http") and p.hostname and not p.username and not p.password and not re.search(r"[\s<>]",s) else ""
    except ValueError:return ""
def write(p,s):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(s,encoding="utf-8")
def dump(p,d):write(p,json.dumps(d,ensure_ascii=False,indent=2)+"\n")
def get_json(name):
    res=requests.get(BASE+name,timeout=(15,60))
    res.raise_for_status()
    return res.json()
def fetch(name,meta,path):
    if not NAME.fullmatch(name):raise ValueError("unexpected file path")
    size=int(meta["bytes"]);want=meta["sha256"]
    if size<=0 or size>200_000_000:raise ValueError("unexpected file size")
    for attempt in range(3):
        try:
            with requests.get(BASE+name,timeout=(15,90),stream=True) as r:
                r.raise_for_status()
                h=hashlib.sha256();n=0
                with path.open("wb") as f:
                    for b in r.iter_content(1024*1024):
                        n+=len(b)
                        if n>size:raise ValueError("file exceeds expected size")
                        h.update(b);f.write(b)
            if n!=size or h.hexdigest()!=want:raise ValueError("checksum or byte count mismatch")
            return
        except Exception:
            path.unlink(missing_ok=True)
            if attempt==2:raise
            time.sleep(2**attempt)
def choose(columns,*names,required=False):
    v=next((n for n in names if n in columns),None)
    if required and v is None:raise ValueError(f"missing field {names}; available={sorted(columns)}")
    return v
def aliases(pf):
    c=set(pf.schema_arrow.names)
    return {
        "id":choose(c,"act_id","instrument_id","document_id","law_id","regulation_id","doc_id",required=True),
        "title":choose(c,"title","act_title","document_title","act_name","instrument_title","law_title","name"),
        "number":choose(c,"section_number","provision_number","section","section_id","chunk_index","provision_id"),
        "heading":choose(c,"section_title","provision_title","heading","section_heading"),
        "year":choose(c,"year","enactment_year","act_year"),
        "source":choose(c,"source_url","source_pdf_url","pdf_url","url"),
        "status":choose(c,"act_status","instrument_status","status"),
        "body":choose(c,"text","section_text","full_text","content","provision_text","chunk_text"),
        "publisher":choose(c,"source_publisher","publisher"),
    }
def source_index():
    # Exact normalized title/year/jurisdiction only. Ambiguous candidates are
    # not linked. The original source note is preserved for comparison.
    idx=collections.defaultdict(list)
    for directory in ("Statutes","Additional Documents"):
        for p in (ROOT/directory).rglob("*.md"):
            with p.open(encoding="utf-8") as f:
                if f.readline().strip()!="---":continue
                m={}
                for line in f:
                    if line.strip()=="---":break
                    k,sep,v=line.partition(": ")
                    if sep:
                        try:m[k]=json.loads(v)
                        except ValueError:pass
            title=m.get("title") or m.get("document_title")
            yr=year(m.get("year") or m.get("enactment_year"))
            jurisdiction=slug(m.get("jurisdiction") or m.get("state") or "")
            if title and yr!="Unknown" and jurisdiction:
                if jurisdiction in {"india","central-government","union","central-india"}:jurisdiction="central"
                idx[(jurisdiction,yr,norm(title))].append(p.relative_to(ROOT).with_suffix("").as_posix())
    return idx
def classify_file(name):
    for kind in ("tribunal_matters","legislation","regulations"):
        suffix="_"+kind+".parquet"
        if name.endswith(suffix):return kind,name[3:-len(suffix)]
    raise ValueError(name)
def tribunal(pf,meta):
    c=set(pf.schema_arrow.names)
    y=choose(c,"year","decision_year")
    dt=choose(c,"decision_date","date")
    years=collections.Counter();n=0
    cols=[x for x in (y,dt) if x]
    for batch in pf.iter_batches(batch_size=8192,columns=cols or list(c)[:1]):
        for row in batch.to_pylist():
            v=year(row.get(y)) if y else "Unknown"
            if v=="Unknown" and dt:
                m=re.search(r"\b(?:19\d{2}|20[0-2]\d)\b",text(row.get(dt)))
                if m:v=year(m.group())
            years[v]+=1;n+=1
    if "rows" in meta and n!=int(meta["rows"]):raise ValueError("tribunal manifest row mismatch")
    return n,dict(sorted(years.items()))
def legislation(pf,kind,scope,idx,local):
    mapping=aliases(pf)
    cols=list(dict.fromkeys(v for k,v in mapping.items() if v and (local or k not in {"heading","body"})))
    records={};n=0;unidentified=0;missing_number=0
    for batch in pf.iter_batches(batch_size=4096,columns=cols):
        for row in batch.to_pylist():
            n+=1
            a={k:row.get(v) for k,v in mapping.items() if v}
            ident=text(a.get("id"))
            if not ident:unidentified+=1;continue
            if not text(a.get("number")):missing_number+=1
            if ident not in records:
                records[ident]={"id":ident,"titles":set(),"years":set(),"urls":set(),"statuses":set(),"rows":0}
            item=records[ident]
            item["rows"]+=1
            for key,value in (("titles",text(a.get("title"))),("years",year(a.get("year"))),("urls",source_url(a.get("source"))),("statuses",text(a.get("status")))):
                if value:item[key].add(value)
            if local and a.get("body"):
                # Hashed ID prevents unsafe filenames. Store source row order;
                # duplicate provision numbers are deliberately not discarded.
                target=local/kind/scope/(hashlib.sha256(ident.encode()).hexdigest()[:24]+".md")
                target.parent.mkdir(parents=True,exist_ok=True)
                new=not target.exists()
                with target.open("a",encoding="utf-8") as f:
                    if new:f.write(f"# {text(a.get('title')) or ident}\n\nSource dataset: {SOURCES} ({VERSION}, CC BY 4.0)\n\nSource ID: {ident}\n\nUnverified source transcription; compare against the authoritative instrument.\n\n")
                    f.write(f"## Source row {n}: {text(a.get('number')) or 'Unnumbered'} {text(a.get('heading'))}\n\n")
                    if source_url(a.get("source")):f.write("Source: "+source_url(a["source"])+"\n\n")
                    f.write(text(a["body"])+"\n\n")
    rows=[];matched=0
    for ident,x in sorted(records.items()):
        title=next(iter(x["titles"])) if len(x["titles"])==1 else ""
        yrs=sorted(x["years"]-{"Unknown"});yr=yrs[0] if len(yrs)==1 else "Unknown"
        links=idx.get((scope,yr,norm(title)),[]) if title and kind=="legislation" else []
        match=links[0] if len(links)==1 else None
        if match:matched+=1
        rows.append({"id":ident,"title":title,"year":yr,"urls":sorted(x["urls"]),"rows":x["rows"],"reported_status":sorted(x["statuses"]),"source_note_candidate":match,"title_variants":len(x["titles"])})
    return {"rows":n,"source_instruments":len(records),"missing_id_rows":unidentified,"missing_number_rows":missing_number,"unique_source_note_candidates":matched,"schema":mapping},rows
def self_test():
    assert classify_file("in_cat_cis_tribunal_matters.parquet")==("tribunal_matters","cat_cis")
    assert year(2025)=="2025" and year("none")=="Unknown"
    assert not source_url("javascript:alert(1)") and not source_url("https://u:p@example.com/")
    assert norm("The Companies Act, 2013")==norm("Companies Act 2013")
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--local-text",type=Path)
    a=p.parse_args();self_test()
    if a.self_test:return
    if a.local_text:
        if not a.local_text.resolve().is_relative_to(Path("local").resolve()):p.error("local output must be under ignored local/")
        if a.local_text.exists() and any(a.local_text.iterdir()):p.error("local output must be empty to prevent duplicate appends")
    release=get_json("SHA256SUMS.json");totals=get_json("totals.json")
    if release["version"]!=VERSION or totals["version"]!=VERSION:raise ValueError("wrong release")
    files={n:m for n,m in release["files"].items() if NAME.fullmatch(n)}
    if len([n for n in files if n.endswith("_tribunal_matters.parquet")])!=15:raise ValueError("expected 15 tribunal files")
    idx=source_index();stats={};sumlaw=collections.Counter();sumtrib=0;trib_lines=[];law_lines=[]
    with tempfile.TemporaryDirectory() as td:
        for name,meta in sorted(files.items()):
            kind,scope=classify_file(name);tmp=Path(td)/name
            fetch(name,meta,tmp)
            pf=pq.ParquetFile(tmp)
            if kind=="tribunal_matters":
                n,ys=tribunal(pf,meta);sumtrib+=n
                label=FORUMS.get(scope,scope)
                rel="Structured Law Sources/Tribunals/"+scope
                write(ROOT/(rel+".md"),f"# {label}\n\n{n:,} source matter records. Aggregate only; not unique judicial holdings.\n\nSource: [{VERSION} Parquet]({BASE+name}) · [Publisher]({SOURCES})\n\n| Year | Records |\n|---|---:|\n"+"\n".join(f"| {y} | {v:,} |" for y,v in ys.items())+"\n")
                trib_lines.append(f"- [[{rel}|{label}]] — {n:,} source matters")
                stats[name]={"kind":kind,"scope":scope,"rows":n,"sha256":meta["sha256"],"bytes":meta["bytes"]}
            else:
                result,rows=legislation(pf,kind,scope,idx,a.local_text)
                sumlaw.update({k:v for k,v in result.items() if isinstance(v,int)})
                rel="Structured Law Sources/"+kind+"/"+scope
                # Public release stores only legal instrument metadata; regulator
                # files are aggregate-only because some can contain case-specific orders.
                if kind=="legislation":
                    lines=[f"# {scope} — structured legislative source catalogue","",f"Source: [{VERSION} Parquet]({BASE+name}) · [Publisher]({SOURCES})","","Counts and title matches are source metadata, not verified laws or legal status.","","| Instrument | Year | Source rows | Source | Existing note candidate |","|---|---|---:|---|---|"]
                    for x in rows:
                        title=safe(x["title"] or x["id"]);url=x["urls"][0] if len(x["urls"])==1 else ""
                        source=f"[Source](<{url}>)" if url else "Multiple/missing"
                        match=f"[[{x['source_note_candidate']}|Compare]]" if x["source_note_candidate"] else "—"
                        lines.append(f"| {title} | {x['year']} | {x['rows']:,} | {source} | {match} |")
                    write(ROOT/(rel+".md"),"\n".join(lines)+"\n")
                else:
                    write(ROOT/(rel+".md"),f"# {scope} — regulator source catalogue\n\n{result['rows']:,} source rows; {result['source_instruments']:,} source IDs.\n\n[Source Parquet]({BASE+name}) · [Publisher]({SOURCES})\n\nAggregate only; no case-specific titles or text reproduced.\n")
                law_lines.append(f"- [[{rel}|{kind} / {scope}]] — {result['rows']:,} source rows, {result['source_instruments']:,} instrument IDs")
                stats[name]={"kind":kind,"scope":scope,**result,"sha256":meta["sha256"],"bytes":meta["bytes"]}
            tmp.unlink()
            print(name,stats[name]["rows"],flush=True)
    if sumtrib!=int(totals["tribunal_rows"]):raise ValueError(f"tribunal row total mismatch: {sumtrib}")
    # Source release totals sometimes describe different subsets; retain actual
    # checksummed per-file counts and expose any discrepancy, not invented coverage.
    manifest={"version":VERSION,"publisher":SOURCES,"license":LICENSE,"files":stats,
              "law_rows":sumlaw["rows"],"source_instrument_ids_across_files":sumlaw["source_instruments"],
              "unique_note_match_candidates":sumlaw["unique_source_note_candidates"],
              "missing_id_rows":sumlaw["missing_id_rows"],"missing_number_rows":sumlaw["missing_number_rows"],
              "tribunal_rows":sumtrib,"tribunal_forums":len(trib_lines),
              "publisher_reported_law_rows":totals["legislation"]["provisions"],
              "law_count_difference":sumlaw["rows"]-int(totals["legislation"]["provisions"]),
              "verification":"checksum_verified_source_metadata_not_legal_validation"}
    dump(OUT/"manifest.json",manifest)
    write(OUT/"Index.md","# Structured Law Sources\n\n[Open India Law](https://github.com/Vaquill-AI/open-india-law), "+VERSION+", [CC BY 4.0]("+LICENSE+"). Checksummed source metadata; may overlap existing corpora. No full text or case-identifying tribunal metadata is published.\n\n"+f"- Legislative/regulatory source rows: {sumlaw['rows']:,}\n- Instrument IDs across files (not deduplicated): {sumlaw['source_instruments']:,}\n- Exact title/year/jurisdiction match candidates: {sumlaw['unique_source_note_candidates']:,}\n- Tribunal/regulator matters: {sumtrib:,} across {len(trib_lines)} files\n\n## Legislation and regulation\n\n"+"\n".join(law_lines)+"\n\n## Tribunal matters\n\n"+"\n".join(trib_lines)+"\n")
    print(json.dumps({k:v for k,v in manifest.items() if k!="files"}),flush=True)

if __name__=="__main__":main()
