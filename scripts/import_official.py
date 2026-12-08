"""Discover original amendment PDFs, archive text layers and monitor official source metadata.
Never reconstruct historical wording from a current consolidated edition.
"""
import argparse
import datetime
import hashlib
import json
import re
import time
from pathlib import Path
from urllib.parse import urljoin,urlparse
import requests
from bs4 import BeautifulSoup
import pymupdf

REG="https://bombayhighcourt.gov.in/bhc/libweb/misc/coi/New-constitution_amendment.html"
MIRROR="https://dearcolleague.in/constitution/amendments"
GAZ="https://egazette.gov.in/"
LEG="https://www.legislative.gov.in/documents"
EDITION_URLS=[
 ("2020-12-09","https://upload.indiacode.nic.in/showfile?actid=AC_PY_81_837_00101_00101_1612163968634&filename=the_constitution_of_india.pdf&type=actfile"),
 ("2024-05-01","https://www.legislative.gov.in/static/uploads/2025/08/cb1b190ea633a1746368ed1fac35fb30.pdf"),
 ("2026-09-10-preface","https://www.legislative.gov.in/static/uploads/2025/08/b9a933fb88c0a5afba254256bc55a3f0.pdf")
]
S=requests.Session()
S.headers["User-Agent"]="IndiaLegalVault/1.0 (private legal research, low-rate document retrieval)"
def fetch(url,limit=80*1024*1024):
    with S.get(url,timeout=(15,90),stream=True) as r:
        r.raise_for_status()
        data=bytearray()
        for chunk in r.iter_content(65536):
            data.extend(chunk)
            if len(data)>limit:raise ValueError("response exceeds size limit")
        return bytes(data),r.url
def soup(url):
    data,final=fetch(url,5*1024*1024)
    return BeautifulSoup(data,"html.parser"),final
def pdf(url):
    raw,final=fetch(url)
    if not raw.startswith(b"%PDF"):raise ValueError("not a PDF")
    with pymupdf.open(stream=raw,filetype="pdf") as doc:
        pages=[p.get_text(sort=True) for p in doc]
    if sum(len(p.strip()) for p in pages)<100:raise ValueError("no usable text layer; OCR/review required")
    return "\n\n".join(f"## Source page {i+1}\n\n{p}" for i,p in enumerate(pages)),{"source_pdf":final,"pdf_sha256":hashlib.sha256(raw).hexdigest(),"pages":len(pages),"blank_text_pages":sum(not p.strip() for p in pages),"verification":"unverified_pdf_text_layer"}
def write_note(path,meta,title,body):
    path.parent.mkdir(parents=True,exist_ok=True)
    front="---\n"+"".join(f"{k}: {json.dumps(v,ensure_ascii=False)}\n" for k,v in meta.items())+"---\n"
    path.write_text(front+"\n# "+title+"\n\n"+body+"\n",encoding="utf-8")
def monitor():
    out=Path("data/official")
    out.mkdir(parents=True,exist_ok=True)
    manifest={}
    for key,url in [("constitutional_amendments",REG),("legislative_department",LEG),("gazette",GAZ)]:
        try:
            html,final=soup(url)
            if key=="constitutional_amendments":
                rows=[]
                for tr in html.find_all("tr"):
                    cells=[" ".join(td.stripped_strings) for td in tr.find_all("td")]
                    if len(cells)>=9 and cells[0].strip().isdigit() and "amend" in cells[1].lower():
                        rows.append(dict(serial=cells[0],title=cells[1].split("This Amendment")[0].strip(),gazette=cells[2],assent=cells[3],enforcement_as_listed=cells[4],affected_provisions_as_listed=cells[8]))
                if len(rows)<100:raise ValueError(f"only {len(rows)} amendment rows; possible source layout change")
                data=rows
            elif key=="gazette":
                ids=sorted(set(re.findall(r"\bCG-[A-Z]{2}-[EW]-\d{8}-\d+\b",html.get_text(" ",strip=True))))
                if not ids:raise ValueError("no Gazette IDs found")
                data=ids
            else:
                data=sorted(set((" ".join(a.stripped_strings),urljoin(final,a["href"])) for a in html.find_all("a",href=True) if re.search(r"act|constitution|amendment|ordinance|bill",a.get_text(" ",strip=True),re.I)))
                if not data:raise ValueError("no relevant document links; dynamic portal requires review")
            payload={"source":final,"records":data,"warning":"Source register only. Dates and legal effect require Gazette verification."}
            serialized=json.dumps(payload,ensure_ascii=False,sort_keys=True,indent=2)+"\n"
            path=out/(key+".json");path.write_text(serialized,encoding="utf-8")
            manifest[key]={"records":len(data),"sha256":hashlib.sha256(serialized.encode()).hexdigest()}
        except Exception as e:
            manifest[key]={"error":str(e),"source":url}
    (out/"monitor-status.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+"\n")
    print(manifest,flush=True)
def amendments():
    out=Path("vault/Constitution/Amendment Texts")
    out.mkdir(parents=True,exist_ok=True)
    listing,final=soup(MIRROR)
    links={}
    for a in listing.find_all("a",href=True):
        u=urljoin(final,a["href"])
        m=re.fullmatch(r"/constitution/amendments/(\d{1,3})/?",urlparse(u).path)
        if m and urlparse(u).netloc==urlparse(final).netloc:
            n=int(m.group(1))
            if 1<=n<=106:links[n]=u
    if len(links)<100:raise RuntimeError(f"Only {len(links)} amendment links discovered")
    results={}
    for n in range(1,107):
        try:
            if n not in links:raise ValueError("no source link")
            page=links[n]
            html,final=soup(page)
            a=next((x for x in html.find_all("a",href=True) if "download pdf" in x.get_text(" ",strip=True).lower()),None)
            if a is None:raise ValueError("no explicit PDF download link")
            u=urljoin(final,a["href"])
            body,meta=pdf(u)
            # verify that it resembles the intended statutory source, not a login/error PDF
            if not re.search(r"constitution",body[:10000],re.I) or not re.search(r"amend",body[:10000],re.I):
                raise ValueError("document identity not confirmed from extracted text")
            meta.update(source_landing=page,source_register=REG,amendment_number=n,kind="amendment_text")
            title=f"Amendment {n:03d}"
            write_note(out/(title+".md"),meta,title,"[[Constitution/Amendments/"+title+"|Amendment register entry]]\n\nPDF text-layer extraction; compare with original signed instrument. No inference about commencement.\n\n"+body)
            results[str(n)]={"status":"text_extracted",**meta}
        except Exception as e:
            results[str(n)]={"status":"needs_review","error":str(e),"source_landing":links.get(n)}
        time.sleep(.35)
    (out/"Index.md").write_text("# Amendment instruments\n\n"+ "\n".join(f"- [[Constitution/Amendment Texts/Amendment {int(n):03d}|Amendment {int(n):03d}]]" if v["status"]=="text_extracted" else f"- Amendment {int(n):03d}: source review required" for n,v in results.items())+"\n",encoding="utf-8")
    (out/"manifest.json").write_text(json.dumps(results,ensure_ascii=False,indent=2)+"\n")
    print("Amendment text extraction:",sum(v["status"]=="text_extracted" for v in results.values()),"/ 106",flush=True)
def editions():
    out=Path("vault/Constitution/Historical Editions")
    out.mkdir(parents=True,exist_ok=True)
    results={}
    for label,url in EDITION_URLS:
        try:
            body,meta=pdf(url)
            meta.update(edition_label=label,kind="historical_edition")
            write_note(out/(label+".md"),meta,"Constitution — "+label,"Source edition/prelude date label, not a claim of operative wording at every instant. Extracted text may contain parallel-language text or layout artifacts.\n\n"+body)
            results[label]={"status":"text_extracted",**meta}
        except Exception as e:results[label]={"status":"needs_review","error":str(e),"source":url}
    (out/"Index.md").write_text("# Historical editions\n\n"+"\n".join(f"- [[Constitution/Historical Editions/{k}|{k}]]" if v["status"]=="text_extracted" else f"- {k}: needs review" for k,v in results.items())+"\n",encoding="utf-8")
    (out/"manifest.json").write_text(json.dumps(results,ensure_ascii=False,indent=2)+"\n")
    print("Historical editions:",results,flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--monitor-only",action="store_true");a=p.parse_args()
    monitor()
    if not a.monitor_only:
        amendments();editions()
