"""Join exact Gazette IDs, delegated-legislation citations and commencement evidence.

Public output contains metadata and locators only. Generated eGazette URLs
are candidates until the PDF itself matches the ID. Downloaded text stays
in an ignored local directory, with a bounded resumable downloader.
"""
import argparse
import collections
import hashlib
import json
import re
import time
from pathlib import Path
import requests
import pymupdf
from reconcile_instruments import jurisdiction,title_info,group_key

ROOT=Path("vault")
OUT=ROOT/"Gazette/Source Evidence"
DATA=Path("data/gazette-evidence")
CAT=ROOT/"Gazette/Central Catalogue/manifest.json"
ID=re.compile(r"\bCG-[A-Z]{2}-[EW]-(\d{2})(\d{2})(\d{4})-(\d{4,10})\b",re.I)
AUTH=re.compile(r"\bin\s+exercise\s+of\s+(?:the\s+)?powers?\s+conferred\s+by\s+(?:sub-section\s*\([^)\n]{1,10}\)\s+of\s+)?section\s+(\d{1,4}[A-Z]{0,5})(?:\s*\([^)\n]{1,10}\))*\s+of\s+(?:the\s+)?([A-Za-z][A-Za-z0-9 &'’(),\-–]{2,120}?\b(?:Act|Code|Sanhita|Ordinance))\s*,?\s+(\d{4})\b",re.I)
DATE=r"\d{1,2}(?:st|nd|rd|th)?\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s*,?\s+\d{4}"
COMM=re.compile(r"\b(?:shall\s+come\s+into\s+force|shall\s+be\s+deemed\s+to\s+have\s+come\s+into\s+force)\s+(?:on|with\s+effect\s+from)\s+(?:the\s+)?("+DATE+r")\b",re.I)
PUB=re.compile(r"\bshall\s+come\s+into\s+force\s+on\s+the\s+date\s+of\s+(?:their\s+|its\s+)?publication\s+in\s+the\s+Official\s+Gazette\b",re.I)
DEFER=re.compile(r"\bshall\s+come\s+into\s+force\s+on\s+such\s+date\b",re.I)
APPOINT=re.compile(r"\b(?:hereby\s+)?appoints?\s+(?:the\s+)?("+DATE+r")\s+as\s+the\s+date\s+on\s+which\b",re.I)
KINDS={"rules","rule","regulations","regulation","notification","circular","order","ordinance","act","bare act","legislation","legislation (act)","legislation (amendment act)","legislation (act amendment)","repealed","direction","directions","guidelines","master direction"}
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(s):return sha(s.encode())
def write(p,s):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding="utf-8")
def dump(p,obj):write(p,json.dumps(obj,ensure_ascii=False,indent=2)+"\n")
def jsonl(p):return (json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip())
def safe(s):return str(s or "").replace("|","/").replace("\n"," ").replace("<","&lt;").replace(">","&gt;")
def info(gid):
    m=ID.fullmatch(gid)
    if not m:raise ValueError(gid)
    return m[3]+"-"+m[2]+"-"+m[1],f"https://egazette.gov.in/WriteReadData/{m[3]}/{m[4]}.pdf"
def read_catalogue():
    source=json.loads(CAT.read_text())
    pin=re.fullmatch(r"https://github.com/([^/]+)/([^/]+)/blob/([0-9a-f]{40})/catalogue.jsonl",source["source"])
    if not pin:raise ValueError("unexpected catalogue source")
    url=f"https://raw.githubusercontent.com/{pin[1]}/{pin[2]}/{pin[3]}/catalogue.jsonl"
    with requests.get(url,timeout=(15,60),stream=True) as r:
        r.raise_for_status();buf=bytearray()
        for chunk in r.iter_content(1024*1024):
            buf.extend(chunk)
            if len(buf)>80*1024*1024:raise ValueError("catalogue limit")
    raw=bytes(buf)
    if sha(raw)!=source["sha256"]:raise ValueError("catalogue checksum mismatch")
    recs={}
    for line in raw.decode("utf-8").splitlines():
        row=json.loads(line);gid=str(row.get("id","")).upper()
        if not ID.fullmatch(gid):continue
        encoded,url=info(gid)
        if gid in recs:raise ValueError("unexpected duplicate valid Gazette ID")
        recs[gid]={"id":gid,"encoded_date":encoded,"part":row.get("part"),"published_as_listed":row.get("published"),
                   "issued_as_listed":row.get("issued"),"pdf_route_candidate":url}
    if len(recs)!=source["distinct_valid_ids"]:raise ValueError("Gazette ID baseline mismatch")
    return recs,source
def source_notes():
    for folder in ("Statutes","Additional Documents"):
        for p in sorted((ROOT/folder).rglob("*.md")):
            s=p.read_text(encoding="utf-8")
            if not s.startswith("---\n"):continue
            try:_,front,body=s.split("---\n",2)
            except ValueError:continue
            m={}
            for l in front.splitlines():
                k,sep,v=l.partition(": ")
                if sep:
                    try:m[k]=json.loads(v)
                    except ValueError:pass
            body=re.split(r"\n## (?:Research notes|Constitutional reference candidates)\n",body,1)[0]
            yield p.relative_to(ROOT).with_suffix("").as_posix(),m,body
def lookup(idx,j,title,y):
    t,_,conf=title_info(title,y)
    if not t or conf:return None
    keys={k for k in (group_key(j,t),group_key("central",t)) if k in idx}
    if len(keys)!=1:return None
    row=idx[next(iter(keys))]
    return row["note"] if row["status"]=="identity_candidate" else None
def pdf_fetch(gid,url,local=None):
    # Do not follow arbitrary paths or download more than the selected IDs.
    try:
        with requests.get(url,timeout=(10,35),stream=True,allow_redirects=False) as r:
            r.raise_for_status()
            raw=bytearray()
            for b in r.iter_content(256*1024):
                raw.extend(b)
                if len(raw)>80*1024*1024:raise ValueError("PDF size limit")
        if not raw.startswith(b"%PDF"):raise ValueError("not PDF")
        with pymupdf.open(stream=bytes(raw),filetype="pdf") as doc:
            head="\n".join(doc[i].get_text() for i in range(min(3,len(doc))))
            if gid not in {m.group().upper() for m in ID.finditer(head)}:raise ValueError("exact ID not established from PDF text layer")
            pages=len(doc)
            rec={"status":"exact_id_in_pdf_text_layer","pdf_sha256":sha(raw),"pages":pages,"source_pdf":url}
            if local:
                texts=[p.get_text(sort=True) for p in doc]
                rec["text_sha256"]=digest("\n".join(texts));rec["blank_text_pages"]=sum(not t.strip() for t in texts)
                write(local/(gid+".md"),"# "+gid+"\n\nSource: "+url+"\n\nPDF SHA-256: "+rec["pdf_sha256"]+"\n\nUnreviewed private source text; not a legal-effect determination.\n\n"+"\n\n".join(f"## Source page {i+1}\n\n{t}" for i,t in enumerate(texts))+"\n")
            return rec
    except Exception as e:return {"status":"source_review_required","error":str(e)[:400],"source_pdf":url}
def run(local,ids,max_pdfs):
    recs,source=read_catalogue()
    idx={}
    for g in jsonl(Path("data/legal-graph/instrument-candidates.jsonl")):
        idx[(g["jurisdiction"],g["kind"],g["year"],g["title_key"])]=g
    counts=collections.Counter();edges=[];temporal=[];by_id=collections.defaultdict(set);unknown=collections.defaultdict(set);authority=collections.defaultdict(list)
    for note,m,body in source_notes():
        counts["source_notes_scanned"]+=1
        hits={x.group().upper() for x in ID.finditer(body)}
        for gid in hits:
            if gid in recs:by_id[gid].add(note)
            else:unknown[gid].add(note)
        kind=str(m.get("kind") or m.get("document_type") or "").casefold()
        if kind not in KINDS:continue
        j=jurisdiction(m.get("jurisdiction") or m.get("document_jurisdiction")) or jurisdiction(note.split("/")[1 if note.startswith("Statutes/") else 2])
        # Explicit grant language is a candidate only; no inference from title.
        for a in AUTH.finditer(body):
            t=lookup(idx,j,a[2],int(a[3])) if j else None
            if not t:counts["unresolved_authority_citations"]+=1;continue
            if t==note:continue
            item={"source":note,"target":t,"kind":"explicit_delegated_authority_citation_candidate","section":a[1].upper(),"source_span_sha256":digest(a.group()),
                  "verification":"textual_authority_reference_not_legal_validity"}
            authority[j].append(item);edges.append(item)
        for pattern,label in ((COMM,"explicit_commencement_date"),(PUB,"publication_trigger"),(DEFER,"date_to_be_appointed"),(APPOINT,"appointed_date_notice_candidate")):
            for a in pattern.finditer(body):
                temporal.append({"source":note,"kind":label,"date_as_stated":a[1] if a.lastindex else None,"span_sha256":digest(a.group()),"gazette_ids_mentioned":sorted(hits),
                                 "verification":"source_clause_candidate_not_effective_date_determination"})
    # PDF route notes for every valid catalogue ID; no bulk download or
    # identifying Gazette subjects are published.
    months=collections.defaultdict(list)
    for gid,r in sorted(recs.items()):months[r["encoded_date"][:7]].append(r)
    index=["# Gazette source evidence","","Every valid ID has a deterministic official PDF-route candidate. A URL is not proof that the PDF exists or matches; only the separate pilot validates downloaded PDF identities. Encoded, issue and publication dates are not operative dates.",""]
    for month,rows in sorted(months.items()):
        rel="Gazette/Source Evidence/Months/"+month
        lines=["# "+month+" — Gazette PDF route candidates","","| Gazette ID | Published (catalogue) | Issued (catalogue) | Original PDF candidate | Existing source-note mentions |","|---|---|---|---|---|"]
        for r in sorted(rows,key=lambda x:(x["encoded_date"],x["id"])):
            gid=r["id"];links=", ".join("[["+n+"|source note]]" for n in sorted(by_id[gid])) or "—"
            lines.append(f"| {gid} | {safe(r['published_as_listed'])} | {safe(r['issued_as_listed'])} | [PDF candidate](<{r['pdf_route_candidate']}>) | {links} |")
        write(ROOT/(rel+".md"),"\n".join(lines)+"\n");index.append(f"- [[{rel}|{month}]] — {len(rows):,} routes")
    counts["catalogue_pdf_route_candidates"]=len(recs)
    counts["gazette_ids_linked_to_existing_notes"]=sum(bool(v) for v in by_id.values())
    counts["existing_notes_with_catalogued_gazette_id_mentions"]=len(set().union(*by_id.values())) if by_id else 0
    counts["exact_id_mention_edges"]=sum(len(v) for v in by_id.values())
    counts["gazette_ids_not_in_pinned_catalogue"]=len(unknown)
    write(DATA/"catalogue-routes.jsonl","".join(json.dumps(r,ensure_ascii=False)+"\n" for r in recs.values()))
    write(DATA/"id-note-links.jsonl","".join(json.dumps({"id":gid,"source_note":n,"kind":"exact_identifier_mention_candidate"},ensure_ascii=False)+"\n" for gid,v in sorted(by_id.items()) for n in sorted(v)))
    dump(DATA/"unmatched-id-mentions.json",{k:sorted(v) for k,v in unknown.items()})
    unique={json.dumps(e,sort_keys=True):e for e in edges};edges=list(unique.values())
    for e in edges:
        for k in ("source","target"):
            if not (ROOT/(e[k]+".md")).is_file():raise ValueError("invalid edge "+e[k])
    counts["delegated_authority_candidates"]=len(edges)
    temporal=list({json.dumps(t,sort_keys=True):t for t in temporal}.values())
    counts["commencement_clause_candidates"]=len(temporal)
    write(DATA/"authority-relationships.jsonl","".join(json.dumps(e,ensure_ascii=False)+"\n" for e in edges))
    write(DATA/"commencement-evidence.jsonl","".join(json.dumps(e,ensure_ascii=False)+"\n" for e in temporal))
    summary=collections.Counter(t["kind"] for t in temporal)
    timeline=["# Commencement source evidence","","Dates and trigger phrases are extracted from source notes. No operative date is asserted. Gazette publication, assent and commencement are distinct.",""]
    for k,n in sorted(summary.items()):timeline.append(f"- {k.replace('_',' ')}: {n:,}")
    timeline.extend(["","Machine-readable source-note pointers and span hashes: data/gazette-evidence/commencement-evidence.jsonl."])
    write(OUT/"Commencement.md","\n".join(timeline)+"\n")
    authindex=["# Delegated authority evidence","","Explicit power-grant clauses with unique instrument candidate matches, not verified legal powers.",""]
    for j,items in sorted(authority.items()):
        rel="Gazette/Source Evidence/Authority/"+str(j)
        pairs=collections.Counter((e["source"],e["target"],e["section"]) for e in items)
        write(ROOT/(rel+".md"),"# "+str(j)+"\n\n"+"\n".join(f"- [[{s}]] → [[{t}]] (section {n}; {v} source mentions)" for (s,t,n),v in sorted(pairs.items()))+"\n")
        authindex.append(f"- [[{rel}|{j}]] — {len(pairs):,} source/target/section combinations")
    write(OUT/"Delegated Authority.md","\n".join(authindex)+"\n")
    # A small bounded identity-check pilot or user-directed private export.
    if ids:
        selection=list(dict.fromkeys(ids))
        if any(i not in recs for i in selection):raise ValueError("requested ID not in pinned catalogue")
    else:selection=[x for x in ("CG-DL-E-18082023-248184","CG-DL-E-12122025-268455","CG-DL-E-09082025-265333","CG-DL-E-07012025-260002") if x in recs]
    selection=selection[:max_pdfs]
    pilot={}
    old=local/"download-manifest.json" if local else None
    if old and old.exists():pilot=json.loads(old.read_text())
    for gid in selection:
        if local and pilot.get(gid,{}).get("status")=="exact_id_in_pdf_text_layer" and (local/(gid+".md")).exists():continue
        pilot[gid]=pdf_fetch(gid,recs[gid]["pdf_route_candidate"],local);time.sleep(2)
        if local:dump(old,pilot)
    counts["pdf_identity_pilot_attempted"]=len(selection)
    counts["pdf_identity_pilot_confirmed"]=sum(pilot.get(i,{}).get("status")=="exact_id_in_pdf_text_layer" for i in selection)
    if not local:dump(DATA/"pdf-identity-pilot.json",pilot)
    index.extend(["","## Related evidence","- [[Gazette/Source Evidence/Delegated Authority|Delegated authority citations]]","- [[Gazette/Source Evidence/Commencement|Commencement evidence]]",
                  "",f"Catalogue-linked source-note mentions: {counts['exact_id_mention_edges']:,}. See the manifest for the bounded PDF pilot results."])
    write(OUT/"Index.md","\n".join(index)+"\n")
    result={"counts":dict(counts),"commencement_by_kind":dict(summary),"catalogue_sha256":source["sha256"],
            "verification":"source_identifier_and_clause_candidates_not_legal_effect"}
    dump(DATA/"manifest.json",result);print(json.dumps(result),flush=True)
def self_test():
    assert info("CG-DL-E-18082023-248184")==("2023-08-18","https://egazette.gov.in/WriteReadData/2023/248184.pdf")
    assert AUTH.search("In exercise of the powers conferred by section 9 of the Example Act, 2020.")
    assert COMM.search("shall come into force on 15th August, 2022")
    assert not COMM.search("shall come into force on such date")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--local-text",type=Path);p.add_argument("--id",action="append");p.add_argument("--max-pdfs",type=int,default=4)
    a=p.parse_args();self_test()
    if not a.self_test:
        if a.local_text and not a.local_text.resolve().is_relative_to(Path("local").resolve()):p.error("private output must be under local/")
        if not 0<=a.max_pdfs<=100:p.error("bound download count to at most 100 per run")
        run(a.local_text,a.id,a.max_pdfs)
