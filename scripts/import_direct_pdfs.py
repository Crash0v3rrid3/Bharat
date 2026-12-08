"""Retry only directly verified official document URLs; TLS verification remains enabled."""
import json
from pathlib import Path
from scripts.import_official import pdf,write_note,editions,REG
ROOT=Path("vault/Constitution/Amendment Texts")
URLS={1:"https://www.legislative.gov.in/static/uploads/2025/07/f3789482ad0dfee795e54fb88c0401e6.pdf",106:"https://www.legislative.gov.in/static/uploads/2025/07/677f65dda7c606ba1d13b8430af70555.pdf"}
def main():
    ROOT.mkdir(parents=True,exist_ok=True)
    results={}
    for n,url in URLS.items():
        title=f"Amendment {n:03d}"
        try:
            body,meta=pdf(url)
            meta.update(source_register=REG,amendment_number=n,kind="amendment_text")
            write_note(ROOT/(title+".md"),meta,title,"[[Constitution/Amendments/"+title+"|Amendment register]]\n\nSource PDF may include the statement of objects and reasons or other Gazette material. Verify enacted wording independently.\n\n"+body)
            results[str(n)]={"status":"text_extracted",**meta}
        except Exception as e:results[str(n)]={"status":"needs_review","error":str(e),"source":url}
    (ROOT/"Index.md").write_text("# Directly retrieved amendment instruments\n\n"+"\n".join(f"- [[Constitution/Amendment Texts/Amendment {int(n):03d}|Amendment {int(n):03d}]]" if v["status"]=="text_extracted" else f"- Amendment {int(n):03d}: source review required" for n,v in results.items())+"\n\nRemaining instruments: [[Constitution/Amendments/Index|amendment register]].\n")
    (ROOT/"manifest.json").write_text(json.dumps(results,indent=2)+"\n")
    print(results,flush=True)
    editions()
if __name__=="__main__":main()
