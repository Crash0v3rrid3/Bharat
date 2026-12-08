"""Import a second source separately. No legal equivalence or current status is inferred."""
import collections
import hashlib
import json
import re
from pathlib import Path
from huggingface_hub import hf_hub_download
from pyarrow.parquet import ParquetFile

REPO="KanoonGPT/indian-legal-documents"
REV="2076bfec32606be71d5d86d5964678b9ee5fac9a"
SOURCE=f"https://huggingface.co/datasets/{REPO}/tree/{REV}"
ROOT=Path("vault/Additional Documents")
def slug(s):return re.sub(r"[^a-z0-9]+","-",str(s).lower()).strip("-")[:90] or "unknown"
def run():
    ROOT.mkdir(parents=True,exist_ok=True)
    groups=collections.defaultdict(list);counts=collections.Counter();seen=set()
    for i in range(8):
        p=hf_hub_download(REPO,f"data/train-{i:05d}.parquet",repo_type="dataset",revision=REV)
        for batch in ParquetFile(p).iter_batches(batch_size=64):
            for r in batch.to_pylist():
                counts["source_rows"]+=1
                body=r.get("text")
                if not isinstance(body,str) or not body.strip():
                    counts["empty"]+=1;continue
                h=hashlib.sha256(body.encode()).hexdigest()
                sid=str(r.get("doc_id") or h)
                if (sid,h) in seen:counts["duplicates"]+=1;continue
                seen.add((sid,h))
                kind=slug(r.get("document_type") or "unknown")
                jur=slug(r.get("document_jurisdiction") or "unknown")
                title=str(r.get("document_title") or sid).replace("\n"," ").replace("\r"," ")
                ident=hashlib.sha256(sid.encode()).hexdigest()[:16]+"-"+h[:12]
                # bounded filenames and folders; preserve source IDs in metadata
                path=ROOT/kind/jur/(ident+".md")
                path.parent.mkdir(parents=True,exist_ok=True)
                meta={k:r.get(k) for k in ("doc_id","document_title","document_type","document_jurisdiction","issuing_authority","issue_date")}
                meta.update(source=SOURCE,source_license="Apache-2.0 (compilation)",text_sha256=h,verification="unverified_source_transcription")
                front="---\n"+"".join(f"{k}: {json.dumps(v,ensure_ascii=False,default=str)}\n" for k,v in meta.items())+"---\n"
                path.write_text(front+"\n# "+title+"\n\n"+body+"\n",encoding="utf-8")
                groups[(kind,jur)].append((path.relative_to(Path("vault")).with_suffix("").as_posix(),title.replace("|"," ").replace("[","(").replace("]",")")))
                counts["written"]+=1;counts["type:"+kind]+=1
    index=["# Additional legal documents","","Source: "+SOURCE,"","Independent compilation. Possible overlap with Statutes; source status and official text require review.",""]
    for (kind,jur),items in sorted(groups.items()):
        dest=ROOT/kind/jur/"Index.md"
        dest.write_text("# "+kind+" — "+jur+"\n\n"+"\n".join(f"- [[{p}|{t}]]" for p,t in items)+"\n",encoding="utf-8")
        index.append(f"- [[Additional Documents/{kind}/{jur}/Index|{kind} — {jur}]] ({len(items)})")
    (ROOT/"Index.md").write_text("\n".join(index)+"\n",encoding="utf-8")
    (ROOT/"manifest.json").write_text(json.dumps(dict(counts),indent=2)+"\n")
    print(dict(counts))
if __name__=="__main__":run()
