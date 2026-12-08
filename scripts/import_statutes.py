"""Import pinned statutory documents; preserve text, skip training duplicates and cases."""
import argparse
import collections
import hashlib
import json
import re
from pathlib import Path

DATASET = "ddycorp/CPT-Dataset-Indian-Constitution"
REVISION = "9f9bf098860aa524d23b03fa7ea11ec5132eee9a"
SOURCE = f"https://huggingface.co/datasets/{DATASET}/tree/{REVISION}"
KINDS = {"act", "rules", "repealed", "reference", "state act", "state rules", "state repealed"}
COLS = ["id", "title", "year", "kind", "jurisdiction", "origin", "text"]

def slug(value):
    return re.sub(r"[^a-zA-Z0-9_-]+", "-", str(value)).strip("-").lower()[:100] or "unknown"

def sha(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()

def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")

def build(rows, out, limit=None):
    out = Path(out)
    if out.exists() and any(out.iterdir()):
        raise ValueError(f"Output must be empty: {out}")
    counts = collections.Counter()
    groups = collections.defaultdict(list)
    seen = set()
    for row in rows:
        counts["rows_seen"] += 1
        kind = str(row.get("kind") or "").strip().lower()
        if kind not in KINDS:
            counts["skipped_" + kind] += 1
            continue
        sid = str(row.get("id") or "")
        if re.search(r"-copy\d+$", sid):
            counts["training_copies_skipped"] += 1
            continue
        body = row.get("text")
        if not sid or not isinstance(body, str) or not body.strip():
            counts["invalid_records"] += 1
            continue
        digest = sha(body)
        if (sid, digest) in seen:
            counts["exact_duplicates"] += 1
            continue
        seen.add((sid, digest))
        title = str(row.get("title") or sid).replace("\n", " ").replace("\r", " ")
        jurisdiction = str(row.get("jurisdiction") or "unknown")
        group = slug(jurisdiction)
        relative = f"{group}/{slug(sid)}-{sha(sid)[:10]}-{digest[:12]}"
        meta = dict(id="in:source:cpt:"+sid+":"+digest[:12], source_id=sid,
                    title=title, jurisdiction=jurisdiction, kind=kind, year=row.get("year"),
                    origin=row.get("origin"), source=SOURCE, source_revision=REVISION,
                    text_sha256=digest, verification="unverified_cleaned_transcription")
        front = "---\n" + "".join(f"{k}: {json.dumps(v, ensure_ascii=False)}\n" for k,v in meta.items()) + "---\n"
        write(out / (relative + ".md"), front + f"\n# {title}\n\n" + body +
              "\n\n## Research notes\n\nSource transcription; verify legal effect, commencement and current text against the Gazette.\n")
        groups[group].append((relative, title.replace("|"," ").replace("[","(").replace("]",")")))
        counts["documents_written"] += 1
        counts["written_" + kind] += 1
        if limit and counts["documents_written"] >= limit:
            break
    if not counts["documents_written"]:
        raise RuntimeError("No legal documents imported.")
    index = ["# Bulk statutes", "", f"Source: {SOURCE}", "", "Unverified document-level research copies.", ""]
    for group, docs in sorted(groups.items()):
        index.append(f"- [[Statutes/{group}/Index|{group}]] ({len(docs)})")
        lines = [f"# {group}", "", "[[Statutes/Index|All statutes]]", ""]
        lines += [f"- [[Statutes/{rel}|{title}]]" for rel,title in sorted(docs)]
        write(out / group / "Index.md", "\n".join(lines)+"\n")
    write(out / "Index.md", "\n".join(index)+"\n")
    result = dict(source=SOURCE, revision=REVISION, counts=dict(counts), limited=limit is not None)
    write(out / "manifest.json", json.dumps(result,indent=2,sort_keys=True)+"\n")
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parquet",type=Path)
    parser.add_argument("--output",type=Path,default=Path("vault/Statutes"))
    parser.add_argument("--limit",type=int)
    a = parser.parse_args()
    if a.limit is not None and a.limit <= 0:
        parser.error("--limit must be positive")
    from pyarrow.parquet import ParquetFile
    if a.parquet:
        path = a.parquet
    else:
        from huggingface_hub import hf_hub_download
        path = hf_hub_download(repo_id=DATASET,repo_type="dataset",filename="data/train.parquet",revision=REVISION)
    batches = ParquetFile(path).iter_batches(batch_size=32,columns=COLS)
    print(json.dumps(build((r for b in batches for r in b.to_pylist()),a.output,a.limit),indent=2))

if __name__ == "__main__":
    main()
