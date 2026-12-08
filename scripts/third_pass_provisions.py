"""Third-pass navigation and source quality triage for the unresolved second-pass records.

Do not mutate source notes or assert legal provision boundaries. Recover only
conservative sequential heading candidates, otherwise queue source replacement.
"""
import argparse
import collections
import hashlib
import json
import re
from pathlib import Path

ROOT=Path("vault")
BACKLOG=Path("data/second-pass-coverage.jsonl")
OUT=ROOT/"Provision Recovery"
TYPE=re.compile(r"^(?:act|bare act|act \(bare act\)|rules?|regulations?|legislation|legislation \(act\)|legislation \((?:amendment act|act amendment)\)|ordinance|statute|repealed|act\s*/\s*rules|rules\s*/\s*regulation)$",re.I)
START=re.compile(r"^(?:short title|definitions?|interpretation|commencement|extent(?: and commencement)?|application|preliminary)\b",re.I)
# Only distinctive heading separators and explicit Markdown headings. Plain
# numbered lists are deliberately excluded. Accept OCR punctuation variants
# (1, Short title ...:-), which the older regex did not handle.
LINE=re.compile(r"^[ \t]*(?:#{1,6}[ \t]+)?(?:\*\*)?(?:(section|rule|regulation|article)[ \t]+)?(\d{1,4}[A-Z]{0,3})[.,)][ \t]+([^\n]{2,160}?)(?:[ \t]*[:.][ \t]*[-–—]{1,3}|[ \t]+[–—][ \t]*|[ \t]*\*\*)(?:[ \t]*|$)",re.I)
MARKDOWN=re.compile(r"^[ \t]*#{2,6}[ \t]+(?:(section|rule|regulation|article)[ \t]+)?(\d{1,4}[A-Z]{0,3})[.:)][ \t]+([A-Z][^\n]{2,140})$",re.I)
FLAT=re.compile(r"(?<![A-Za-z0-9])(\d{1,4}[A-Z]{0,3})[.,][ \t]+((?:Short title|Definitions?|Interpretation|Commencement|Extent)[^:\n]{0,100})[:.][ \t]*[-–—]",re.I)

def read_source(path):
    text=path.read_text(encoding="utf-8")
    lines=text.splitlines()
    if not lines or lines[0]!="---": return "",0
    try: end=lines.index("---",1)+1
    except ValueError: return "",0
    # Stop before the research annotations; retain original source line numbers.
    stop=next((i for i in range(end,len(lines)) if lines[i].startswith(("## Research notes","## Constitutional reference candidates"))),len(lines))
    return "\n".join(lines[end:stop]),end

def sequential(nums):
    if not nums or nums[0] not in ("1","2"): return False
    previous=0
    for value in nums:
        match=re.fullmatch(r"(\d+)([A-Z]*)",value)
        if not match: return False
        number=int(match[1])
        if previous and (number<previous or number>previous+1): return False
        previous=number
    return len({re.match(r"\d+",n)[0] for n in nums})>=3

def candidates(body,line_offset):
    found=[]
    for i,line in enumerate(body.splitlines(),line_offset+1):
        if line.startswith(("## Schedule","## SCHEDULE","## Annexure")): break
        m=LINE.match(line) or MARKDOWN.match(line)
        if m:
            kind=(m[1] or "").lower()
            n=m[2].upper()
            heading=m[3].strip()
            # Avoid headings consisting mostly of numbers, symbols or fragments.
            if sum(c.isalpha() for c in heading)<4: continue
            found.append((kind,n,i,1,heading))
    if len(found)<3:
        return [],"too_few_distinct_heading_candidates"
    ids=[x[1] for x in found]
    if len(set(ids))!=len(ids):
        return [],"duplicate_numbering_or_contents"
    if not sequential(ids):
        return [],"nonsequential_numbering"
    if not START.match(found[0][4]) and not all(x[0] for x in found):
        return [],"no_opening_statutory_heading"
    return [{"label":k or "numbered-heading","number":n,"line":i,"column":col}
            for k,n,i,col,_ in found],"navigation_candidates"

def quality(body):
    # This is an intentionally weak flag for likely damaged extraction, never
    # a replacement for the authoritative PDF. Non-Latin documents are not
    # penalized just for using a different writing system.
    words=re.findall(r"[A-Za-z]+",body)
    total=sum(c.isalpha() for c in body)
    latin=sum(len(w) for w in words)
    if total<100: return "short_or_empty_source"
    if latin/max(total,1)<.5: return "non_latin_or_mixed_script_review"
    if len(words)>40 and sum(len(w)==1 for w in words)/len(words)>.30:
        return "possible_ocr_fragmentation"
    if body.count("\ufffd")>5: return "replacement_characters"
    if len(words)>100 and max((len(l) for l in body.splitlines()),default=0)>3000:
        return "flattened_layout_or_extraction"
    return "needs_better_source_or_manual_boundary_review"

def write(path,text):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(text,encoding="utf-8")

def self_test():
    s="1, Short title, extent and commencement:-\nThese rules apply.\n2. Definitions:- In these Rules\nSome text.\n3. Procedure:- Subject to the Act."
    results,why=candidates(s,10)
    assert [r["number"] for r in results]==["1","2","3"], (results,why)
    assert results[0]["line"]==11
    assert not candidates("1. First item\n2. Second item\n3. Third item",0)[0]
    assert not candidates(s+"\n2. Definitions:- another block",0)[0]
    assert not candidates("1. Definitions:-\n5. Application:-\n6. Procedure:-",0)[0]
    assert not candidates("1. Some facts:-\n2. More facts:-\n3. Extra facts:-",0)[0]

def run():
    records=[]; counts=collections.Counter(); reasons=collections.Counter()
    backlog_by_type=collections.Counter(); pending_by_type=collections.Counter()
    groups=collections.defaultdict(list); seen=set()
    for raw in BACKLOG.read_text(encoding="utf-8").splitlines():
        rec=json.loads(raw)
        if rec.get("status")!="no_confident_numbered_heading": continue
        source=rec["source"]; kind=str(rec.get("kind") or "unknown")
        if source in seen: raise ValueError("duplicate backlog source: "+source)
        seen.add(source);counts["backlog_documents"]+=1;backlog_by_type[kind]+=1
        if not TYPE.fullmatch(kind.strip()):
            counts["non_target_documents"]+=1
            pending_by_type[kind]+=1
            continue
        counts["targeted_statutory_documents"]+=1
        p=ROOT/(source+".md")
        if not p.is_file() or not p.resolve().is_relative_to(ROOT.resolve()):
            counts["missing_source_notes"]+=1
            pending_by_type[kind]+=1
            records.append({"source":source,"kind":kind,"status":"missing_source_note"})
            continue
        body,start=read_source(p)
        result,reason=candidates(body,start)
        digest=hashlib.sha256(p.read_bytes()).hexdigest()
        if not result:
            why=quality(body); reasons[why]+=1; pending_by_type[kind]+=1
            counts["targeted_requiring_review"]+=1
            records.append({"source":source,"kind":kind,"status":"source_review","quality_flag":why,"heading_rejection":reason,"source_note_sha256":digest})
            continue
        counts["recovered_navigation_documents"]+=1
        counts["recovered_navigation_candidates"]+=len(result)
        folder=source.split("/")[0]
        rel="Provision Recovery/Notes/"+source
        lines=["# Third-pass source navigation","","Original: [["+source+"]]","",
               "Unverified heading candidates only. Source note SHA-256: "+digest,""]
        for item in result:
            lines.extend([f"## {item['label'].title()} {item['number']}","",
                          f"Source line {item['line']}. [[{source}|Open original source note]].",""])
        write(ROOT/(rel+".md"),"\n".join(lines)+"\n")
        groups[folder].append(rel)
        records.append({"source":source,"kind":kind,"status":"navigation_candidates",
                        "source_note_sha256":digest,"note":rel,"candidates":result})
    if counts["backlog_documents"]!=22145:
        raise ValueError(f"Unexpected baseline count: {counts['backlog_documents']} (expected 22145)")
    manifest=dict(counts)
    manifest.update(remaining_without_confident_navigation=counts["backlog_documents"]-counts["recovered_navigation_documents"],
                    quality_review_flags=dict(reasons),remaining_by_source_type=dict(pending_by_type),
                    verification="unverified_sequential_heading_candidates_only")
    write(Path("data/third-pass-manifest.json"),json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
    write(Path("data/third-pass-coverage.jsonl"),"".join(json.dumps(r,ensure_ascii=False)+"\n" for r in records))
    lines=["# Third-pass provision recovery","","Only source-line pointers, not legally verified section boundaries.","",
           f"- Targeted statutory documents: {counts['targeted_statutory_documents']:,}",
           f"- Documents with recovered navigation: {counts['recovered_navigation_documents']:,}",
           f"- Additional navigation candidates: {counts['recovered_navigation_candidates']:,}",
           f"- Targeted records requiring source review: {counts['targeted_requiring_review']:,}",""]
    for group,notes in sorted(groups.items()):
        rel="Provision Recovery/Groups/"+group
        write(ROOT/(rel+".md"),"# "+group+"\n\n"+"\n".join(f"- [[{x}]]" for x in notes)+"\n")
        lines.append(f"- [[{rel}|{group}]] — {len(notes):,} notes")
    lines.extend(["","Review queue: data/third-pass-coverage.jsonl. Replace damaged transcriptions using official sources rather than guessing legal text."])
    write(OUT/"Index.md","\n".join(lines)+"\n")
    print(json.dumps(manifest,ensure_ascii=False),flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--self-test",action="store_true")
    a=p.parse_args();self_test()
    if not a.self_test:run()
