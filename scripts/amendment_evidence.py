"""Recover amendment-document text privately and publish only source evidence.

The public graph keeps fingerprints, dates as listed in the court register,
page locators and operation candidates. The local export is ignored by Git.
No reconstruction of missing prior wording or operative dates is inferred.
"""
import argparse
import collections
import concurrent.futures
import hashlib
import os
import json
import re
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import urlsplit,urljoin

import pymupdf
from bs4 import BeautifulSoup
from recover_amendment_sources import fetch, identity, title_number, PDF_HOSTS, REG, normal

ROOT=Path("vault")
OUT=ROOT/"Constitution/Instrument Evidence"
DATA=Path("data/amendment-evidence")
ROUTE=ROOT/"Constitution/Amendment Sources/source-route-manifest.json"
HOSTS=PDF_HOSTS|{"bombayhighcourt.gov.in","www.bombayhighcourt.gov.in","prsindia.org","www.prsindia.org","eparlib.sansad.in","legalaidclinic.puchd.ac.in","dtf.in","www.ppsingh.org","dearcolleague.in","www.dearcolleague.in"}
ALTERNATE={66:["https://www.legislative.gov.in/static/uploads/2025/07/ea709c4d92276c96a05a4a72b4f032c9.pdf"],72:["https://cdnbbsr.s3waas.gov.in/s380537a945c7aaa788ccfcdf1b99b5d8f/uploads/2023/03/202310191777381238.pdf"],91:["https://cdnbbsr.s3waas.gov.in/s380537a945c7aaa788ccfcdf1b99b5d8f/uploads/2023/03/202310191547304399.pdf","https://dearcolleague.in/constitution/amendments/91.pdf"],92:["https://www.legislative.gov.in/static/uploads/2025/07/2e3c0925d75850f85cafbf34aa72eb31.pdf","https://cdnbbsr.s3waas.gov.in/s380537a945c7aaa788ccfcdf1b99b5d8f/uploads/2023/03/202310191652938261.pdf","https://dearcolleague.in/constitution/amendments/92.pdf"]}
COMP="https://eparlib.sansad.in/bitstream/123456789/63/1/Constitution_Amendment_India_LS_2008.pdf"
EDITION_URLS=[
    "https://www.indiacode.nic.in/bitstream/123456789/16124/1/the_constitution_of_india.pdf",
    "https://legalaidclinic.puchd.ac.in/pdf/the-constitution-of-india.pdf",
    "https://dtf.in/wp-content/files/The_Constitution_of_India_as_on_9th_December_2020_as_on_Ministry_of_Laws_website-30.11.2021.pdf",
]
OP=re.compile(r"\b(Article(?:s)?|Schedule|Scedule|Scheldule|Part(?:s)?)\s+(Amended|Inserted|Substituted|Omitted|Ommited|Repealed|Added)\s*:\s*",re.I)
TOKEN=re.compile(r"(?<![0-9A-Za-z])\d{1,3}(?:[ -]?[A-Z]{1,4})?(?![0-9A-Za-z])")
ART_RE=re.compile(r"(?im)^\s*(?:\d{1,3}[.)]\s*)?(Amendment|Insertion|Substitution|Omission|Repeal)\s+of\s+(?:new\s+)?article\s+(\d{1,3}[A-Z-]{0,5})\b")
def write(p,s):
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding="utf-8")
def dump(p,x):write(p,json.dumps(x,ensure_ascii=False,indent=2)+"\n")
def sha(b):return hashlib.sha256(b).hexdigest()
def txt(s):return " ".join(str(s or "").split())
def esc(s):return txt(s).replace("|","/").replace("[","(").replace("]",")").replace("<","&lt;").replace(">","&gt;")
def article_map():
    return {p.stem.removeprefix("Article ").upper().replace("-",""):p.relative_to(ROOT).with_suffix("").as_posix() for p in (ROOT/"Constitution/Articles").glob("Article *.md")}
def normalize_article(s):return re.sub(r"[\s-]","",s).upper()
def article_order(a):
    m=re.fullmatch(r"(\d+)([A-Z]*)",a)
    if not m:return (0,0)
    suffix=0
    for c in m[2]:suffix=suffix*26+ord(c)-64
    return (int(m[1]),suffix)
def article_refs(s,valid):
    result=set();ranges=[]
    # Expand only unambiguous ranges sharing the numeric base, e.g. 243ZA to 243ZG.
    for m in re.finditer(r"\b(\d{1,3}[A-Z-]*)\s+(?:to|through)\s+(\d{1,3}[A-Z-]*)\b",s,re.I):
        a,b=map(normalize_article,m.groups())
        ka,kb=article_order(a),article_order(b)
        if a in valid and b in valid and ka[0]==kb[0] and ka<=kb:
            result.update(t for t in valid if ka<=article_order(t)<=kb)
        else:ranges.append((a,b))
    # Restrict standalone identifiers to the numeric list portion rather than
    # interpreting numbers in explanatory prose as articles.
    s=re.split(r"\b(?:Part|Schedule|Preamble)\b",s,1,flags=re.I)[0]
    for m in re.finditer(r"\b(\d{1,3})(?:-?([A-Z]{1,4}))?\b",s):
        k=m[1]+(m[2] or "")
        if k in valid:result.add(k)
    return sorted(result,key=article_order),ranges
def register():
    try:raw,url=fetch(REG,HOSTS,5*1024*1024)
    except Exception:raw,url=fetch(REG.replace("://bombayhighcourt.","://www.bombayhighcourt."),HOSTS,5*1024*1024)
    soup=BeautifulSoup(raw,"html.parser")
    result={}
    for tr in soup.find_all("tr"):
        cells=tr.find_all("td",recursive=False)
        if len(cells)<9:continue
        serial=txt(cells[0].get_text(" ",strip=True))
        if not serial.isdigit() or not 1<=int(serial)<=106:continue
        n=107-int(serial)
        title=txt(cells[1].get_text(" ",strip=True)).split("This Amendment")[0].strip()
        parsed=title_number(title.replace("Amendmendment","Amendment").replace("(Eight Amendment)","(Eighth Amendment)").replace("(One Hundred Amendment)","(One Hundredth Amendment)"))
        if parsed and parsed!=n:raise ValueError(f"register serial/title conflict: {n} vs {parsed}")
        if n in result:raise ValueError("duplicate register row")
        act_links=[]
        for a in cells[9].find_all("a",href=True) if len(cells)>9 else []:
            u=urljoin(url,a["href"])
            if urlsplit(u).hostname in HOSTS and ".pdf" in u.lower():act_links.append(u)
        # Only public court citation links; no party names or case text.
        challenges=sorted({urljoin(url,a["href"]) for a in cells[1].find_all("a",href=True) if urlsplit(urljoin(url,a["href"])).hostname=="digiscr.sci.gov.in"})
        result[n]={"serial":int(serial),"title_number_checked":parsed==n,
            "gazette_as_listed":txt(cells[2].get_text(" ",strip=True)),
            "assent_as_listed":txt(cells[3].get_text(" ",strip=True)),
            "enforcement_as_listed":txt(cells[4].get_text(" ",strip=True)),
            "bill_number_as_listed":txt(cells[6].get_text(" ",strip=True)),
            "affected_field":txt(cells[8].get_text(" ",strip=True)),
            "act_links":sorted(set(act_links)),"challenge_source_links":challenges}
    if set(result)!=set(range(1,107)):raise ValueError(f"register yielded {len(result)} of 106 rows")
    return result,sha(raw)
def pdf_bytes(url):
    raw,final=fetch(url.split("#",1)[0],HOSTS,120*1024*1024)
    if not raw.startswith(b"%PDF"):raise ValueError("response is not PDF")
    return raw,final
def page_text(page,ocr,force=False):
    s=page.get_text(sort=True)
    if (len(re.findall(r"[A-Za-z]",s))>=35 and not force) or not ocr:return s,"text_layer"
    # OCR is a last resort for image-only or practically empty text layers.
    pix=page.get_pixmap(matrix=pymupdf.Matrix(1.7,1.7),colorspace=pymupdf.csGRAY,alpha=False)
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)/"page.png";pix.save(p)
        proc=subprocess.run(["tesseract",str(p),"stdout","-l","eng","--psm","3"],capture_output=True,text=True,timeout=120,env=dict(os.environ,OMP_THREAD_LIMIT="1"))
        if proc.returncode:raise ValueError("OCR process failed")
        return proc.stdout,"ocr"
def extract(raw,ocr,force=False):
    with pymupdf.open(stream=raw,filetype="pdf") as doc:
        if len(doc)>1200:raise ValueError("PDF too large")
        if ocr and len(doc)>80:raise ValueError("OCR page bound")
        pages=[page_text(p,ocr,force) for p in doc]
    return pages
def export_private(local,n,pages,meta):
    if not local:return
    name=f"Amendment {n:03d}" if isinstance(n,int) else n
    front="---\n"+''.join(f"{k}: {json.dumps(v,ensure_ascii=False)}\n" for k,v in meta.items())+"---\n"
    body="\n\n".join(f"## Source page {page}\n\nExtraction: {method}.\n\n{s}" for page,s,method in pages)
    write(local/(name+".md"),front+"\n# "+name+"\n\nUnverified source transcription; preserve original and review OCR, SOR, footnotes and commencement separately.\n\n"+body+"\n")
def individual(n,route,entry,local,ocr):
    failures=[];candidates=[]
    if route["status"]!="official_compilation_scope":candidates.append((route["url"],route.get("sha256"),route["status"]))
    candidates.extend((u,None,"alternate_source_candidate") for u in ALTERNATE.get(n,[]))
    candidates.extend((u,None,"court_register_act_link") for u in entry.get("act_links",[]))
    candidates.append((f"https://bombayhighcourt.gov.in/bhc/libweb/misc/coi/constitution/act/ACT/C{n:03d}Act.pdf",None,"court_archive_candidate"))
    seen=set()
    for url,pinned,origin in candidates:
        if url in seen:continue
        seen.add(url)
        try:
            raw,final=pdf_bytes(url);h=sha(raw)
            if pinned and h!=pinned:raise ValueError("pinned source checksum changed")
            pages=extract(raw,False)
            if not identity(n,[p for p,_ in pages]) and ocr and len(pages)<=80:
                pages=extract(raw,True,True)
            check=identity(n,[p for p,_ in pages])
            if not check and ocr:
                # Retry only the first-page Act heading / enacting clause at
                # higher resolution; the full pages retain their own hashes.
                with pymupdf.open(stream=raw,filetype="pdf") as doc:
                    p=doc[0];r=p.rect
                    clip=pymupdf.Rect(r.x0+r.width*.1,r.y0+r.height*.43,r.x1-r.width*.1,r.y0+r.height*.85)
                    pix=p.get_pixmap(matrix=pymupdf.Matrix(3,3),clip=clip,colorspace=pymupdf.csGRAY,alpha=False)
                    with tempfile.TemporaryDirectory() as td:
                        image=Path(td)/"heading.png";pix.save(image)
                        proc=subprocess.run(["tesseract",str(image),"stdout","-l","eng","--psm","6"],capture_output=True,text=True,timeout=120,env=dict(os.environ,OMP_THREAD_LIMIT="1"))
                        check=not proc.returncode and identity(n,[proc.stdout])
            if not check:
                raise ValueError("identity not established from extracted enactment text")
            if any(len(re.findall(r"[A-Za-z]",p))<35 for p,_ in pages) and ocr and len(pages)<=80:
                pages=extract(raw,True)
            numbered=[(i+1,p,m) for i,(p,m) in enumerate(pages)]
            record=record_pages(n,numbered,final,h,origin,"individual_pdf")
            export_private(local,n,numbered,{"source_pdf":final,"pdf_sha256":h,"verification":"unreviewed_source_extraction","status":record["status"]})
            return record
        except Exception as exc:failures.append({"url":url,"error":str(exc)[:400]})
    return {"status":"source_review_required","failures":failures,"source_route":route}
def record_pages(n,pages,url,h,origin,scope):
    methods=collections.Counter(m for _,_,m in pages)
    operations=set()
    for i,p,_ in pages:
        for m in ART_RE.finditer(p):operations.add((m[1].lower(),normalize_article(m[2]),i))
    return {"status":"extracted_with_ocr_review" if methods["ocr"] else "text_layer_extracted",
            "source_pdf":url,"pdf_sha256":h,"source_route":origin,"scope":scope,
            "pages":[{"page":i,"method":m,"text_sha256":sha(p.encode()),"characters":len(p.strip())} for i,p,m in pages],
            "operation_heading_candidates":[{"operation":k,"article":a,"page":i} for k,a,i in sorted(operations)],
            "characters":sum(len(p.strip()) for _,p,_ in pages),
            "ocr_pages":methods["ocr"],"empty_pages":sum(not p.strip() for _,p,_ in pages)}
def compilation(recs,local):
    todo=[n for n,v in recs.items() if v["status"]=="source_review_required" and n<=94]
    if not todo:return
    try:
        raw,url=pdf_bytes(COMP);h=sha(raw);pages=extract(raw,False)
    except Exception as e:
        for n in todo:recs[n]["compilation_error"]=str(e)[:500]
        return
    starts=collections.defaultdict(list)
    # Only annexure window; exclude the contents, explanatory chapters,
    # and later appendices. Check the heading and enactment language.
    for i,(s,_) in enumerate(pages):
        if not 345<=i<=700:continue
        for m in re.finditer(r"(?im)^[ \t]*(?:the\s+)?constitution\s*\(([^)]{1,100})\)\s*act\s*,?\s*(?:19|20)\d{2}",s):
            n=title_number(m.group())
            if n and 1<=n<=94 and identity(n,[s[m.start():]+ "\n"+(pages[i+1][0] if i+1<len(pages) else "")]):
                starts[n].append((i,m.start()))
    for n in todo:
        # Accept only single unambiguous heading with a subsequent distinct
        # next-Act boundary. This prevents silently combining two Acts.
        if len(starts[n])!=1 or len(starts[n+1])!=1:continue
        (a,off),(b,end)=starts[n][0],starts[n+1][0]
        if not (a<=b and b-a<=40):continue
        chunk=[]
        for i in range(a,b+1):
            s,m=pages[i];lo=off if i==a else 0;hi=end if i==b else len(s)
            if s[lo:hi].strip():chunk.append((i+1,s[lo:hi],m))
        if not identity(n,[s for _,s,_ in chunk]):continue
        recs[n]=record_pages(n,chunk,url,h,"lok_sabha_2008_annexure_A","bounded_compilation_extract")
        export_private(local,n,chunk,{"source_pdf":url,"pdf_sha256":h,"verification":"unreviewed_compilation_extract","status":recs[n]["status"]})
def edition(local):
    errors=[]
    for url in EDITION_URLS:
        try:
            raw,final=pdf_bytes(url);pages=extract(raw,False)
            first=txt(" ".join(s for s,_ in pages[:4]))
            if not re.search(r"\b9\s*(?:th)?\s+December\s*,?\s*2020\b",first,re.I):raise ValueError("December 2020 edition date not confirmed")
            if len(pages)<200 or sum(len(s.strip()) for s,_ in pages)<100000:raise ValueError("incomplete edition candidate")
            meta={"status":"text_layer_extracted","source_pdf":final,"pdf_sha256":sha(raw),
                  "pages":len(pages),"blank_text_pages":sum(not s.strip() for s,_ in pages),
                  "text_characters":sum(len(s.strip()) for s,_ in pages),"edition_label":"2020-12-09",
                  "source_host":urlsplit(final).hostname,"verification":"dated_edition_text_layer_not_legal_verification"}
            export_private(local,"Constitution 2020-12-09",[(i+1,s,m) for i,(s,m) in enumerate(pages)],meta)
            return meta
        except Exception as e:errors.append({"url":url,"error":str(e)[:400]})
    return {"status":"source_review_required","errors":errors}
def history(recs):
    rows=[]
    for p in sorted((ROOT/"Constitution/Reconstructed History").glob("Version *.md")):
        s=p.read_text(encoding="utf-8")
        # Upstream diffs contain explicit placeholders; do not infer historical
        # wording from present text or substitute an entire amendment.
        if not re.search(r"(?i)(?:historical wording (?:not available|missing)|missing historical wording|original (?:wording|text) (?:unavailable|not available)|text not available|wording unavailable|historical text (?:missing|unavailable)|original text not reproduced|wording not available|not reconstructed|pre-amendment (?:text|wording) (?:not available|missing))",s):continue
        v=re.match(r"Version (\d+)(?:\.\d+)? ",p.stem)
        if not v:continue
        n=int(v[1]);route=recs.get(n,{})
        rows.append({"note":p.relative_to(ROOT).with_suffix("").as_posix(),"amendment_number_candidate":n,
                     "source_pdf":route.get("source_pdf"),"extraction_status":route.get("status"),
                     "verification":"source_route_only_missing_historical_wording_not_restored"})
    return rows
def run(local,ocr,retry=False):
    previous=json.loads((DATA/"manifest.json").read_text()) if retry and (DATA/"manifest.json").is_file() else {}
    routes=json.loads(ROUTE.read_text())["records"]
    try:reg,register_hash=register();register_error=None
    except Exception as e:reg={};register_hash=None;register_error=str(e)
    recs={int(k):v for k,v in previous.get("records",{}).items() if v.get("status") in ("text_layer_extracted","extracted_with_ocr_review")}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futures={n:pool.submit(individual,n,routes[str(n)],reg.get(n,{}),local,ocr) for n in range(1,107) if n not in recs}
        for n,f in futures.items():
            recs[n]=f.result()
            print("amendment",n,recs[n]["status"],flush=True)
    compilation(recs,local)
    valid=article_map();edges=[];counts=collections.Counter();index=["# Amendment instrument evidence","","Identity-checked PDF extractions, page fingerprints and source-listed chronology. No PDF text is committed. OCR transcriptions require review. The Bombay High Court register is a source report, not a determination of current law.",""]
    for n,rec in sorted(recs.items()):
        counts[rec["status"]]+=1
        rec["register_source"]=REG
        rec["register"]=reg.get(n)
        ar=f"Constitution/Amendments/Amendment {n:03d}";dest=f"Constitution/Instrument Evidence/Amendment {n:03d}"
        lines=[f"# Amendment {n:03d} — source evidence","",f"[[{ar}|Amendment register]]","",
               f"Extraction: {rec['status'].replace('_',' ')}.",""]
        if rec.get("source_pdf"):
            lines.extend([f"[Original source PDF](<{rec['source_pdf']}>)",f"PDF SHA-256: \`{rec['pdf_sha256']}\`",f"Page records: {len(rec['pages'])}; OCR pages: {rec['ocr_pages']}.",""])
            for op in rec.get("operation_heading_candidates",[]):
                target=valid.get(op["article"])
                if target:
                    edges.append({"source":dest,"target":target,"kind":"instrument_operation_heading_candidate","operation":op["operation"],"pdf_page":op["page"],"source_pdf_sha256":rec["pdf_sha256"]})
        rr=reg.get(n)
        if rr:
            lines.extend(["## Court-register chronology","",f"Assent (as listed): {esc(rr['assent_as_listed'])}.",f"Enforcement (as listed): {esc(rr['enforcement_as_listed'])}.",f"Gazette citation (as listed): {esc(rr['gazette_as_listed'])}.","",f"[Court register]({REG})","","## Affected articles as listed",""])
            field=rr["affected_field"]
            matches=list(OP.finditer(field))
            for i,m in enumerate(matches):
                if not m[1].lower().startswith("article"):continue
                op=m[2].lower().replace("ommited","omitted")
                span=field[m.end():matches[i+1].start() if i+1<len(matches) else len(field)]
                ids,unresolved=article_refs(span,valid)
                for a in ids:
                    target=valid[a]
                    edges.append({"source":dest,"target":target,"kind":"court_register_operation_candidate","operation":op,"register_row":rr["serial"]})
                    lines.append(f"- [[{target}]] — {op} (register-listed)")
                for a,b in unresolved:lines.append(f"- Range {esc(a)} to {esc(b)} — review required")
            if rr["challenge_source_links"]:
                lines.extend(["","## Challenges linked by the court register",""])
                for u in rr["challenge_source_links"]:lines.append(f"- [Official judgment source](<{u}>) — challenge link only")
        lines.extend(["","No conclusion about partial commencement, retrospectivity, invalidity or operative wording is inferred."])
        write(ROOT/(dest+".md"),"\n".join(lines)+"\n")
        index.append(f"- [[{dest}|Amendment {n:03d}]] — {rec['status'].replace('_',' ')}")
    ed=previous.get("historical_edition",{})
    if ed.get("status")!="text_layer_extracted":ed=edition(local)
    hist=history(recs)
    unique={json.dumps(e,sort_keys=True):e for e in edges};edges=[unique[k] for k in sorted(unique)]
    for e in edges:
        for key in ("source","target"):
            if not (ROOT/(e[key]+".md")).is_file():raise ValueError("missing endpoint "+e[key])
    manifest={"counts":dict(counts),"register_rows":len(reg),"register_sha256":register_hash,"register_error":register_error,
              "records":recs,"historical_edition":ed,"historical_gap_route_candidates":len(hist),
              "relationship_candidates":len(edges),"verification":"source_evidence_not_legally_verified"}
    dump(DATA/"manifest.json",manifest)
    write(DATA/"relationships.jsonl","".join(json.dumps(e,ensure_ascii=False)+"\n" for e in edges))
    dump(DATA/"historical-gap-routes.json",hist)
    write(OUT/"Index.md","\n".join(index)+"\n")
    ednote="# December 2020 Constitution — source extraction\n\n"+f"Status: {ed['status']}.\n\n"
    if ed.get("source_pdf"):ednote+=f"[Source PDF](<{ed['source_pdf']}>)\n\nPDF SHA-256: \`{ed['pdf_sha256']}\`.\n\n{ed['pages']} source pages; {ed['blank_text_pages']} blank text pages. Text layer extracted in memory; full text remains private.\n"
    write(OUT/"December 2020 Edition.md",ednote)
    print(json.dumps({k:v for k,v in manifest.items() if k not in ("records",)},ensure_ascii=False),flush=True)
def self_test():
    assert article_order("243ZA")>article_order("243Z")
    assert normalize_article("243-O")=="243O"
    a={"243P":1,"243Q":1,"243R":1}
    assert article_refs("243P to 243R",a)[0]==["243P","243Q","243R"]
    assert ART_RE.search("2. Amendment of article 15.")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--ocr",action="store_true");p.add_argument("--local-text",type=Path);p.add_argument("--retry-missing",action="store_true")
    a=p.parse_args();self_test()
    if not a.self_test:
        if a.local_text and not a.local_text.resolve().is_relative_to(Path("local").resolve()):p.error("private text output must stay in ignored local/")
        if a.local_text and a.retry_missing:p.error("retry mode preserves evidence only; use full run for local text export")
        run(a.local_text,a.ocr,a.retry_missing)
