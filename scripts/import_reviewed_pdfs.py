"""Import reviewed PDF source files from an explicit JSONL manifest into a local vault.
For tribunal decisions, redaction must be completed before adding a manifest entry.
"""
import argparse
import hashlib
import json
from pathlib import Path
import pymupdf
def main():
    p=argparse.ArgumentParser();p.add_argument("manifest",type=Path);p.add_argument("--output",type=Path,default=Path("local/Reviewed Instruments"));a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=True)
    for line in a.manifest.read_text().splitlines():
        if not line.strip():continue
        r=json.loads(line)
        if r.get("kind") not in {"tribunal","gazette","historical_statute","judgment"}:raise ValueError("unknown kind")
        if r["kind"] in {"tribunal","judgment"} and r.get("redaction_reviewed") is not True:raise ValueError("review/redact judgment before import")
        src=Path(r["file"])
        raw=src.read_bytes()
        digest=hashlib.sha256(raw).hexdigest()
        with pymupdf.open(stream=raw,filetype="pdf") as doc:
            text="\n\n".join(f"## Source page {i+1}\n\n{page.get_text(sort=True)}" for i,page in enumerate(doc))
        if len(text.strip())<100:raise ValueError("no usable text; review scan")
        meta={k:v for k,v in r.items() if k!="file"};meta["pdf_sha256"]=digest;meta["verification"]="reviewed_input_unverified_extraction"
        front="---\n"+"".join(f"{k}: {json.dumps(v,ensure_ascii=False)}\n" for k,v in meta.items())+"---\n"
        (a.output/(digest[:24]+".md")).write_text(front+"\n# "+r["title"]+"\n\n"+text+"\n",encoding="utf-8")
if __name__=="__main__":main()
