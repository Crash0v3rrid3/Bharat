"""Local, resumable court archive. By default write only source metadata and citation counts.
Full text stays outside Git. Export only manually reviewed/redacted judgments into Obsidian.
"""
import argparse
import hashlib
import json
import re
import sqlite3
from pathlib import Path
from huggingface_hub import hf_hub_download
from pyarrow.parquet import ParquetFile
REPO="overthelex/indian-court-decisions"
REV="30e604222ae94c9881dd42626b2cd07294cf1e56"
REF=re.compile(r"\barticle\s+(\d{1,3}[A-Z-]{0,5})(?:\s*\([^)]{1,12}\))*\s+of\s+(?:the\s+)?constitution\b",re.I)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--court",choices=["supreme_court","high_courts"],required=True)
    p.add_argument("--db",type=Path,default=Path("local/cases.sqlite"))
    p.add_argument("--include-text",action="store_true",help="Keep sensitive source text only on your private local machine")
    a=p.parse_args()
    a.db.parent.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(a.db)
    db.execute("create table if not exists cases (id text primary key, court text, year integer, decision_date text, source_file text, source_row integer, articles text, full_text text)")
    db.execute("create table if not exists progress (file text primary key, rows integer)")
    for split in ("train","validation","test"):
        name=f"{a.court}/{split}.parquet"
        file=hf_hub_download(REPO,name,repo_type="dataset",revision=REV)
        pf=ParquetFile(file)
        offset=0
        for batch in pf.iter_batches(batch_size=256,columns=["cnr","court_name","year","decision_date","full_text"]):
            rows=[]
            for i,r in enumerate(batch.to_pylist()):
                body=r.get("full_text") or ""
                ident=hashlib.sha256((name+":"+str(offset+i)).encode()).hexdigest()
                articles=json.dumps(sorted(set(m.group(1).upper() for m in REF.finditer(body))))
                rows.append((ident,r.get("court_name"),r.get("year"),r.get("decision_date"),name,offset+i,articles,body if a.include_text else None))
            db.executemany("insert into cases values (?,?,?,?,?,?,?,?) on conflict(id) do update set full_text=coalesce(excluded.full_text,cases.full_text)",rows)
            offset+=len(rows)
            db.execute("insert or replace into progress values (?,?)",(name,offset))
            db.commit()
        print(name,offset,flush=True)
    print(db.execute("select count(*) from cases").fetchone()[0])
if __name__=="__main__":main()
