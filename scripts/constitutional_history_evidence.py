"""Index source chronology and exact upstream historical wording gaps, not operative text."""
import collections
import hashlib
import json
import re
from pathlib import Path

ROOT=Path("vault")
H=ROOT/"Constitution/Reconstructed History"
OUT=H/"Chronology and gaps.md"
DATA=Path("data/constitutional-history")
PLACEHOLDER=re.compile(r"⟨([^⟩\n]*?\bnot yet imported\b[^⟩\n]*)⟩",re.I)
def line(s,k):
    m=re.search(r"(?m)^"+re.escape(k)+r":\s*([^\n]+)",s)
    return m[1].strip() if m else None
def esc(s):return str(s or "Not supplied").replace("|","/").replace("[","(").replace("]",")").replace("<","&lt;").replace(">","&gt;")
def main():
    records=[];gaps=[];dates=collections.Counter()
    for p in H.glob("Version *.md"):
        s=p.read_text(encoding="utf-8")
        version=line(s,"Version") or p.stem.split()[1]
        version_order=tuple(int(x) for x in version.split("."))
        prefix,_,diff=s.partition("## Source diff")
        markers=sorted(set(PLACEHOLDER.findall(diff)))
        # Each gap is an upstream placeholder, including contextual lines in a diff.
        # Ordinary act versions must not be mistaken for constitutional amendment numbers.
        t=line(prefix,"Type")
        r={"version":version,"type":t,"assent_as_listed":line(prefix,"Assented"),
           "effective_as_listed":line(prefix,"Effective"),"source_as_listed":line(prefix,"Source"),
           "verified_as_listed":line(prefix,"Verified"),"note":p.relative_to(ROOT).with_suffix("").as_posix(),
           "note_sha256":hashlib.sha256(s.encode()).hexdigest(),"explicit_wording_placeholders":markers}
        records.append((version_order,r))
        if markers:gaps.append(r)
        for k in ("assent_as_listed","effective_as_listed"):
            if r[k] and re.search(r"\d{4}-\d{2}-\d{2}",r[k]):dates[k]+=1
    rows=[r for _,r in sorted(records)]
    if len(rows)!=153:raise ValueError("Expected the pinned 153 reconstructed versions")
    lines=["# Constitutional history: chronology and wording gaps","","Dates are upstream reconstruction claims, not independently verified commencement dates. Placeholders remain unresolved. The same placeholder can occur in multiple diffs; a gap-bearing version is not necessarily a missing entire amendment.","",
           "| Version | Type | Assent as listed | Effective as listed | Explicit wording gaps |","|---|---|---|---|---:|"]
    for r in rows:lines.append(f"| [[{r['note']}|{r['version']}]] | {esc(r['type'])} | {esc(r['assent_as_listed'])} | {esc(r['effective_as_listed'])} | {len(r['explicit_wording_placeholders'])} |")
    lines.extend(["","## Unresolved wording placeholders",""])
    for r in rows:
        if not r["explicit_wording_placeholders"]:continue
        lines.append(f"### [[{r['note']}|Version {r['version']}]]")
        for marker in r["explicit_wording_placeholders"]:lines.append("- "+esc(marker))
        lines.append("")
    DATA.mkdir(parents=True,exist_ok=True)
    (DATA/"chronology.jsonl").write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows),encoding="utf-8")
    (DATA/"manifest.json").write_text(json.dumps({"versions":len(rows),"versions_with_wording_placeholders":len(gaps),"distinct_placeholder_texts":len({m for r in gaps for m in r["explicit_wording_placeholders"]}),"dates_as_listed":dict(dates),"verification":"upstream_metadata_and_explicit_gaps_not_operatively_verified"},indent=2)+"\n",encoding="utf-8")
    OUT.write_text("\n".join(lines)+"\n",encoding="utf-8")
if __name__=="__main__":main()
