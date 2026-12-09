"""Resumable, revision-pinned local court archive.

Default: metadata and article citation candidates. With --include-text, keep
unreviewed source text only inside a local SQLite database, never Git.
Supports per-split streaming, transaction-safe checkpoints and text upgrades.
"""
import argparse
import hashlib
import json
import re
import sqlite3
import tempfile
from pathlib import Path
from huggingface_hub import HfFileSystem
import pyarrow as pa
import pyarrow.parquet as pq
from index_high_courts import classify, DATASET as REPO, REV, REF

COUNTS={"supreme_court":{"train":40044,"test":5019,"validation":4990},
        "high_courts":{"train":11682776,"test":1457934,"validation":1459319}}
def prepare(db):
    db.execute("create table if not exists cases (id text primary key, court text, year integer, decision_date text, source_file text, source_row integer, articles text, full_text text)")
    db.execute("create table if not exists progress (file text primary key, rows integer)")
    db.execute("create table if not exists import_checkpoints (revision text, file text, mode text, rows integer, primary key(revision,file,mode))")
    db.execute("create index if not exists cases_source_locator on cases(source_file,source_row)")
    db.commit()
def checkpoint(db,name,mode):
    row=db.execute("select rows from import_checkpoints where revision=? and file=? and mode=?",(REV,name,mode)).fetchone()
    return row[0] if row else 0
def import_parquet(db,pf,court,split,include_text=False,max_rows=None):
    name=f"{court}/{split}.parquet";mode="text" if include_text else "metadata"
    cursor=checkpoint(db,name,mode);total=pf.metadata.num_rows
    if not 0<=cursor<=total:raise ValueError("checkpoint outside source file")
    stop=total if max_rows is None else min(total,cursor+max_rows)
    columns=["court_name","court_code","year","decision_date","full_text"]
    missing=set(columns)-set(pf.schema_arrow.names)
    if missing:raise ValueError("source schema changed: "+str(sorted(missing)))
    base=0
    for rg in range(pf.num_row_groups):
        n=pf.metadata.row_group(rg).num_rows
        if cursor>=base+n:base+=n;continue
        if cursor>=stop:break
        offset=base
        for batch in pf.iter_batches(row_groups=[rg],batch_size=512,columns=columns):
            values=[]
            for i,r in enumerate(batch.to_pylist()):
                pos=offset+i
                if pos<cursor:continue
                if pos>=stop:break
                body=r.get("full_text") or ""
                ident=hashlib.sha256((name+":"+str(pos)).encode()).hexdigest()
                label="Supreme Court" if court=="supreme_court" else classify(r)[0]
                articles=json.dumps(sorted(set(m.group(1).upper() for m in REF.finditer(body))))
                values.append((ident,label,r.get("year"),r.get("decision_date"),name,pos,articles,body if include_text else None))
            end=min(offset+batch.num_rows,stop)
            if values:
                # The checkpoint and inserted rows become durable together.
                with db:
                    db.executemany("""insert into cases values (?,?,?,?,?,?,?,?)
                        on conflict(id) do update set court=excluded.court,year=excluded.year,
                        decision_date=excluded.decision_date,articles=excluded.articles,
                        full_text=coalesce(excluded.full_text,cases.full_text)""",values)
                    db.execute("""insert into import_checkpoints values (?,?,?,?)
                        on conflict(revision,file,mode) do update set rows=excluded.rows""",(REV,name,mode,end))
                    db.execute("""insert into progress values (?,?)
                        on conflict(file) do update set rows=max(progress.rows,excluded.rows)""",(name,end))
                cursor=end
            offset+=batch.num_rows
            if cursor>=stop:break
        base+=n
    if cursor!=stop:raise ValueError(f"checkpoint mismatch: {cursor} vs {stop}")
    return cursor,total
def self_test():
    with tempfile.TemporaryDirectory() as td:
        path=Path(td)/"fixture.parquet"
        pq.write_table(pa.table({"court_name":["","", ""],"court_code":["","",""],"year":[2000,2001,2002],
                                 "decision_date":["2000-01-01","2001-01-01","2002-01-01"],
                                 "full_text":["Article 21 of the Constitution","Second source text","Third source text"]}),path,row_group_size=2)
        db=sqlite3.connect(":memory:");prepare(db);pf=pq.ParquetFile(path)
        assert import_parquet(db,pf,"supreme_court","test",False,1)==(1,3)
        assert import_parquet(db,pf,"supreme_court","test",False)==(3,3)
        assert db.execute("select count(*),count(full_text) from cases").fetchone()==(3,0)
        assert import_parquet(db,pf,"supreme_court","test",True,2)==(2,3)
        assert import_parquet(db,pf,"supreme_court","test",True)==(3,3)
        assert db.execute("select count(*),count(full_text) from cases").fetchone()==(3,3)
        assert import_parquet(db,pf,"supreme_court","test",False)==(3,3)
        assert db.execute("select count(*),count(full_text) from cases").fetchone()==(3,3)
        assert db.execute("select articles from cases where source_row=0").fetchone()[0]=='["21"]'
        db.close()
    print("local importer self-test passed")
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--court",choices=COUNTS)
    p.add_argument("--split",choices=("train","test","validation"),action="append")
    p.add_argument("--db",type=Path,default=Path("local/cases.sqlite"))
    p.add_argument("--include-text",action="store_true",help="Keep unreviewed text in private local database")
    p.add_argument("--max-rows",type=int,help="Maximum additional rows per selected split")
    a=p.parse_args()
    if a.self_test:self_test();return
    if not a.court:p.error("--court is required")
    if a.max_rows is not None and a.max_rows<1:p.error("--max-rows must be positive")
    if not a.db.resolve().is_relative_to(Path("local").resolve()):p.error("database must stay inside ignored local/")
    a.db.parent.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(a.db) as db:
        prepare(db);fs=HfFileSystem()
        for split in dict.fromkeys(a.split or COUNTS[a.court]):
            name=f"{a.court}/{split}.parquet"
            expected=COUNTS[a.court][split];mode="text" if a.include_text else "metadata"
            if checkpoint(db,name,mode)==expected:
                print(name,"already complete",expected,flush=True);continue
            path=f"datasets/{REPO}@{REV}/{name}"
            with fs.open(path,"rb",block_size=8*1024*1024,cache_type="readahead") as f:
                pf=pq.ParquetFile(f)
                if pf.metadata.num_rows!=expected:raise ValueError("pinned source row count mismatch")
                n,total=import_parquet(db,pf,a.court,split,a.include_text,a.max_rows)
                print(name,n,total,flush=True)
        print("Local source records",db.execute("select count(*) from cases").fetchone()[0])
if __name__=="__main__":main()
