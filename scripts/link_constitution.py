"""Add conservative, navigable Constitution links to existing statutory notes.

Only explicit mentions of a numbered article of the Constitution are considered.
Original text and metadata are never rewritten. All edges remain candidates.
"""
import argparse
import json
import re
from pathlib import Path

REF = re.compile(r"\barticle\s+(\d{1,3}(?:[A-Z]+(?:-[A-Z])?)?)\s*(?:\([^)]{1,15}\)\s*)*(?:of|under)\s+(?:the\s+)?Constitution(?:\s+of\s+India)?\b",re.I)
MARK = "\n## Constitutional reference candidates (generated)\n"

def refs(text, valid):
    found={}
    for m in REF.finditer(text):
        key=m.group(1).upper().replace("-","")
        if key in valid:
            found.setdefault(valid[key],m.group(0))
    return found

def build(root):
    root=Path(root)
    valid={p.stem.removeprefix("Article ").upper().replace("-",""):p.relative_to(root).with_suffix("").as_posix()
           for p in (root/"Constitution"/"Articles").glob("Article *.md")}
    if not valid:
        raise RuntimeError("Missing Constitution")
    edges=[]
    changed=0
    paths=list((root/"Statutes").rglob("*.md"))
    for path in sorted(paths):
        if path.name=="Index.md":
            continue
        old=path.read_text(encoding="utf-8")
        body=old.split(MARK,1)[0]
        # Exclude frontmatter and appended generated research notes from the scan.
        parts=body.split("---\n",2)
        scan=parts[2] if len(parts)==3 else body
        matches=refs(scan,valid)
        new=body
        if matches:
            new=body.rstrip()+"\n"+MARK+"\nThese are automated textual citation candidates; legal interpretation requires verification.\n\n"
            for dest,evidence in sorted(matches.items()):
                new+=f"- [[{dest}|{dest.rsplit('/',1)[-1]}]]\n"
                edges.append(dict(source=path.relative_to(root).with_suffix("").as_posix(),target=dest,
                                  kind="explicit_constitution_citation_candidate",evidence=evidence))
        if new!=old:
            path.write_text(new,encoding="utf-8")
            changed+=1
    return edges,changed

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--vault",type=Path,default=Path("vault"))
    p.add_argument("--edges",type=Path,default=Path("data/statute-constitution-edges.jsonl"))
    a=p.parse_args()
    edges,changed=build(a.vault)
    a.edges.parent.mkdir(parents=True,exist_ok=True)
    a.edges.write_text("".join(json.dumps(e,ensure_ascii=False)+"\n" for e in edges),encoding="utf-8")
    print(json.dumps({"edges":len(edges),"notes_changed":changed,"linked_notes":len({e["source"] for e in edges})}))

if __name__=="__main__":
    main()
