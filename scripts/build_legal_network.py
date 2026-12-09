"""Project typed legal evidence into a navigation-free semantic graph.

The graph contains real legal entities, not catalogue/index pages.
Existing instrument candidate groups are reused only as candidate identities.
Every aggregate edge carries its evidence source and status. Original notes
are never modified. No court-party names, case text or new identifiers enter
the public graph.
"""
import argparse
import collections
import hashlib
import json
import os
import re
import shutil
import tempfile
from pathlib import Path
from urllib.parse import quote

ROOT=Path("vault"); DATA=Path("data")
OUT=DATA/"legal-network"
NATIVE=ROOT/"Legal Network"/"Nodes"
BASE="https://github.com/Crash0v3rrid3/Bharat/blob/main/vault/"
CATALOG="https://github.com/Crash0v3rrid3/Bharat/blob/main/"
EDGE_TYPES={
    "contains":("Contains / part of","structural"),
    "constitutional_reference":("Constitutional reference","candidate"),
    "statutory_reference":("Statutory reference","candidate"),
    "provision_reference":("Provision reference","candidate"),
    "delegated_authority":("Delegated authority cited","candidate"),
    "amendment_reference":("Amendment reference","candidate"),
    "amendment_operation":("Amendment operation heading","candidate"),
    "repeal_reference":("Repeal annotation","candidate"),
    "court_mentions":("Court citation mentions (aggregate)","candidate"),
    "regulatory_mentions":("Regulatory collection references (aggregate)","candidate"),
    "judgment_citation":("Judgment-to-judgment reporter match","candidate"),
    "reporter_mentions":("Court reporter mentions (aggregate)","candidate"),
}
AGENCIES={"cbic":"CBIC","cpcb":"CPCB","dfs":"Department of Financial Services","dgft":"DGFT","irdai":"IRDAI","law-commission":"Law Commission","mca":"MCA","moefcc":"MoEFCC","rbi":"RBI","sebi":"SEBI","state-gst":"State GST","trai":"TRAI"}
def jsonl(path):
    with path.open(encoding="utf-8") as f:
        for l in f:
            if l.strip():yield json.loads(l)
def dump(path,x):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(x,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def read_head(rel):
    p=ROOT/(rel+".md")
    if not p.is_file():return None
    with p.open(encoding="utf-8") as f:
        for i,l in enumerate(f):
            if i>=100:break
            if l.startswith("# "):return l[2:].strip()
    return None
def safe_title(t):
    # Headings are existing public legal-note titles, never new case metadata.
    return " ".join(str(t or "").split())[:280]
def path_url(path,anchor=None):
    p=BASE+quote(path+".md",safe="/")
    if anchor:p+="#"+quote(re.sub(r"[^\w -]","",anchor.lower()).replace(" ","-"))
    return p
def note_kind(p):
    if p.startswith("Constitution/Articles/Article "):return "article"
    if p.startswith("Constitution/Parts/Part "):return "part"
    if p.startswith("Constitution/Schedules/Schedule "):return "schedule"
    if p=="Constitution/Preamble":return "preamble"
    if p.startswith("Constitution/Amendments/Amendment "):return "amendment"
    if p.startswith("Legal Graph/Instruments/") or p.startswith(("Statutes/","Additional Documents/")):return "instrument"
    return None
class Graph:
    def __init__(self):
        self.nodes={};self.edges={};self.aliases={};self.groups={};self.skipped=collections.Counter()
        for g in jsonl(DATA/"legal-graph/instrument-candidates.jsonl"):
            if g["status"]!="identity_candidate":continue
            p=g["note"];self.groups[p]=g
            for x in g["existing_sources"]:
                if x["note"]!=p:self.aliases[x["note"]]=p
    def node(self,key,label,kind,source=None,jurisdiction=None,anchor=None,**extra):
        if key not in self.nodes:
            if not label or label.casefold() in {"index","home"}:raise ValueError("invalid graph label "+key)
            self.nodes[key]={"id":key,"label":safe_title(label),"kind":kind,"jurisdiction":jurisdiction,
                             "source":source,"url":path_url(source,anchor) if source else None,**extra}
        return key
    def entity(self,path,keep_provision=False):
        if not isinstance(path,str):return None
        p,_,anchor=path.partition("#")
        if p.endswith("/Index") or p in ("Home","Index"):return None
        if p.startswith("Constitution/Instrument Evidence/Amendment "):
            p="Constitution/Amendments/"+p.rsplit("/",1)[-1]
        if p.startswith("Constitution/Amendment Texts/Amendment "):
            p="Constitution/Amendments/"+p.rsplit("/",1)[-1]
        if p.startswith("Provisions/"):
            if p.startswith("Provisions/additional/"):original="Additional Documents/"+p[len("Provisions/additional/"):]
            else:original="Statutes/"+p[len("Provisions/"):]
            parent=self.entity(original)
            if not parent:return None
            if keep_provision and re.fullmatch(r"Provision [0-9]{1,4}[A-Z]{0,5}",anchor):
                label=self.nodes[parent]["label"]+" · "+anchor
                if not (ROOT/(p+".md")).is_file():return None
                k=self.node(p+"#"+anchor,label,"provision",p,self.nodes[parent].get("jurisdiction"),anchor,source_specific=True)
                self.edge(parent,k,"contains","source provision index",1)
                return k
            return parent
        p=self.aliases.get(p,p)
        if p in self.nodes:return p
        kind=note_kind(p)
        if not kind:return None
        title=read_head(p)
        if not title:
            self.skipped["missing_or_untitled_source"]+=1;return None
        group=self.groups.get(p)
        j=group["jurisdiction"] if group else None
        if kind=="instrument" and not j:
            j=p.split("/")[1 if p.startswith("Statutes/") else 2]
        return self.node(p,title,kind,p,j,candidate_identity=bool(group))
    def edge(self,a,b,kind,evidence,count=1):
        if not a or not b:
            self.skipped["unsupported_endpoint"]+=1;return
        if a==b:
            self.skipped["collapsed_self_edge"]+=1;return
        if kind not in EDGE_TYPES:raise ValueError(kind)
        if a not in self.nodes or b not in self.nodes:raise ValueError("edge endpoint missing")
        k=(a,b,kind)
        e=self.edges.setdefault(k,{"source":a,"target":b,"kind":kind,"count":0,"evidence":collections.Counter()})
        # Counts describe evidence occurrences in each source corpus, not
        # unique legal relationships or cases; overlapping sources are possible.
        if kind=="contains" and e["count"]:
            return
        e["count"]+=int(count);e["evidence"][evidence]+=int(count)
    def load(self):
        constitution=self.node("constitution","Constitution of India","constitution","Constitution/Index","central")
        # These part/schedule containment links are structural; the source
        # indexes themselves are never graph nodes.
        for p in sorted((ROOT/"Constitution/Parts").glob("Part *.md")):
            rel=p.relative_to(ROOT).with_suffix("").as_posix();part=self.entity(rel)
            self.edge(constitution,part,"contains","Constitution part structure")
            for m in re.finditer(r"\[\[(Constitution/Articles/Article [^]|#]+)(?:\|[^]]*)?\]\]",p.read_text(encoding="utf-8")):
                self.edge(part,self.entity(m[1]),"contains","Constitution part structure")
        for p in sorted((ROOT/"Constitution/Schedules").glob("Schedule *.md")):
            self.edge(constitution,self.entity(p.relative_to(ROOT).with_suffix("").as_posix()),"contains","Constitution schedule structure")
        self.edge(constitution,self.entity("Constitution/Preamble"),"contains","Constitution structure")
        for p in sorted((ROOT/"Constitution/Amendments").glob("Amendment *.md")):
            self.entity(p.relative_to(ROOT).with_suffix("").as_posix())
        for p in sorted((ROOT/"Constitution/Articles").glob("Article *.md")):
            self.entity(p.relative_to(ROOT).with_suffix("").as_posix())
        for e in jsonl(DATA/"constitutional-graph/relationships.jsonl"):
            kind=e["kind"];a=e["source"];b=self.entity(e["target"])
            if kind=="constitutional_amendment_editorial_reference_candidate":
                self.edge(self.entity(a),b,"amendment_reference","constitutional editorial register")
            elif kind in {"high_court_article_mention_aggregate","supreme_court_article_mention_aggregate"}:
                if a.startswith("Judgments/Supreme Court/"):
                    court="Supreme Court";url="Judgments/Supreme Court/Index"
                else:
                    name=a.split("#")[0].rsplit("/",1)[-1]
                    court=name.replace("-"," ").title()+" High Court"
                    url=a.split("#")[0]
                k=self.node("court:"+court,court,"court",url)
                self.edge(k,b,"court_mentions","court/year article mention aggregates",e["source_record_count"])
        for e in jsonl(DATA/"amendment-evidence/relationships.jsonl"):
            self.edge(self.entity(e["source"]),self.entity(e["target"]),"amendment_operation","amendment PDF heading / register evidence")
        for p in sorted((DATA/"legal-graph/relationships").glob("*.jsonl")):
            for e in jsonl(p):
                k={"statutory_reference":"statutory_reference","constitutional_reference":"constitutional_reference",
                   "repeal_annotation":"repeal_reference","amendment_heading":"amendment_operation","repeal_heading":"repeal_reference"}.get(e["kind"])
                if k:self.edge(self.entity(e["source"]),self.entity(e["target"]),k,"structured legislation/"+p.stem)
        for e in jsonl(DATA/"provision-edges.jsonl"):
            self.edge(self.entity(e["source"],True),self.entity(e["target"],True),"provision_reference","strict provision citation candidates")
        for e in jsonl(DATA/"gazette-evidence/authority-relationships.jsonl"):
            self.edge(self.entity(e["source"]),self.entity(e["target"]),"delegated_authority","source-note delegation clauses")
        # Link identifiable regulatory matches; otherwise clearly label
        # the source as a collection-level aggregate, never an individual law.
        for p in sorted((DATA/"regulatory-evidence/relationships").glob("*.jsonl")):
            agency=p.stem;rowmap={}
            rf=DATA/"regulatory-evidence/rows"/(agency+".jsonl")
            if rf.is_file():
                for r in jsonl(rf):
                    if r.get("existing_note_candidate"):
                        for rr in r["rows"]:rowmap[rr["row"]]=r["existing_note_candidate"]
            for e in jsonl(p):
                n=e["source_locator"]["row_1_based"];source=self.entity(rowmap.get(n))
                if source:
                    k="delegated_authority" if e["kind"].startswith("explicit_") else e["kind"]
                else:
                    source=self.node("agency:"+agency,AGENCIES.get(agency,agency)+" · source collection","collection",
                                     "Legal Graph/Regulatory Evidence/Collections/"+agency)
                    k="regulatory_mentions"
                self.edge(source,self.entity(e["target"]),k,"regulatory collection/"+agency)
        # Resolve reporter aliases to one explicit metadata record, not a
        # guessed case identity. Court aggregates remain separate from
        # individual citing-judgment candidates.
        cp=DATA/"citation-resolution/citation-index.json"
        resolved=DATA/"citation-resolution/supreme-court-resolved.jsonl"
        if cp.is_file() and resolved.is_file():
            ci=json.loads(cp.read_text(encoding="utf-8"))["keys"]
            by_label={};meta_aliases=collections.defaultdict(set)
            for value in ci.values():
                ml=value["metadata_locator"];key=(ml["year"],ml["row_1_based"])
                by_label[value["citation"]]=key;meta_aliases[key].add(value["citation"])
            def prefer(s):
                return (0 if " INSC " in s else 1 if " SCR " in s else 2 if " SCC " in s else 3,s)
            def metadata_node(key,label=None):
                labels=sorted(meta_aliases.get(key,{label or "Reporter citation"}),key=prefer)
                ident=f"citation-metadata:{key[0]}:{key[1]}"
                n=self.node(ident,labels[0],"judgment",None,"central",citation_only=True,
                            aliases=labels,metadata_locator={"year":key[0],"row_1_based":key[1]})
                # Open the actual annual metadata source; no sensitive case
                # title, party names or individual document identifiers.
                self.nodes[n]["url"]="https://indian-supreme-court-judgments.s3.ap-south-1.amazonaws.com/metadata/parquet/year="+str(key[0])+"/metadata.parquet"
                return n
            court=self.node("court:Supreme Court","Supreme Court","court","Judgments/Supreme Court/Index")
            for e in jsonl(resolved):
                ml=e["target_metadata"];key=(ml["year"],ml["row_1_based"]);target=metadata_node(key,e["target_citation"])
                self.edge(court,target,"reporter_mentions","Supreme Court metadata-resolved source-row mentions")
                if own:=by_label.get(e.get("source_citation")):
                    self.edge(metadata_node(own,e["source_citation"]),target,"judgment_citation","explicit metadata reporter candidate")
            hp=DATA/"citation-resolution/high-court-resolved-targets.jsonl"
            if hp.is_file():
                for e in jsonl(hp):
                    label=e["court"]+" High Court"
                    slug=re.sub(r"[^a-z0-9]+","-",e["court"].lower()).strip("-")
                    src=self.node("court:"+label,label,"court","Judgments/High Courts/"+slug)
                    ml=e["metadata_locator"];target=metadata_node((ml["year"],ml["row_1_based"]),e["citation"])
                    self.edge(src,target,"reporter_mentions","High Court metadata-resolved source-row mentions",e["source_row_mentions"])
    def result(self):
        degree=collections.Counter()
        for a,b,k in self.edges:
            degree[a]+=1;degree[b]+=1
        nodes=sorted(({**v,"degree":degree[k]} for k,v in self.nodes.items()),key=lambda n:n["id"])
        edges=sorted(self.edges.values(),key=lambda e:(e["source"],e["target"],e["kind"]))
        types={k:{"label":v[0],"verification":v[1]} for k,v in EDGE_TYPES.items()}
        counts=collections.Counter(n["kind"] for n in nodes);relations=collections.Counter(e["kind"] for e in edges)
        if not nodes or not edges:raise ValueError("empty semantic network")
        if any(n["label"].lower()=="index" for n in nodes):raise ValueError("index node leaked")
        manifest={"nodes":len(nodes),"edges":len(edges),"connected_nodes":sum(bool(n["degree"]) for n in nodes),
                  "index_nodes":0,"nodes_by_kind":dict(counts),"edges_by_kind":dict(relations),
                  "skipped":dict(self.skipped),"verification":"typed source evidence, not verified legal effect"}
        return {"nodes":nodes,"edges":edges,"edgeTypes":types,"manifest":manifest}
def file_label(n):
    # Bound both the displayed name and UTF-8 filesystem component size.
    # Non-Latin legal titles remain readable on Linux, Windows and macOS.
    label=re.sub(r'[\\/:*?"<>|#^\[\]]'," ",n["label"])
    label=" ".join(label.split()).strip(" .")[:105]
    label=label.encode("utf-8")[:185].decode("utf-8","ignore").rstrip(" .") or n["kind"]
    if re.fullmatch(r"(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?",label,re.I):label="_"+label
    return label
def export_native(result):
    nodes=result["nodes"];edges=result["edges"]
    labels={n["id"]:file_label(n) for n in nodes}
    collisions=collections.Counter(v.casefold() for v in labels.values())
    names={n["id"]:labels[n["id"]]+(" — "+sha(n["id"])[:10] if collisions[labels[n["id"]].casefold()]>1 else "")+".md" for n in nodes}
    # Case-folded filenames must remain distinct on case-insensitive filesystems.
    if len({v.casefold() for v in names.values()})!=len(nodes):raise ValueError("case-insensitive filename collision")
    # Restrict generated paths to this dedicated projection. Regeneration is
    # deterministic; never delete or rewrite any of the original legal notes.
    incoming=collections.defaultdict(list);outgoing=collections.defaultdict(list)
    for e in edges:
        outgoing[e["source"]].append(e);incoming[e["target"]].append(e)
    NATIVE.mkdir(parents=True,exist_ok=True)
    keep=set()
    for n in nodes:
        path=NATIVE/names[n["id"]];keep.add(path.name)
        title=n["label"].replace("\n"," ")
        lines=["---","title: "+json.dumps(title,ensure_ascii=False),"tags: [legal-network, legal-"+n["kind"]+"]","---","", "# "+title,"",
               "Semantic graph projection; original source records are unchanged. Candidate relationships are not verified legal effect.",""]
        if n["source"]:
            # Keep the source accessible while excluding it from the semantic
            # graph using the saved graph query.
            lines.append("[["+n["source"]+"|Read original source note]]")
        else:
            lines.append("Reporter-citation label only; no judgment text reproduced.")
            if n.get("metadata_locator"):
                m=n["metadata_locator"];lines.append(f"Metadata year {m['year']}, 1-based row {m['row_1_based']}.")
                lines.append("[Open annual eSCR-derived metadata source]("+n["url"]+")")
                lines.append("Parallel reporter labels: "+", ".join(n.get("aliases",[])))
        for direction,rels in (("Outgoing relationships",outgoing[n["id"]]),("Incoming relationships",incoming[n["id"]])):
            if not rels:continue
            lines.extend(["","## "+direction,""])
            for e in rels:
                other=e["target"] if direction.startswith("Outgoing") else e["source"]
                label=EDGE_TYPES[e["kind"]][0]
                lines.append("- "+label+" — [[Legal Network/Nodes/"+names[other][:-3]+"]] ("+str(e["count"])+" source evidence occurrences)")
        path.write_text("\n".join(lines)+"\n",encoding="utf-8")
    for p in NATIVE.glob("*.md"):
        if p.name not in keep:p.unlink()
    index=ROOT/"Legal Network"/"Network Guide.md"
    index.write_text("# Legal Network\n\nUse Obsidian Graph View with search filter:\n\n"+
        '    path:"Legal Network/Nodes"\n\n'+
        "Turn off tags, attachments, and unresolved links. Nodes represent articles, instruments, provisions, amendments, courts and citation identities; links represent typed source evidence. No catalogue indexes are part of the filtered network.\n\n"+
        f"{result['manifest']['nodes']:,} entities; {result['manifest']['edges']:,} relationship combinations.\n\n"+
        "The [interactive web network](https://crash0v3rrid3.github.io/Bharat/legal-network/) uses the same evidence projection. Original legal text remains in its source notes.\n",encoding="utf-8")
    # Verify every projected endpoint exists.
    if len(keep)!=len(nodes) or any(not (NATIVE/f).is_file() for f in keep):raise ValueError("native node export mismatch")
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--native",action="store_true");p.add_argument("--web-output",type=Path);a=p.parse_args()
    g=Graph();g.load();r=g.result()
    if a.native:
        export_native(r);dump(OUT/"manifest.json",r["manifest"])
        dump(OUT/"network.json",r)
    if a.web_output:
        out=a.web_output/"legal-network";out.mkdir(parents=True,exist_ok=True)
        dump(out/"network.json",r)
        shutil.copyfile("site/legal-network.html",out/"index.html")
    print(json.dumps(r["manifest"],indent=2),flush=True)
if __name__=="__main__":main()
