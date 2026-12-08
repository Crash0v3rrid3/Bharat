"""Reconcile legislative source records without asserting legal equivalence.

Public graph: source metadata, locators, hashes, candidate relationships only.
Inputs: existing source/strict provision notes and checksummed structured legislation.
Never merge or rewrite original texts. Never treat a citation as precedent.
"""
import argparse
import collections
import hashlib
import json
import re
import tempfile
import unicodedata
from pathlib import Path
import pyarrow.parquet as pq
from import_structured_law import BASE, VERSION, fetch, aliases, classify_file, source_url

ROOT=Path("vault")
OUT=ROOT/"Legal Graph"
DATA=Path("data/legal-graph")
JUR_ALIAS={
    "india":"central","in":"central","union":"central","central-government":"central","central-india":"central",
    "andaman-and-nicobar-islands":"andaman-nicobar","andaman-nicobar-islands":"andaman-nicobar",
    "orissa":"odisha","jammu-and-kashmir":"jammu-kashmir","uttaranchal":"uttarakhand",
    "dadra-and-nagar-haveli":"dadra-nagar-haveli",
    "pondicherry":"puducherry","nct-of-delhi":"delhi","national-capital-territory-of-delhi":"delhi",
}
# Do not collapse different jurisdictions or generic source categories.
JURS=set("central andaman-nicobar andhra-pradesh arunachal-pradesh assam bihar chandigarh chhattisgarh dadra-nagar-haveli daman-and-diu delhi goa gujarat haryana himachal-pradesh jammu-kashmir jharkhand karnataka kerala ladakh lakshadweep madhya-pradesh maharashtra manipur meghalaya mizoram nagaland odisha puducherry punjab rajasthan sikkim tamil-nadu telangana tripura uttar-pradesh uttarakhand west-bengal".split())
TYPES={"act":"act","bare act":"act","act (bare act)":"act","legislation (act)":"act",
       "legislation (act amendment)":"act","legislation (amendment act)":"act","amending act":"act","repealed":"act",
       "rule":"rules","rules":"rules","regulation":"regulations","regulations":"regulations",
       "ordinance":"ordinance","legislation":"unspecified","statute":"unspecified"}
# Parenthetical repeal data and Act number suffixes in catalogues are NOT part
# of the instrument title. Keep other qualifiers (including amendment names).
TITLE_REPEAL=re.compile(r"\s*\((?:rep\.?|repealed)\s*[,.:]?\s*(?:by\s+)?[^)]*\)\s*$",re.I)
TITLE_ACT_NO=re.compile(r"\s*[,;]?\s*(?:act\s+(?:no\.?\s*)?)?(\d{1,5})\s+of\s+(\d{4})\s*[,;]?\s*$",re.I)
TITLE_YEAR=re.compile(r"\b((?:17|18|19|20)\d{2})\b\s*[,.;]?\s*$")
ACT_NO=re.compile(r"(?im)^[ \t]*(?:act\s+no\.?\s*|act\s+number\s+)(\d{1,5})\s+of\s+(\d{4})\b")
NUM_RE=re.compile(r"(?:section\s+|rule\s+|regulation\s+|article\s+)?(\d{1,4}[A-Z]{0,5})(?:[.)])?",re.I)
HEAD_RE=re.compile(r"(?m)^## Provision ([0-9]{1,4}[A-Z]{0,5})[ \t]*$")
REF_RE=re.compile(r"\b(section|rule|regulation)s?\s+(\d{1,4}[A-Z]{0,5})(?:\s*\([^)\n]{1,15}\))*\s+of\s+(?:the\s+)?([A-Za-z][A-Za-z0-9 &'’(),\-–]{2,120}?\b(?:Act|Code|Sanhita|Rules|Regulations|Ordinance))\s*,?\s+(\d{4})\b",re.I)
CONST_RE=re.compile(r"\barticle\s+(\d{1,3}[A-Z-]{0,5})(?:\s*\([^)\n]{1,12}\))*\s+of\s+(?:the\s+)?constitution(?:\s+of\s+india)?\b",re.I)
EFFECT_NO=re.compile(r"^\s*(amendment|repeal)\s+of\s+(?:(?:section|rule|regulation)\s+(\d{1,4}[A-Z]{0,5})\s+of\s+)?(?:the\s+)?Act\s+(?:No\.?\s*)?(\d{1,5})\s+of\s+(\d{4})\b",re.I)
EFFECT_NAME=re.compile(r"^\s*(amendment|repeal)\s+of\s+(?:(?:section|rule|regulation)\s+(\d{1,4}[A-Z]{0,5})\s+of\s+)?(?:the\s+)?([A-Za-z][A-Za-z0-9 &'’(),\-–]{2,120}?\b(?:Act|Code|Sanhita|Rules|Regulations|Ordinance))\s*,?\s+(\d{4})\b",re.I)
REPEALED_NO=re.compile(r"\((?:rep\.?|repealed)\s*[,.:]?\s*(?:by\s+)?Act\s+(?:No\.?\s*)?(\d{1,5})\s+of\s+(\d{4})\b",re.I)
REPEALED_NAME=re.compile(r"\brepealed\s+by\s+(?:the\s+)?([A-Za-z][A-Za-z0-9 &'’(),\-–]{2,120}?\b(?:Act|Code|Sanhita|Ordinance))\s*,?\s+(\d{4})\b",re.I)

def txt(x):return "" if x is None else str(x).strip()
def digest(s):return hashlib.sha256(s.encode("utf-8")).hexdigest()
def whitespace(s):return " ".join(unicodedata.normalize("NFC",txt(s)).split())
def fingerprint(s):return digest(whitespace(s))
def slug(s):return re.sub(r"[^a-z0-9]+","-",txt(s).casefold()).strip("-")
def jurisdiction(s):
    k=slug(s);k=JUR_ALIAS.get(k,k)
    return k if k in JURS else None
def safe(s):
    return txt(s).replace("\n"," ").replace("\r"," ").replace("|","/").replace("[","(").replace("]",")").replace("<","&lt;").replace(">","&gt;")
def valid_year(v):
    try:
        y=int(v);return y if 1700<=y<=2026 else None
    except (ValueError,TypeError):return None
def number(v):
    m=NUM_RE.fullmatch(txt(v))
    return m[1].upper() if m else None
def title_info(title,year_hint=None,kind_hint=None):
    t=whitespace(title)
    # Remove only explicit trailing repeal metadata. Don't strip arbitrary
    # parentheses; distinct local/adaptation/amendment Acts must remain distinct.
    core=TITLE_REPEAL.sub("",t).strip(" ,;")
    num=None;numyear=None
    a=TITLE_ACT_NO.search(core)
    if a and re.search(r"\b(?:act|code|sanhita|ordinance)\b",core[:a.start()],re.I):
        num=int(a[1]);numyear=valid_year(a[2])
        core=core[:a.start()].strip(" ,;")
    y_match=TITLE_YEAR.search(core)
    titleyear=valid_year(y_match[1]) if y_match else None
    y=titleyear or valid_year(year_hint) or numyear
    conflict=bool((titleyear and valid_year(year_hint) and titleyear!=valid_year(year_hint)) or (numyear and y and numyear!=y))
    name=core[:y_match.start()].strip(" ,;") if y_match else core
    name=re.sub(r"^the\s+","",name,flags=re.I)
    key=" ".join(re.findall(r"[^\W_]+",unicodedata.normalize("NFKC",name).casefold(),re.UNICODE))
    kind=TYPES.get(txt(kind_hint).casefold(),kind_hint if kind_hint in ("act","rules","regulations","ordinance") else None)
    if not kind or kind=="unspecified":
        if re.search(r"\b(?:act|code|sanhita)$",name,re.I):kind="act"
        elif re.search(r"\brules?$",name,re.I):kind="rules"
        elif re.search(r"\bregulations?$",name,re.I):kind="regulations"
        elif re.search(r"\bordinance$",name,re.I):kind="ordinance"
        else:kind=None
    # Bare notification title and an Act number should not be treated as Act.
    if not key or not y or not kind or conflict:return None, num, conflict
    return (kind,y,key),num,conflict
def parse_note(path):
    with path.open(encoding="utf-8") as f:
        if f.readline().strip()!="---":return None
        meta={}
        for line in f:
            if line.strip()=="---":break
            k,sep,v=line.partition(": ")
            if sep:
                try:meta[k]=json.loads(v)
                except ValueError:pass
        else:return None
        return meta,f.read(16384)
def provision_path(path):
    return "Provisions/"+(path.split("/",1)[1] if path.startswith("Statutes/") else "additional/"+path.split("/",1)[1])
def read_parts(path):
    p=ROOT/(path+".md")
    if not p.is_file():return {}
    s=p.read_text(encoding="utf-8")
    ms=list(HEAD_RE.finditer(s));freq=collections.Counter(m[1] for m in ms)
    out={}
    for i,m in enumerate(ms):
        if freq[m[1]]!=1:continue
        chunk=s[m.end():ms[i+1].start() if i+1<len(ms) else len(s)].split("\n**Citation candidates**",1)[0].strip()
        if chunk:out[m[1]]=fingerprint(chunk)
    return out
def keyid(key):
    return "in:candidate:"+digest(json.dumps(key,ensure_ascii=False,separators=(",",":")))[:24]
def locator(file,row):
    return {"release":VERSION,"file":file,"row_1_based":row}
def group_key(j,t):return (j,*t)
def group_path(k):return "Legal Graph/Instruments/"+k[0]+"/"+keyid(k).split(":")[-1]
def write(path,s):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(s,encoding="utf-8")
def dump(path,obj):write(path,json.dumps(obj,ensure_ascii=False,indent=2)+"\n")
def record_group(groups,k):
    return groups.setdefault(k,{"old":[],"structured":{},"numbers":set(),"title_variants":set(),"source_row_count":0})
def lookup_key(groups,j,title,y,kind=None):
    t,_,_=title_info(title,y,kind)
    if not t:return None
    local=group_key(j,t);central=group_key("central",t)
    choices={k for k in (local,central) if k in groups}
    # A local and central title collision is ambiguous, even if one has conflicting metadata.
    if len(choices)!=1:return None
    k=next(iter(choices))
    return k if len(groups[k]["numbers"])<=1 else None
def no_lookup(index,j,n,y):
    choices=set(index.get((j,n,y),set()))|set(index.get(("central",n,y),set()))
    return next(iter(choices)) if len(choices)==1 else None
def self_test():
    assert title_info("The Companies Act, 2013",2013,"act")[0]==title_info("COMPANIES ACT 2013",2013,"Act")[0]
    assert title_info("Companies (Amendment) Act, 2013",2013,"Act")[0]!=title_info("Companies Act, 2013",2013,"Act")[0]
    assert title_info("The Indian Oaths Act, 1873, 10 of 1873 (Rep., Act 44 of 1969)",1873,"act")==(("act",1873,"indian oaths act"),10,False)
    assert title_info("Salt Act 1875, 10 of 1874",1874,"act")[2]
    assert jurisdiction("Orissa")=="odisha" and jurisdiction("Unknown") is None
    assert number("12A")=="12A" and number("12(1)") is None
    assert fingerprint("A \n B")==fingerprint("A B") and fingerprint("A B")!=fingerprint("a B")
    assert EFFECT_NO.match("Amendment of section 2 of Act 10 of 1949")
    assert not EFFECT_NO.match("Reference to repeal of Act 10 of 1949")
    a=("central","act",2013,"companies act");b=("delhi","act",2013,"companies act")
    g={a:{"numbers":set()},b:{"numbers":set()}}
    assert lookup_key(g,"delhi","Companies Act",2013) is None

def run():
    OUT.mkdir(parents=True,exist_ok=True);DATA.mkdir(parents=True,exist_ok=True)
    manifest=json.loads((ROOT/"Structured Law Sources/manifest.json").read_text())
    if manifest["version"]!=VERSION:raise ValueError("unexpected structured source release")
    files={n:m for n,m in manifest["files"].items() if m["kind"]=="legislation"}
    groups={};stats=collections.Counter();skips=collections.Counter();hashes=collections.defaultdict(list)
    # Stage 1: old notes. Additional corpus has document_jurisdiction and
    # document_title, not primary-corpus jurisdiction/year metadata.
    for folder in ("Statutes","Additional Documents"):
        for p in sorted((ROOT/folder).rglob("*.md")):
            item=parse_note(p)
            if item is None:continue
            m,head=item;stats["existing_source_notes_seen"]+=1
            path=p.relative_to(ROOT).with_suffix("").as_posix()
            title=txt(m.get("title") or m.get("document_title"))
            kind=TYPES.get(txt(m.get("kind") or m.get("document_type")).casefold())
            if kind is None:skips["non_target_existing_type"]+=1;continue
            j=jurisdiction(m.get("jurisdiction") or m.get("document_jurisdiction") or m.get("state"))
            if not j:
                j=jurisdiction(path.split("/")[1 if folder=="Statutes" else 2])
            t,n,conflict=title_info(title,m.get("year"),kind)
            if not j or not t:
                skips["existing_title_year_jurisdiction_conflict" if conflict else "existing_missing_identity"]+=1;continue
            if t[0]=="act":
                ns={int(a[1]) for a in ACT_NO.finditer(head[:5000]) if valid_year(a[2])==t[1]}
                if n:ns.add(n)
            else:ns=set()
            k=group_key(j,t);g=record_group(groups,k);g["numbers"].update(ns);g["title_variants"].add(title)
            rec={"note":path,"source_id":m.get("id") or m.get("doc_id"),"source_text_sha256":m.get("text_sha256"),"title":title,"act_numbers":sorted(ns)}
            g["old"].append(rec);stats["existing_eligible_records"]+=1
            if rec["source_text_sha256"]:hashes[rec["source_text_sha256"]].append(path)
    # Stage 2: download exact per-file fingerprints from already checked
    # manifest. Keep parquet files in a temporary directory for second pass.
    with tempfile.TemporaryDirectory() as td:
        paths={};structured_file_maps={};id_to_keys={}
        for name,meta in sorted(files.items()):
            path=Path(td)/name;fetch(name,meta,path);paths[name]=path
            pf=pq.ParquetFile(path);mapping=aliases(pf);scope=jurisdiction(meta["scope"])
            if not scope:raise ValueError("unknown structured scope "+meta["scope"])
            c=set(pf.schema_arrow.names)
            an=next((x for x in ("act_number","act_no","enactment_number","law_number") if x in c),None)
            cols=list(dict.fromkeys([v for k,v in mapping.items() if v and k in ("id","title","year","source","status")]+([an] if an else [])))
            by_id={}
            for batch in pf.iter_batches(batch_size=8192,columns=cols):
                for row in batch.to_pylist():
                    ident=txt(row.get(mapping["id"]));stats["structured_legislation_rows_seen"]+=1
                    if not ident:skips["structured_missing_id"]+=1;continue
                    info=by_id.setdefault(ident,{"keys":set(),"numbers":set(),"title_variants":set(),"urls":set(),"status":set(),"rows":0,"invalid":0})
                    info["rows"]+=1
                    title=txt(row.get(mapping["title"]));y=row.get(mapping["year"])
                    t,n,conflict=title_info(title,y)
                    if not t:
                        info["invalid"]+=1;continue
                    k=group_key(scope,t)
                    info["keys"].add(k);info["title_variants"].add(title)
                    if n and t[0]=="act":info["numbers"].add(n)
                    if an and t[0]=="act" and re.fullmatch(r"\d{1,5}",txt(row.get(an))):info["numbers"].add(int(row[an]))
                    u=source_url(row.get(mapping["source"]));status=txt(row.get(mapping["status"]))
                    if u:info["urls"].add(u)
                    if status:info["status"].add(status)
            if sum(x["rows"] for x in by_id.values())!=meta["rows"]:raise ValueError("row count mismatch "+name)
            for ident,x in sorted(by_id.items()):
                stats["structured_instrument_ids_seen"]+=1
                if len(x["keys"])!=1 or x["invalid"] or len(x["numbers"])>1:
                    skips["structured_instrument_identity_ambiguous"]+=1;continue
                k=next(iter(x["keys"]));g=record_group(groups,k)
                g["title_variants"].update(x["title_variants"]);g["numbers"].update(x["numbers"])
                g["structured"][(name,ident)]={"file":name,"id":ident,"rows":x["rows"],"urls":sorted(x["urls"]),"reported_status":sorted(x["status"]),"act_numbers":sorted(x["numbers"])}
                g["source_row_count"]+=x["rows"];id_to_keys[(name,ident)]=k
                stats["structured_eligible_instrument_ids"]+=1
            structured_file_maps[name]=mapping
        # Stage 3: group identities and number lookup. Conflicts are visible,
        # never used to resolve any legal references automatically.
        number_index=collections.defaultdict(set)
        for k,g in groups.items():
            if len(g["numbers"])==1 and k[1]=="act":number_index[(k[0],next(iter(g["numbers"])),k[2])].add(k)
        # Exact duplicate source text, separately from candidate identity.
        duplicate_groups=[{"source_text_sha256":h,"source_notes":sorted(paths)} for h,paths in sorted(hashes.items()) if len(paths)>1]
        write(DATA/"exact-source-fingerprints.jsonl","".join(json.dumps(x,ensure_ascii=False)+"\n" for x in duplicate_groups))
        stats["identical_source_hash_groups"]=len(duplicate_groups)
        stats["source_records_in_identical_hash_groups"]=sum(len(x["source_notes"]) for x in duplicate_groups)
        # Only groups with structured records or >=2 source notes are emitted
        # as candidate-group notes. Single-source groups resolve to existing note.
        def endpoint(k):
            g=groups[k]
            return group_path(k) if g["structured"] or len(g["old"])>1 else g["old"][0]["note"]
        by_jur=collections.defaultdict(list)
        group_rows=[]
        for k,g in sorted(groups.items()):
            conflict=len(g["numbers"])>1
            stats["identity_candidate_groups"]+=1
            stats["conflicting_act_number_groups"]+=int(conflict)
            stats["cross_corpus_candidate_groups"]+=int(bool(g["old"] and g["structured"]))
            stats["existing_multi_record_candidate_groups"]+=int(len(g["old"])>1)
            stats["structured_only_candidate_groups"]+=int(bool(g["structured"]) and not g["old"])
            path=endpoint(k)
            if path.startswith("Legal Graph/"):
                label=sorted(g["title_variants"],key=lambda s:(len(s),s))[0]
                lines=["---","candidate_id: "+json.dumps(keyid(k)),"verification: \"identity_candidate_not_canonical\"","---","", "# "+safe(label),"",
                       f"Jurisdiction: {k[0]}; instrument class: {k[1]}; title year: {k[2]}.",
                       "Identity is a candidate grouping, not a declaration that these are identical instruments, versions or laws in force.",
                       "Act-number metadata: "+(", ".join(str(n) for n in sorted(g["numbers"])) or "unavailable")+".",
                       ("**Conflicting Act numbers: automatic reference resolution disabled.**" if conflict else ""), "", "## Existing source notes",""]
                for x in sorted(g["old"],key=lambda a:a["note"]):lines.append("- [["+x["note"]+"]]")
                if not g["old"]:lines.append("_No matching existing source note._")
                lines.extend(["","## Structured source records",""])
                for x in sorted(g["structured"].values(),key=lambda a:(a["file"],a["id"])):
                    lines.append(f"- [Source file]({BASE+x['file']}) · instrument ID \`{safe(x['id'])}\` · {x['rows']:,} source rows")
                if not g["structured"]:lines.append("_No structured source candidate._")
                lines.extend(["","See the machine-readable relationship and provision-match records under data/legal-graph/."])
                write(ROOT/(path+".md"),"\n".join(lines)+"\n")
                by_jur[k[0]].append((path,label))
                stats["candidate_group_notes"]+=1
            group_rows.append({"id":keyid(k),"jurisdiction":k[0],"kind":k[1],"year":k[2],"title_key":k[3],"act_numbers":sorted(g["numbers"]),
                               "status":"conflicting_number_metadata" if conflict else "identity_candidate",
                               "note":path,"existing_sources":g["old"],"structured_sources":list(g["structured"].values())})
        write(DATA/"instrument-candidates.jsonl","".join(json.dumps(x,ensure_ascii=False)+"\n" for x in group_rows))
        valid_articles={p.stem.removeprefix("Article ").upper().replace("-",""):p.relative_to(ROOT).with_suffix("").as_posix() for p in (ROOT/"Constitution/Articles").glob("Article *.md")}
        edge_seen=set();edge_by_scope=collections.defaultdict(list);provision_by_scope=collections.defaultdict(list)
        # A link stores a source row locator and a hash of the matched text,
        # not a legal conclusion or reproduced statute text.
        def add_edge(scope,k,target,kind,evidence,extra=None):
            edge={"source":endpoint(k) if isinstance(k,tuple) else k,"target":endpoint(target) if isinstance(target,tuple) else target,
                  "kind":kind,"verification":"explicit_source_mention_candidate","evidence":evidence}
            if extra:edge.update(extra)
            serial=json.dumps(edge,ensure_ascii=False,sort_keys=True)
            if serial not in edge_seen:
                edge_seen.add(serial);edge_by_scope[scope].append(edge);stats["edge_"+kind]+=1
        # Catalogued repeal annotations. Invert edge from repealing Act to
        # earlier Act; record conditional wording, not legal effectiveness.
        for k,g in groups.items():
            if len(g["numbers"])>1:continue
            for title in g["title_variants"]:
                n=REPEALED_NO.search(title);m=REPEALED_NAME.search(title)
                target=no_lookup(number_index,k[0],int(n[1]),int(n[2])) if n else lookup_key(groups,k[0],m[1],int(m[2])) if m else None
                if target and target!=k:
                    add_edge(k[0],target,k,"repeal_annotation",{"source_title_sha256":digest(title),"annotation_on_candidate":keyid(k)},{"conditional_wording":bool(re.search(r"\b(?:once|when|if)\s+in\s+force\b",title,re.I)),"effective_date":None})
                elif n or m:skips["unresolved_repeal_annotation"]+=1
        # Stage 4: compare source-number anchors, explicit textual citations
        # and operation headings. Never assume that same provision number
        # means same legal text; exact NFC+whitespace fingerprint is separate.
        parts_cache={}
        for name,path in sorted(paths.items()):
            m=structured_file_maps[name];scope=files[name]["scope"];pf=pq.ParquetFile(path)
            cols=list(dict.fromkeys(v for k,v in m.items() if v and k in ("id","number","heading","body")))
            freq=collections.Counter();offset=0
            # Duplicate labels within same source instrument cannot be matched
            # automatically to a unique old anchor.
            for batch in pf.iter_batches(batch_size=8192,columns=[m["id"],m["number"]] if m["number"] else [m["id"]]):
                for row in batch.to_pylist():
                    ident=txt(row.get(m["id"]));num=number(row.get(m["number"]))
                    if num:freq[(ident,num)]+=1
            for batch in pf.iter_batches(batch_size=2048,columns=cols):
                for row in batch.to_pylist():
                    offset+=1
                    ident=txt(row.get(m["id"]));k=id_to_keys.get((name,ident))
                    if not k:continue
                    g=groups[k]
                    if len(g["numbers"])>1:continue
                    n=number(row.get(m["number"]));heading=txt(row.get(m["heading"]));body=txt(row.get(m["body"]))
                    if not n:stats["structured_rows_without_simple_provision_label"]+=1
                    elif freq[(ident,n)]>1:stats["structured_rows_with_duplicate_label"]+=1
                    else:
                        stats["structured_rows_with_unique_simple_label"]+=1
                        if g["old"]:
                            matches=[]
                            for old in g["old"]:
                                pp=provision_path(old["note"])
                                if pp not in parts_cache:parts_cache[pp]=read_parts(pp)
                                h=parts_cache[pp].get(n)
                                if not h:continue
                                matches.append({"target":pp+"#Provision "+n,"existing_chunk_sha256_nfc_whitespace":h,
                                                "text_fingerprint_equal":bool(body and fingerprint(body)==h)})
                            if matches:
                                stats["structured_rows_with_existing_number_candidate"]+=1
                                stats["number_anchor_matches"]+=len(matches)
                                stats["equal_normalized_text_fingerprints"]+=sum(x["text_fingerprint_equal"] for x in matches)
                                provision_by_scope[scope].append({"source":endpoint(k),"source_locator":locator(name,offset),
                                    "source_instrument_id":ident,"number":n,"structured_text_sha256_nfc_whitespace":fingerprint(body) if body else None,
                                    "matches":matches,"verification":"number_match_candidate_not_version_equivalence"})
                    ev=locator(name,offset)
                    a=EFFECT_NO.match(heading);b=EFFECT_NAME.match(heading)
                    if a:
                        target=no_lookup(number_index,k[0],int(a[3]),int(a[4]));operation=a[1].lower();target_num=a[2]
                    elif b:
                        target=lookup_key(groups,k[0],b[3],int(b[4]));operation=b[1].lower();target_num=b[2]
                    else:target=None
                    if target and target!=k:
                        add_edge(scope,k,target,operation+"_heading",{**ev,"heading_sha256":digest(heading)},{"source_provision":n,"target_provision":target_num,"effective_date":None})
                    elif a or b:skips["unresolved_operation_heading"]+=1
                    if not body:continue
                    for match in REF_RE.finditer(body):
                        target=lookup_key(groups,k[0],match[3],int(match[4]))
                        if target and target!=k:
                            add_edge(scope,k,target,"statutory_reference",{**ev,"matched_span_sha256":digest(match.group())},{"source_provision":n,"target_provision":match[2].upper()})
                        elif not target:skips["unresolved_statutory_reference"]+=1
                    for match in CONST_RE.finditer(body):
                        target=valid_articles.get(match[1].upper().replace("-",""))
                        if target:add_edge(scope,k,target,"constitutional_reference",{**ev,"matched_span_sha256":digest(match.group())},{"source_provision":n})
            if offset!=files[name]["rows"]:raise ValueError("second scan row mismatch "+name)
            print(name,offset,flush=True)
        # Structured graph JSONL shards and existing note anchors.
        for scope,rows in sorted(provision_by_scope.items()):
            write(DATA/"provision-matches"/(scope+".jsonl"),"".join(json.dumps(x,ensure_ascii=False)+"\n" for x in rows))
        for scope,rows in sorted(edge_by_scope.items()):
            write(DATA/"relationships"/(scope+".jsonl"),"".join(json.dumps(x,ensure_ascii=False)+"\n" for x in rows))
        # Validate every emitted relationship target and source, and every
        # match target. Do not claim legally correct relations.
        verified_endpoints=set()
        for rows in edge_by_scope.values():
            for edge in rows:
                for key in ("source","target"):
                    v=edge[key]
                    if v not in verified_endpoints:
                        if not (ROOT/(v+".md")).is_file():raise ValueError("missing relationship target "+v)
                        verified_endpoints.add(v)
        for rows in provision_by_scope.values():
            for row in rows:
                for m in row["matches"]:
                    p,_,h=m["target"].partition("#Provision ")
                    if h not in parts_cache.get(p,{}):raise ValueError("missing anchor "+m["target"])
        stats["relationship_endpoints_verified"]=len(verified_endpoints)
        stats["relationship_edges"]=sum(len(v) for v in edge_by_scope.values())
        relationship_index=[]
        for scope,edges in sorted(edge_by_scope.items()):
            pairs=collections.Counter((e["source"],e["target"],e["kind"]) for e in edges)
            rows=["# "+scope+" — relationship candidates","","Counts describe source evidence occurrences, not legal holdings or effective legal changes.",""]
            for (s,t,kind),n in sorted(pairs.items()):
                rows.append(f"- [[{s}]] → [[{t}]] — {kind.replace('_',' ')} ({n:,} evidence records)")
            rel="Legal Graph/Relationships/"+scope
            write(ROOT/(rel+".md"),"\n".join(rows)+"\n")
            relationship_index.append(f"- [[{rel}|{scope}]] — {len(pairs):,} distinct source/target/type combinations")
            stats["relationship_combinations"]+=len(pairs)
        write(OUT/"Relationships/Index.md","# Statutory relationship candidates\n\nEvidence locators and hashes are in data/legal-graph/relationships/.\n\n"+"\n".join(relationship_index)+"\n")
    # Add navigable per-jurisdiction groups.
    index=["# Legal graph — instrument reconciliation","","Identity candidates preserve every original source and conflicting metadata. All links are review candidates; no legal equivalence, effective date, repeal or binding precedent is asserted.",""]
    index.extend(f"- {name.replace('_',' ').title()}: {v:,}" for name,v in sorted(stats.items()))
    index.extend(["","- [[Legal Graph/Relationships/Index|Statutory relationship candidate index]]","","## Instrument candidate groups",""])
    for j,rows in sorted(by_jur.items()):
        rel="Legal Graph/Jurisdictions/"+j
        write(ROOT/(rel+".md"),"# "+j+"\n\n"+"\n".join(f"- [[{p}|{safe(label)}]]" for p,label in rows)+"\n")
        index.append(f"- [[{rel}|{j}]] — {len(rows):,} notes")
    index.extend(["","Machine-readable source identities, duplicate fingerprint groups, provision matches and evidence-typed relationships are in data/legal-graph/.",""])
    write(OUT/"Index.md","\n".join(index))
    result={"release":VERSION,"scope":"existing legal notes and structured legislation (regulatory and case files excluded)",
            "counts":dict(stats),"excluded_or_unresolved":dict(skips),
            "verification":"mechanical_candidate_graph_not_legal_validation"}
    dump(DATA/"manifest.json",result)
    print(json.dumps(result,ensure_ascii=False),flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--self-test",action="store_true")
    a=p.parse_args();self_test()
    if not a.self_test:run()
