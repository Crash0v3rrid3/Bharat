"""Generate anonymized aggregate case indexes and a source-row citation locator table.
Full case text, party names and case identifiers are not copied into Git.
"""
import collections
import json
import sqlite3
from pathlib import Path

def main():
    db=sqlite3.connect("local/cases.sqlite")
    root=Path("vault/Judgments/Supreme Court")
    root.mkdir(parents=True,exist_ok=True)
    article_paths={p.stem.removeprefix("Article ").replace("-","").upper():p.relative_to(Path("vault")).with_suffix("").as_posix() for p in Path("vault/Constitution/Articles").glob("Article *.md")}
    years=collections.defaultdict(list); totals=collections.Counter(); linked=0; records=0
    for year,source_file,source_row,articles in db.execute("select year,source_file,source_row,articles from cases where source_file like 'supreme_court/%' order by year,source_file,source_row"):
        records+=1
        paths=sorted({article_paths[a.replace("-","")] for a in json.loads(articles) if a.replace("-","") in article_paths})
        if not paths:continue
        linked+=1
        for p in paths:totals[p]+=1
        years[str(year or "unknown")].append((source_file,source_row,paths))
    index=["# Supreme Court citation candidates","","Source: [overthelex/indian-court-decisions](https://huggingface.co/datasets/overthelex/indian-court-decisions) at revision 30e604222ae94c9881dd42626b2cd07294cf1e56 (CC BY 4.0). Source rows are zero-based. No party names or judgment text included. Mentions are not holdings or precedent treatment.","",f"Scanned {records:,} source records; {linked:,} contained recognized explicit constitutional citations.",""]
    for year,items in sorted(years.items()):
        index.append(f"- [[Judgments/Supreme Court/{year}|{year}]] ({len(items)} citation-bearing records)")
        lines=["# "+year,"","Source split and zero-based row locator; constitutional references are candidates.",""]
        for file,row,paths in items:
            lines.append("- "+file+" / "+str(row)+" — "+", ".join("[["+p+"|"+p.rsplit("/",1)[-1]+"]]" for p in paths))
        (root/(year+".md")).write_text("\n".join(lines)+"\n",encoding="utf-8")
    (root/"Index.md").write_text("\n".join(index)+"\n",encoding="utf-8")
    (root/"manifest.json").write_text(json.dumps({"records_scanned":records,"linked_records":linked,"citation_candidates":sum(totals.values()),"distinct_articles":len(totals)},indent=2)+"\n")
    print(records,linked,sum(totals.values()))
if __name__=="__main__":main()
