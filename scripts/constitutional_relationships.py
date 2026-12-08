"""Build constitutional navigation from already published, non-identifying indexes.

Court edges aggregate textual mentions, NOT holdings, precedent treatment or
binding authority. Amendment edges reproduce the existing editorial-reference
register without inferring actual changes or commencement.
"""
import argparse
import collections
import json
import re
from pathlib import Path

ROOT=Path("vault")
OUT=ROOT/"Legal Graph/Constitutional Relationships"
DATA=Path("data/constitutional-graph")
WIKI=re.compile(r"\[\[([^]|#]+)(?:#[^]|]+)?(?:\|[^]]*)?\]\]")
ARTICLE=re.compile(r"^Constitution/Articles/Article [^/]+$")
HC_LINE=re.compile(r"^- \[\[(Constitution/Articles/Article [^]|]+)(?:\|[^]]*)?\]\]: ([\d,]+) records?$")
SC_LINE=re.compile(r"^- (supreme_court/(?:train|test|validation)\.parquet) / (\d+)\s+[—–-]\s+")
YEAR_HEADING=re.compile(r"^## ((?:19|20)\d{2}|Unknown)$")
def write(p,s):
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding="utf-8")
def dump(p,v):write(p,json.dumps(v,ensure_ascii=False,indent=2)+"\n")
def wiki(path,label=None):
    return "[["+path+("|"+label if label else "")+"]]"
def check(path):
    p=ROOT/(path+".md")
    if not p.is_file():raise ValueError("Missing note: "+path)
    return p
def targets(s,prefix):
    return [m[1] for m in WIKI.finditer(s) if m[1].startswith(prefix)]
def self_test():
    assert targets("[[Constitution/Articles/Article 14|Article 14]]","Constitution/Articles/")==["Constitution/Articles/Article 14"]
    assert HC_LINE.fullmatch("- [[Constitution/Articles/Article 14|Article 14]]: 1,234 records")[2]=="1,234"
    assert SC_LINE.match("- supreme_court/train.parquet / 42 — [[Constitution/Articles/Article 14]]")
def run():
    articles={p.relative_to(ROOT).with_suffix("").as_posix() for p in (ROOT/"Constitution/Articles").glob("Article *.md")}
    amends=collections.defaultdict(set)
    court_hc=collections.defaultdict(collections.Counter)
    court_sc=collections.defaultdict(collections.Counter)
    edges=[];stats=collections.Counter()
    for n in range(1,107):
        src=f"Constitution/Amendments/Amendment {n:03d}"
        body=check(src).read_text(encoding="utf-8")
        section=body.split("## Provisions citing this amendment",1)
        if len(section)!=2:raise ValueError("Missing amendment section "+src)
        section=section[1].split("\n## ",1)[0]
        for m in WIKI.finditer(section):
            t=m[1]
            if not t.startswith(("Constitution/Articles/","Constitution/Schedules/","Constitution/Appendices/")) and t!="Constitution/Preamble":continue
            check(t)
            if src in amends[t]:continue
            amends[t].add(src)
            edges.append({"source":src,"target":t,"kind":"constitutional_amendment_editorial_reference_candidate",
                          "verification":"source_editorial_reference_not_enactment_or_commencement"})
            stats["amendment_editorial_relationships"]+=1
    hindex=check("Judgments/High Courts/Index").read_text(encoding="utf-8")
    for p in targets(hindex,"Judgments/High Courts/"):
        if p.endswith("/Index"):continue
        note=check(p).read_text(encoding="utf-8")
        yr=None;stats["high_court_notes"]+=1
        for l in note.splitlines():
            if match:=YEAR_HEADING.fullmatch(l):
                yr=match[1]
            if match:=HC_LINE.fullmatch(l):
                if yr is None:raise ValueError("Missing court year heading")
                target=match[1];n=int(match[2].replace(",",""));check(target)
                anchor=p+"#"+yr
                if anchor in court_hc[target]:raise ValueError("Duplicate HC aggregate "+anchor+" "+target)
                court_hc[target][anchor]=n;stats["high_court_article_mentions"]+=n
                edges.append({"source":anchor,"target":target,"kind":"high_court_article_mention_aggregate","source_record_count":n,
                              "verification":"source_row_mentions_not_precedent"})
                stats["high_court_article_year_edges"]+=1
    hm=json.loads((ROOT/"Judgments/High Courts/manifest.json").read_text())
    if stats["high_court_article_mentions"]!=hm["citation_candidates"]:raise ValueError("HC citation total mismatch")
    if stats["high_court_notes"]!=hm["court_labels"]:raise ValueError("HC court count mismatch")
    sindex=check("Judgments/Supreme Court/Index").read_text(encoding="utf-8")
    seen=set()
    for p in targets(sindex,"Judgments/Supreme Court/"):
        if p.endswith("/Index"):continue
        note=check(p).read_text(encoding="utf-8")
        for l in note.splitlines():
            m=SC_LINE.match(l)
            if not m:continue
            record=(m[1],int(m[2]))
            if record in seen:raise ValueError("Duplicate SC source row "+str(record))
            seen.add(record)
            refs=set(t for t in targets(l,"Constitution/Articles/") if ARTICLE.fullmatch(t))
            if not refs:raise ValueError("SC citation row without links")
            for t in refs:
                check(t)
                court_sc[t][p]+=1;stats["supreme_court_article_mentions"]+=1
    stats["supreme_court_citation_rows"]=len(seen)
    expected=re.search(r"Scanned [\d,]+ source records; ([\d,]+) contained recognized",sindex)
    if not expected or len(seen)!=int(expected[1].replace(",","")):raise ValueError("SC citation row count mismatch")
    for t,by_year in sorted(court_sc.items()):
        for p,n in sorted(by_year.items()):
            edges.append({"source":p,"target":t,"kind":"supreme_court_article_mention_aggregate","source_record_count":n,
                          "verification":"source_row_mentions_not_precedent"})
            stats["supreme_court_article_year_edges"]+=1
    index=["# Constitutional relationships","",
           "Article-centred navigation across amendment-register links, Supreme Court source rows and High Court court/year citation aggregates. These are source mentions, not interpretations, holdings or binding precedent.",""]
    for k,v in sorted(stats.items()):index.append(f"- {k.replace('_',' ').title()}: {v:,}")
    index.extend(["","## Article relationship notes",""])
    def natural(t):
        m=re.search(r"Article (\d+)(.*)$",t)
        return (int(m[1]),m[2]) if m else (99999,t)
    for t in sorted(articles,key=natural):
        label=t.split("/")[-1];rel="Legal Graph/Constitutional Relationships/Articles/"+label
        sc=court_sc.get(t,{});hc=court_hc.get(t,{});a=amends.get(t,set())
        if not (sc or hc or a):continue
        stats["article_relationship_notes"]+=1
        index.append(f"- {wiki(rel,label)} — {len(a)} amendment-register links, {sum(sc.values()):,} Supreme Court mentions, {sum(hc.values()):,} High Court mentions")
        lines=["# "+label+" — source relationships","",wiki(t,"Read source article"),"",
               "Citation counts are per source record, not unique cases or binding precedents. Editorial references are not verified legal amendments.","",
               "## Amendment register references",""]
        lines.extend("- "+wiki(x) for x in sorted(a))
        if not a:lines.append("_No recorded editorial reference candidate._")
        lines.extend(["","## Supreme Court by source year",f"{sum(sc.values()):,} mentions.",""])
        lines.extend(f"- {wiki(p,p.split('/')[-1])}: {n:,}" for p,n in sorted(sc.items()))
        if not sc:lines.append("_No indexed mentions._")
        lines.extend(["","## High Courts by court and year",f"{sum(hc.values()):,} mentions.",""])
        per=collections.defaultdict(list)
        for path,n in sorted(hc.items()):
            court,year=path.split("#",1);per[court].append((path,year,n))
        for court,entries in sorted(per.items()):
            lines.extend(["",f"### {court.split('/')[-1].replace('-',' ').title()} — {sum(n for _,_,n in entries):,} mentions",""])
            lines.extend(f"- {wiki(path,yr)}: {n:,}" for path,yr,n in entries)
        if not hc:lines.append("_No indexed mentions._")
        write(ROOT/(rel+".md"),"\n".join(lines)+"\n")
    nonarticles=sorted(t for t in amends if t not in articles)
    index.extend(["","## Other constitutional provisions with amendment-register links",""])
    for t in nonarticles:
        index.append(f"- {wiki(t)} — "+", ".join(wiki(s) for s in sorted(amends[t])))
    index.extend(["","Machine-readable records: data/constitutional-graph/relationships.jsonl.",""])
    stats["relationship_edges"]=len(edges)
    write(OUT/"Index.md","\n".join(index))
    write(DATA/"relationships.jsonl","".join(json.dumps(x,ensure_ascii=False)+"\n" for x in edges))
    result={"counts":dict(stats),"high_court_source_revision":hm["revision"],"verification":"source_reference_aggregates_not_legal_holdings"}
    dump(DATA/"manifest.json",result);print(json.dumps(result),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true")
    a=p.parse_args();self_test()
    if not a.self_test:run()
