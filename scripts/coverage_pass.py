"""Conservative second-pass navigation, source-ID catalogue and amendment URL verification.
Public-safe output: source pointers, line numbers and factual metadata only.
"""
import collections
import hashlib
import json
import re
import urllib.request
from pathlib import Path
ROOT=Path("vault")
GAZ_REPO="courtreach/gazette-index"
GAZ_PIN="becabd74c24185dd6e58a8239eea978f8bd64458"
GAZ_URL=f"https://raw.githubusercontent.com/{GAZ_REPO}/{GAZ_PIN}/catalogue.jsonl"
GAZ_SOURCE=f"https://github.com/{GAZ_REPO}/blob/{GAZ_PIN}/catalogue.jsonl"
def write(path,content):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(content,encoding="utf-8")
def js(path,obj):
    write(path,json.dumps(obj,ensure_ascii=False,indent=2)+"\n")
def read_meta(lines):
    if not lines or lines[0]!="---":return None,0
    meta={}
    for i,line in enumerate(lines[1:],1):
        if line=="---":return meta,i+1
        k,sep,v=line.partition(": ")
        if sep:
            try:meta[k]=json.loads(v)
            except ValueError:pass
    return None,0
EXPLICIT=re.compile(r"^\s*(?:#{1,6}\s*)?(?:\*\*)?(section|rule|regulation|article|clause)\s+(\d{1,4}[A-Z]{0,5})\s*(?:[.:\u2013\u2014-]|\s+\*\*)",re.I)
NUMBERED=re.compile(r"^\s*(?:#{1,6}\s*)?(?:\*\*)?(\d{1,4}[A-Z]{0,4})\.\s+(?:[A-Z][^\n]{1,180})(?:\.|:)\s*$")
def second_pass():
    out=ROOT/"Provision Navigation"
    groups=collections.defaultdict(list)
    stats=collections.Counter()
    missing=collections.Counter()
    records=[]
    for source in ("Statutes","Additional Documents"):
        for p in sorted((ROOT/source).rglob("*.md")):
            lines=p.read_text(encoding="utf-8").splitlines()
            m,start=read_meta(lines)
            if m is None:continue
            key=p.relative_to(ROOT).with_suffix("").as_posix()
            original="Provisions/"+(key.split("/",1)[1] if source=="Statutes" else "additional/"+key.split("/",1)[1])
            if (ROOT/(original+".md")).exists():
                stats["already_indexed"]+=1;continue
            stats["second_pass_documents"]+=1
            typ=str(m.get("kind") or m.get("document_type") or "unknown")
            by_type=typ.lower()
            matches=[]
            for i,line in enumerate(lines[start:],start):
                if line.startswith("## Research notes") or line.startswith("## Constitutional reference candidates"):break
                a=EXPLICIT.match(line)
                if a:matches.append((a.group(1).lower(),a.group(2).upper(),i+1))
            freq=collections.Counter((k,n) for k,n,_ in matches)
            candidates=[(k,n,i) for k,n,i in matches if freq[k,n]==1]
            # Generic numbered lists can only be navigation candidates, not sections.
            if not candidates and any(t in by_type for t in ("act","rules","regulation","legislation","code")):
                nums=[]
                for i,line in enumerate(lines[start:],start):
                    if line.startswith("## Research notes"):break
                    a=NUMBERED.match(line)
                    if a:nums.append(("numbered-heading",a.group(1).upper(),i+1))
                freq=collections.Counter(n for _,n,_ in nums)
                if len(nums)>=3 and len(freq)==len(nums) and nums[0][1] in ("1","2"):
                    candidates=nums
            if not candidates:
                missing[typ]+=1
                records.append(dict(source=key,kind=typ,status="no_confident_numbered_heading"))
                continue
            jur=key.split("/")[1] if source=="Statutes" else "additional-"+key.split("/")[1]
            rel="Provision Navigation/"+("primary/"+key.split("/",1)[1] if source=="Statutes" else "additional/"+key.split("/",1)[1])
            body=["# Source-line navigation candidates","","Original: [["+key+"]]","","The following source-line numbers refer to the existing Markdown file at the time of indexing. Explicit labels and numbered heading candidates are not verified statutory section boundaries.",""]
            for kind,n,line in candidates:
                body.extend([f"## {kind.title()} {n}","",f"Source line: {line}. [[{key}|Open original source note]].",""])
                stats["navigation_candidates"]+=1
            write(ROOT/(rel+".md"),"\n".join(body)+"\n")
            groups[jur].append(rel)
            stats["new_navigation_documents"]+=1
            records.append(dict(source=key,kind=typ,status="navigation_candidates",note=rel,count=len(candidates)))
    index=["# Second-pass provision navigation","","These are source pointers, not asserted provisions. Documents without trustworthy headings remain available in full source notes.",""]
    for jur,notes in sorted(groups.items()):
        rel="Provision Navigation/Groups/"+hashlib.sha256(jur.encode()).hexdigest()[:16]
        write(ROOT/(rel+".md"),"# "+jur+"\n\n"+"\n".join(f"- [[{p}]]" for p in notes)+"\n")
        index.append(f"- [[{rel}|{jur}]] — {len(notes)} notes")
    write(out/"Index.md","\n".join(index)+"\n")
    js(Path("data/second-pass-manifest.json"),dict(stats)|{"remaining_without_confident_headings":sum(missing.values()),"remaining_by_source_type":dict(missing),"verification":"source_line_navigation_only"})
    write(Path("data/second-pass-coverage.jsonl"),"".join(json.dumps(r,ensure_ascii=False)+"\n" for r in records))
    print(dict(stats),flush=True)
def gazette():
    with urllib.request.urlopen(GAZ_URL,timeout=120) as f:raw=f.read(80*1024*1024)
    groups=collections.defaultdict(list);seen=set();bad=duplicates=0
    for line in raw.decode("utf-8").splitlines():
        r=json.loads(line);ident=str(r.get("id",""))
        m=re.fullmatch(r"CG-[A-Z]{2}-[EW]-(\d{2})(\d{2})(\d{4})-\d+",ident,re.I)
        if not m:bad+=1;continue
        if ident in seen:duplicates+=1;continue
        seen.add(ident)
        date=f"{m[3]}-{m[2]}-{m[1]}"
        part=str(r.get("part") or "").replace("|","/").replace("\n"," ")
        groups[date[:7]].append((date,ident,part))
    out=ROOT/"Gazette/Central Catalogue"
    index=["# Gazette of India source-ID catalogue","","Source: [pinned catalogue]("+GAZ_SOURCE+"). Metadata only; no Gazette text or names reproduced. Dates encoded in IDs are not commencement dates. Retrieve instruments from [e-Gazette](https://egazette.gov.in/).",""]
    for month,rows in sorted(groups.items()):
        index.append(f"- [[Gazette/Central Catalogue/{month}|{month}]] — {len(rows):,} IDs")
        write(out/(month+".md"),"# Gazette IDs — "+month+"\n\n| ID | Encoded date | Part |\n|---|---|---|\n"+"\n".join(f"| {i} | {d} | {p} |" for d,i,p in sorted(rows))+"\n")
    write(out/"Index.md","\n".join(index)+"\n")
    result=dict(source=GAZ_SOURCE,sha256=hashlib.sha256(raw).hexdigest(),source_rows=len(seen)+bad+duplicates,distinct_valid_ids=len(seen),invalid_ids=bad,duplicate_ids=duplicates,months=len(groups),verification="metadata_only")
    js(out/"manifest.json",result);print(result,flush=True)
def amendments():
    # Source discovery only; public repository does not republish more Act text.
    from bs4 import BeautifulSoup
    from urllib.parse import urljoin,urlparse
    import requests
    lib="https://library.brambedkar.in/amendment-acts/"
    units=["","first","second","third","fourth","fifth","sixth","seventh","eighth","ninth","tenth","eleventh","twelfth","thirteenth","fourteenth","fifteenth","sixteenth","seventeenth","eighteenth","nineteenth"]
    tens=["","","twenty","thirty","forty","fifty","sixty","seventy","eighty","ninety"]
    ordt=["","","twentieth","thirtieth","fortieth","fiftieth","sixtieth","seventieth","eightieth","ninetieth"]
    def ordinal(n):
        if n<20:return units[n]
        if n<100:return tens[n//10]+"-"+units[n%10] if n%10 else ordt[n//10]
        return "one hundredth" if n==100 else "one hundred and "+units[n-100]
    def norm(s):return re.sub("[^a-z]","",s.lower()).replace("hundredand","hundred")
    lookup={norm(ordinal(n)):n for n in range(1,107)}
    links={2:"https://www.legislative.gov.in/static/uploads/2025/07/38ef0247f825a631d62ae585a9bf529c.pdf"}
    err=None
    try:
        r=requests.get(lib,timeout=45);r.raise_for_status()
        soup=BeautifulSoup(r.content,"html.parser")
        for heading in soup.find_all(["h2","h3","h4","h5","h6"]):
            title=heading.get_text(" ",strip=True)
            if re.match(r"(?i)SOR\b",title):continue
            m=re.search(r"(?i)constitution\s*\(([^)]+?)\s+amendment\)\s*act",title)
            if not m:continue
            n=lookup.get(norm(m.group(1)))
            if not n:continue
            # Select nearest container with a single amendment title and an explicit PDF link.
            for container in list(heading.parents)[:5]:
                if len(re.findall(r"(?i)constitution\s*\([^)]+?\s+amendment\)\s*act",container.get_text(" ",strip=True)))!=1:break
                for a in container.find_all("a",href=True):
                    u=urljoin(r.url,a["href"])
                    if urlparse(u).scheme=="https" and (urlparse(u).path.lower().endswith(".pdf") or "read now" in a.get_text(" ",strip=True).lower()):
                        links.setdefault(n,u)
                if n in links:break
    except Exception as e:err=str(e)
    root=ROOT/"Constitution/Amendment Sources"
    index=["# Amendment instrument source discovery","","Sources: [Legislative Department](https://www.legislative.gov.in/documents/constitution-of-india) and [independent digital library]("+lib+"). Discovered links are candidates requiring verification; no new text reproduced.",""]
    for n in range(1,107):
        row=f"- [[Constitution/Amendments/Amendment {n:03d}|Amendment {n:03d}]]"
        if n in links:row+=f" — [source candidate]({links[n]})"
        elif n in (1,106):row+=f" — [[Constitution/Amendment Texts/Amendment {n:03d}|existing official PDF extraction]]"
        else:row+=" — individual source link unresolved"
        index.append(row)
    write(root/"Index.md","\n".join(index)+"\n")
    js(root/"manifest.json",dict(discovered_links=links,source=lib,library_error=err,verification="candidate_links_only"))
    print("Amendment source links",len(links),err,flush=True)
if __name__=="__main__":
    import sys
    for fn in (second_pass,gazette,amendments):
        try:fn()
        except Exception as e:
            print(fn.__name__,str(e),flush=True)
            js(Path("data")/(fn.__name__+"-error.json"),{"error":str(e)})
