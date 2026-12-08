"""Watch public legal source releases and official page metadata without copying legal text."""
import hashlib
import json
import urllib.request
from pathlib import Path
def get(url):
    req=urllib.request.Request(url,headers={"User-Agent":"IndiaLegalVaultSourceMonitor/1.0","Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=30) as r:
        return r.read(10*1024*1024)
def run():
    out={}
    sources={
        "primary_statutes":"https://huggingface.co/api/datasets/ddycorp/CPT-Dataset-Indian-Constitution",
        "additional_documents":"https://huggingface.co/api/datasets/KanoonGPT/indian-legal-documents",
        "court_decisions":"https://huggingface.co/api/datasets/overthelex/indian-court-decisions",
        "gazette_catalogue":"https://api.github.com/repos/courtreach/gazette-index/commits/main",
        "constitutional_history":"https://api.github.com/repos/vijaya22/constitution-history/commits/main",
        "tn_gazette":"https://api.github.com/repos/DigitalIndiaArchiver/TNGazette/commits/main",
        "legislative_department":"https://www.legislative.gov.in/documents/constitution-of-india",
        "official_gazette":"https://egazette.gov.in/"
    }
    for name,url in sources.items():
        try:
            b=get(url)
            if "/api/" in url or "api.github.com" in url:
                r=json.loads(b)
                out[name]={"url":url,"revision":r.get("sha"),"last_modified":r.get("lastModified") or r.get("commit",{}).get("committer",{}).get("date")}
            else:out[name]={"url":url,"response_sha256":hashlib.sha256(b).hexdigest(),"warning":"Page change may be dynamic; not a legislative change determination."}
        except Exception as e:out[name]={"url":url,"error":str(e)}
    path=Path("data/official/source-release-monitor.json")
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    print(out)
if __name__=="__main__":run()
