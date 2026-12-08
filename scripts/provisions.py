"""Generate addressable provisions and conservative citation candidates from source notes."""
import collections
import hashlib
import json
import re
from pathlib import Path

ROOT=Path("vault")
HEAD=re.compile(r"(?m)^[ \t]*(?:Section\s+|Rule\s+|Regulation\s+)?(\d{1,4}[A-Z]{0,4})[.)]\s+([^\n]{1,240}?)(?:[. ]*[\u2014\u2013]+|\.[ \t]*-{1,3})[ \t]*",re.I)
LOCAL=re.compile(r"\b(section|rule|regulation)s?\s+(\d{1,4}[A-Z]{0,4})(?:\s*\([^)]{1,15}\))*",re.I)
EXTERNAL=re.compile(r"\b(?:section|rule|regulation)\s+(\d{1,4}[A-Z]{0,4})(?:\s*\([^)]{1,15}\))*\s+of\s+(?:the\s+)?([^;\n.]{3,140}?\b(?:Act|Code|Sanhita|Rules|Regulations))\s*,?\s*(\d{4})\b",re.I)
TITLE=re.compile(r"^(?:the\s+)?(.+?\b(?:Act|Code|Sanhita|Rules|Regulations))\s*,?\s*(\d{4})\b",re.I)

def normalized(s):
    return " ".join(re.sub(r"[^a-z0-9]+"," ",s.lower()).split())

def read(p):
    s=p.read_text(encoding="utf-8")
    if not s.startswith("---\n"):return None
    _,front,body=s.split("---\n",2)
    meta={}
    for line in front.splitlines():
        k,sep,v=line.partition(": ")
        if sep:
            try:meta[k]=json.loads(v)
            except ValueError:pass
    body=body.split("\n## Research notes\n",1)[0]
    return meta,body

def provisions(body):
    matches=list(HEAD.finditer(body))
    counts=collections.Counter(m.group(1).upper() for m in matches)
    # Refuse duplicate numbers instead of silently selecting a TOC or schedule.
    return [(m.group(1).upper(),m.group(2).strip(),body[m.start():matches[i+1].start() if i+1<len(matches) else len(body)].rstrip())
            for i,m in enumerate(matches) if counts[m.group(1).upper()]==1]

def run():
    docs={}
    aliases=collections.defaultdict(set)
    for p in sorted(list((ROOT/"Statutes").rglob("*.md"))+list((ROOT/"Additional Documents").rglob("*.md"))):
        item=read(p)
        if not item:continue
        meta,body=item
        if "document_title" in meta:
            meta["title"]=meta["document_title"] or p.stem
            meta["id"]="in:source:kanoon:"+str(meta.get("doc_id",p.stem))
        key=p.relative_to(ROOT).with_suffix("").as_posix()
        parts=provisions(body)
        docs[key]=(meta,body,parts)
        m=TITLE.match(meta.get("title",""))
        if m:aliases[(normalized(m[1]),m[2])].add(key)
    out=ROOT/"Provisions"
    out.mkdir(exist_ok=True)
    edges=[]; counts=collections.Counter(); indexes=collections.defaultdict(list)
    for key,(meta,body,parts) in docs.items():
        counts["documents_scanned"]+=1
        if not parts:
            counts["no_confident_boundary"]+=1;continue
        jurisdiction=key.split("/")[1] if key.startswith("Statutes/") else "additional-"+key.split("/")[1]
        rel="Provisions/"+(key.split("/",1)[1] if key.startswith("Statutes/") else "additional/"+key.split("/",1)[1])
        dst=ROOT/(rel+".md");dst.parent.mkdir(parents=True,exist_ok=True)
        lines=["---","kind: \"provision_index\"","verification: \"unverified_heuristic_boundaries\"",
               "source_id: "+json.dumps(meta.get("id")),"source_text_sha256: "+json.dumps(meta.get("text_sha256")),"---",
               "", "# "+str(meta.get("title",key)),"","Original: [["+key+"]]",
               "", "Candidate headings and boundaries extracted mechanically; not a complete or authoritative section list.", ""]
        nums={n for n,_,_ in parts}
        for n,title,chunk in parts:
            counts["provisions"]+=1
            lines.extend(["## Provision "+n,"",chunk,""])
            links=set()
            for m in EXTERNAL.finditer(chunk):
                candidates=aliases.get((normalized(m[2]),m[3]),set())
                if len(candidates)==1:
                    target=next(iter(candidates))
                    if target!=key:
                        num=m[1].upper()
                        target_parts={x[0] for x in docs[target][2]}
                        target_link=("Provisions/"+(target.split("/",1)[1] if target.startswith("Statutes/") else "additional/"+target.split("/",1)[1])+"#Provision "+num) if num in target_parts else target
                        links.add((target_link,"inter_instrument_reference_candidate"))
            for m in LOCAL.finditer(chunk):
                num=m[2].upper()
                tail=chunk[m.end():m.end()+70]
                # Only link explicitly local citations, not ambiguous bare references.
                if num in nums and num!=n and re.match(r"\s+of\s+this\s+(?:Act|Code|Sanhita|rule|regulation|instrument)\b",tail,re.I):
                    links.add((rel+"#Provision "+num,"intra_instrument_reference_candidate"))
            if links:
                lines.extend(["**Citation candidates**",""])
                for target,kind in sorted(links):
                    lines.append("- [["+target+"]]")
                    edges.append(dict(source=rel+"#Provision "+n,target=target,kind=kind))
                lines.append("")
        dst.write_text("\n".join(lines)+"\n",encoding="utf-8")
        indexes[jurisdiction].append((rel,str(meta.get("title",key)).replace("|"," ").replace("[","(").replace("]",")")))
        counts["documents_with_provisions"]+=1
    for jur,items in indexes.items():
        (out/jur).mkdir(parents=True,exist_ok=True)
        (out/jur/"Index.md").write_text("# "+jur+"\n\n"+"\n".join(f"- [[{p}|{t}]]" for p,t in items)+"\n",encoding="utf-8")
    (out/"Index.md").write_text("# Provision indexes\n\n"+"\n".join(f"- [[Provisions/{j}/Index|{j}]] ({len(v)})" for j,v in sorted(indexes.items()))+"\n",encoding="utf-8")
    counts["citation_candidates"]=len(edges)
    Path("data/provision-edges.jsonl").write_text("".join(json.dumps(e)+"\n" for e in edges))
    Path("data/provision-manifest.json").write_text(json.dumps(dict(counts),indent=2)+"\n")
    print(dict(counts))
if __name__=="__main__":run()
