"""Audit source-body SHA256, generated relationship targets, and provision heading anchors."""
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
ROOT=Path("vault")
def parse_note(path):
    s=path.read_text(encoding="utf-8")
    if not s.startswith("---\n"):return None
    _,front,body=s.split("---\n",2)
    meta={}
    for line in front.splitlines():
        k,sep,v=line.partition(": ")
        if sep:
            try:meta[k]=json.loads(v)
            except ValueError:pass
    m=re.match(r"\n# [^\n]+\n\n",body)
    if not m:return None
    return meta,body[m.end():]
def check():
    counts=Counter(); errors=[]
    for source in ("Statutes","Additional Documents"):
        for path in (ROOT/source).rglob("*.md"):
            note=parse_note(path)
            if note is None:continue
            m,b=note
            expected=m.get("text_sha256")
            if not expected:continue
            raw=b.split("\n\n## Research notes\n\n",1)[0] if source=="Statutes" else b[:-1] if b.endswith("\n") else b
            counts["source_hashes_checked"]+=1
            if hashlib.sha256(raw.encode()).hexdigest()!=expected:
                counts["source_hash_mismatches"]+=1
                errors.append(str(path))
    heading_cache={}
    for p in Path("data").glob("*edges.jsonl"):
        for l in p.read_text(encoding="utf-8").splitlines():
            e=json.loads(l)
            for key in ("from","to","source","target"):
                v=e.get(key)
                if not isinstance(v,str):continue
                rel,sep,heading=v.partition("#")
                file=ROOT/(rel+".md")
                counts["edge_endpoints_checked"]+=1
                if not file.is_file():
                    counts["missing_targets"]+=1;errors.append(v);continue
                if sep:
                    if file not in heading_cache:
                        heading_cache[file]=set(re.findall(r"(?m)^#{1,6} (.+)$",file.read_text(encoding="utf-8")))
                    if heading not in heading_cache[file]:
                        counts["missing_headings"]+=1;errors.append(v)
    result={"counts":dict(counts),"error_examples":errors[:100],"verification":"mechanical_integrity_only_not_legal_verification"}
    Path("data/vault-validation.json").write_text(json.dumps(result,indent=2)+"\n")
    print(result)
if __name__=="__main__":check()
