"""Create notes for reconstructed historical constitutional versions; not authoritative."""
import collections
import json
import re
import subprocess
from pathlib import Path
URL="https://github.com/vijaya22/constitution-history"
PIN="a030d7e38422ca0d947d7e0fc244e7ecd8d759a0"
def git(repo,*args):
    return subprocess.check_output(["git","-C",str(repo),*args],text=True,encoding="utf-8")
def main():
    repo=Path("local/constitution-history")
    if not repo.exists():
        repo.parent.mkdir(exist_ok=True)
        subprocess.run(["git","clone","--no-checkout",URL+".git",str(repo)],check=True)
    root=Path("vault/Constitution/Reconstructed History")
    root.mkdir(parents=True,exist_ok=True)
    commits=git(repo,"rev-list","--first-parent","--reverse",PIN).splitlines()
    index=["# Reconstructed constitutional history","","Source: "+URL+"/tree/"+PIN,"","Unofficial reconstruction, with missing historical wording where noted upstream. Not proof of operative text. Dates in commit trailers are source claims.",""]
    counts=collections.Counter()
    for commit in commits:
        message=git(repo,"show","-s","--format=%B",commit)
        ver=re.search(r"(?m)^Version:\s*(.+)$",message)
        if not ver:continue
        label=ver.group(1).strip()
        file="Version "+re.sub(r"[^a-zA-Z0-9_.-]","-",label)+" "+commit[:8]
        patch=git(repo,"show","--format=","--no-ext-diff","--no-color",commit,"--","constitution")
        tags=git(repo,"tag","--points-at",commit).splitlines()
        body=f"# Version {label}\n\nSource commit: [{commit}]({URL}/commit/{commit}).\n\nSource metadata:\n\n"+message+"\n\n"
        match=next((re.fullmatch(r"amendment-(\d+)",t) for t in tags if re.fullmatch(r"amendment-(\d+)",t)),None)
        if match:
            n=int(match.group(1))
            body+=f"[[Constitution/Amendments/Amendment {n:03d}|Amendment register]]\n\n"
            counts["amendment_versions"]+=1
        fence=chr(96)*4
        body+="## Source diff\n\n"+fence+"diff\n"+patch+"\n"+fence+"\n"
        (root/(file+".md")).write_text(body,encoding="utf-8")
        index.append(f"- [[Constitution/Reconstructed History/{file}|Version {label}]]")
        counts["versions"]+=1
        if "not yet imported" in patch.lower():counts["versions_with_explicit_missing_wording"]+=1
    (root/"Index.md").write_text("\n".join(index)+"\n",encoding="utf-8")
    (root/"manifest.json").write_text(json.dumps({"source":URL,"pinned_commit":PIN,"counts":dict(counts),"verification":"unofficial_reconstruction"},indent=2)+"\n")
    print(dict(counts),flush=True)
if __name__=="__main__":main()
