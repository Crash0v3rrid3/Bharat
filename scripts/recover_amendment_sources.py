"""Discover government-hosted constitutional amendment PDFs and verify their identity.

Public output contains only links, fingerprints and extraction diagnostics.
Optional local output contains text layers for private review, not verified operative law.
"""
import argparse
import collections
import concurrent.futures
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup
import pymupdf

ALT = "https://constitutionofindia.in/the-constitution-amendment-acts/"
MIRROR = "https://dearcolleague.in/constitution/amendments"
REG = "https://bombayhighcourt.gov.in/bhc/libweb/misc/coi/New-constitution_amendment.html"
DIRECT = {
    1:"f3789482ad0dfee795e54fb88c0401e6", 2:"38ef0247f825a631d62ae585a9bf529c",
    4:"68badaa2da25d641c51992f854344773", 15:"e783be6f8c7c01084bd341be7389878b",
    26:"c61e222417607ab6e944b07f79b55d1b", 65:"17b7a09c7b1fbb07df2a26209e631d7b",
    69:"cb901ee7998206ee9f74849dff237ade", 93:"aa777da5ac292230760bcc5778f5e0cc",
    94:"9dc56d2e8add2dcaa2bc7c53cc6f6a04", 96:"534530333a967f990e4a48baca37fb81",
    36:"2a875dab390ddae1419f7f050ccd6ed0", 66:"ea709c4d92276c96a05a4a72b4f032c9",
    79:"f44bc2266c00bac19672e503dcf056a2", 101:"a4250c5ad613af2f4f9347ef45add1db",
    102:"8c366f8ebe268d1bee2992bfb4ae9db1", 103:"1e84d2ca7394641dfb2653b0a5ef0e86",
    104:"e8e83c0faf01f4dc4fdad9ef4d37f556", 105:"f98100221cb33fa76e84162532b48d56",
    106:"677f65dda7c606ba1d13b8430af70555",
}
DIRECT = {n:"https://www.legislative.gov.in/static/uploads/2025/07/"+v+".pdf" for n,v in DIRECT.items()}
PDF_HOSTS={"www.legislative.gov.in","legislative.gov.in","cdnbbsr.s3waas.gov.in",
           "cdn.s3waas.gov.in","lddashboard.legislative.gov.in","www.lddashboard.legislative.gov.in",
           "indiacode.gov.in","upload.indiacode.nic.in","www.indiacode.nic.in","egazette.gov.in"}
HTML_HOSTS={"constitutionofindia.in","www.constitutionofindia.in","dearcolleague.in","www.dearcolleague.in"}
SMALL="zero first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth".split()
TENS={2:"twenty",3:"thirty",4:"forty",5:"fifty",6:"sixty",7:"seventy",8:"eighty",9:"ninety"}
TENTH={2:"twentieth",3:"thirtieth",4:"fortieth",5:"fiftieth",6:"sixtieth",7:"seventieth",8:"eightieth",9:"ninetieth"}

def ordinal(n):
    if n<20: return SMALL[n]
    if n<100: return TENTH[n//10] if n%10==0 else TENS[n//10]+" "+SMALL[n%10]
    if n==100: return "one hundredth"
    return "one hundred and "+SMALL[n-100]

def normal(s):
    return re.sub(r"\s+"," ",re.sub(r"[^a-z0-9]+"," ",s.lower())).strip()
def forms(n):
    s=ordinal(n)
    result={s,s.replace("hundred and ","hundred ")}
    suffix="th" if 11<=n%100<=13 else {1:"st",2:"nd",3:"rd"}.get(n%10,"th")
    result.add(str(n)+suffix)
    if n==78: result.add("seventy eight")
    if n==101: result.add("one hundred one")
    return result
WORDS={s:n for n in range(1,107) for s in forms(n)}

def title_number(title):
    # Exclude bills and explanatory statements; use the ordinal inside parentheses.
    if re.search(r"\b(?:SOR|bill|statement of objects)\b",title,re.I): return None
    m=re.search(r"\bconstitution\s*\(([^)]+)\)\s*act\b",title,re.I)
    if not m: return None
    return WORDS.get(normal(re.sub(r"\bamendment\b","",m[1],flags=re.I)))

def allowed(url,hosts):
    p=urlparse(url)
    return p.scheme=="https" and p.hostname in hosts and not p.username and not p.password

def fetch(url,hosts,limit):
    # Bound redirects to known hosts, avoid arbitrary targets from scraped HTML.
    for _ in range(4):
        if not allowed(url,hosts): raise ValueError("unapproved source host")
        with requests.get(url,timeout=(8,18),stream=True,allow_redirects=False,
                          headers={"User-Agent":"IndiaLegalVault/2.0 (source verification)"}) as r:
            if 300<=r.status_code<400:
                url=urljoin(url,r.headers["Location"])
                continue
            r.raise_for_status()
            raw=bytearray()
            for chunk in r.iter_content(65536):
                raw.extend(chunk)
                if len(raw)>limit: raise ValueError("source size limit exceeded")
            return bytes(raw),url
    raise ValueError("redirect limit")

def html(url):
    raw,final=fetch(url,HTML_HOSTS,5*1024*1024)
    return BeautifulSoup(raw,"html.parser"),final

def discover():
    result=collections.defaultdict(list)
    errors=[]
    for n,url in DIRECT.items():
        result[n].append(("legislative_department_direct",url))
    try:
        page,final=html(ALT)
        for a in page.find_all("a",href=True):
            n=title_number(a.get_text(" ",strip=True))
            u=urljoin(final,a["href"])
            if n and allowed(u,PDF_HOSTS):
                result[n].append(("alternate_catalogue",u))
    except Exception as e: errors.append({"source":ALT,"error":str(e)})
    # Duplicate URLs assigned to different amendments are not safe to trust.
    owners=collections.defaultdict(set)
    for n,items in result.items():
        for _,url in items: owners[url].add(n)
    duplicates={u:sorted(v) for u,v in owners.items() if len(v)>1}
    return result,duplicates,errors

def identity(n,pages):
    # The heading must explicitly identify the ordinal and enacted Act, not
    # merely mention a constitutional amendment in commentary or a later law.
    if not pages: return False
    head="\n".join(pages[:min(8,len(pages))])
    for match in re.finditer(r"(?:\bthe\s+)?constitution\s*\(([^)]{1,100})\)\s*act\b",head,re.I):
        found=WORDS.get(normal(re.sub(r"\bamendment\b","",match[1],flags=re.I)))
        if found==n and re.search(r"\b(?:be\s+it\s+enacted|this\s+act\s+may\s+be\s+called)\b",head,re.I):
            return True
    return False

def self_test():
    assert title_number("The Constitution (Thirty-sixth Amendment) Act, 1975")==36
    assert title_number("The Constitution (One Hundred and Fifth Amendment) Act, 2021")==105
    assert title_number("SOR, The Constitution (Ninety-fourth Amendment) Act, 2006") is None
    assert identity(36,["THE CONSTITUTION (THIRTY-SIXTH AMENDMENT) ACT, 1975\nBE it enacted by Parliament"])
    assert not identity(36,["THE CONSTITUTION (TWENTY-SIXTH AMENDMENT) ACT, 1971\nBE it enacted by Parliament"])
    assert not identity(36,["Constitution (Thirty-sixth Amendment) Act, 1975"])

def recover(n,candidates,duplicates,local):
    issues=[]
    # Also retain landing-page candidates even when automated fetching is blocked.
    landing=MIRROR+"/"+str(n)
    def try_pdf(origin,url):
        if url in duplicates:
            issues.append({"origin":origin,"url":url,"error":"same URL assigned to multiple amendment numbers"})
            return None
        try:
            raw,final=fetch(url,PDF_HOSTS,30*1024*1024)
            if not raw.startswith(b"%PDF"): raise ValueError("not a PDF")
            with pymupdf.open(stream=raw,filetype="pdf") as pdf:
                pages=[page.get_text(sort=True) for page in pdf]
            result={"status":"identity_candidate" if identity(n,pages) else "requires_manual_review",
                    "source_pdf":final,"origin":origin,"sha256":hashlib.sha256(raw).hexdigest(),
                    "pages":len(pages),"blank_text_pages":sum(not p.strip() for p in pages),
                    "text_characters":sum(len(p.strip()) for p in pages)}
            if result["status"]!="identity_candidate":
                issues.append({**result,"error":"expected enacted-act identity not established in text layer"})
                return None
            if local:
                title=f"Amendment {n:03d}"
                note=local/(title+".md")
                note.parent.mkdir(parents=True,exist_ok=True)
                body="\n\n".join(f"## Source page {i+1}\n\n{p}" for i,p in enumerate(pages))
                note.write_text("# "+title+"\n\nSource: "+final+"\n\nPDF SHA-256: "+result["sha256"]+
                                "\n\nUnverified text-layer extraction; compare with the original and review redistribution terms.\n\n"+body+"\n",encoding="utf-8")
            return result
        except Exception as e:
            issues.append({"origin":origin,"url":url,"error":str(e)})
            return None
    for origin,url in dict.fromkeys(candidates):
        if result:=try_pdf(origin,url):
            return {**result,"landing_candidate":landing,"failed_candidates":issues}
    try:
        page,final=html(landing)
        for a in page.find_all("a",href=True):
            url=urljoin(final,a["href"])
            if "download pdf" in a.get_text(" ",strip=True).lower() and allowed(url,PDF_HOSTS):
                if result:=try_pdf("mirror_landing",url):
                    return {**result,"landing_candidate":landing,"failed_candidates":issues}
    except Exception as e: issues.append({"origin":"mirror_landing","url":landing,"error":str(e)})
    return {"status":"requires_manual_review","landing_candidate":landing,"failed_candidates":issues}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--retry-missing",action="store_true",help="Keep prior positive source matches; retry only unresolved records")
    p.add_argument("--local-text",type=Path,help="Extract matching PDFs into a private local directory")
    p.add_argument("--workers",type=int,default=4)
    a=p.parse_args()
    self_test()
    if a.self_test: return
    if a.local_text and not a.local_text.resolve().is_relative_to(Path("local").resolve()):
        p.error("--local-text must be under the git-ignored local/ directory")
    sources,duplicates,errors=discover()
    root=Path("vault/Constitution/Amendment Sources")
    previous={}
    if a.retry_missing and (root/"recovery-manifest.json").is_file():
        previous=json.loads((root/"recovery-manifest.json").read_text())["records"]
    retained={k:v for k,v in previous.items() if v["status"]=="identity_candidate"} if not a.local_text else {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1,min(a.workers,4))) as pool:
        futures={n:pool.submit(recover,n,sources[n],duplicates,a.local_text) for n in range(1,107) if str(n) not in retained}
        records={str(n):retained[str(n)] if str(n) in retained else futures[n].result() for n in range(1,107)}
    counts=collections.Counter(v["status"] for v in records.values())
    root=Path("vault/Constitution/Amendment Sources")
    root.mkdir(parents=True,exist_ok=True)
    manifest={"verification":"source_identity_candidate_only","counts":dict(counts),
              "source_register":REG,"alternate_catalogue":ALT,"duplicate_listing_links":duplicates,
              "source_discovery_errors":errors,"records":records}
    (root/"recovery-manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
    lines=["# Amendment PDF recovery", "", "Source identity candidates are not verified operative text.",
           "PDF hashes identify downloaded bytes. No full text is published by the workflow.", "",
           f"Identity candidates: {counts['identity_candidate']} / 106.", ""]
    for n,r in records.items():
        label=f"Amendment {int(n):03d}"
        link=f"[[Constitution/Amendments/{label}|{label}]]"
        if r["status"]=="identity_candidate":
            lines.append(f"- {link} — [PDF]({r['source_pdf']}) — identity candidate")
        else:
            lines.append(f"- {link} — [landing-page candidate]({r['landing_candidate']}) — review required")
    (root/"Recovery.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(json.dumps({"counts":dict(counts),"duplicate_links":len(duplicates),"source_discovery_errors":errors}),flush=True)

if __name__=="__main__": main()
