# Partial recovery and verification status

This records completed processing separately from open legal verification. Do not treat an indexed source, extracted text layer, candidate match or date claim as proof of the current law.

| Workstream | Completed processing | Remaining |
|---|---|---|
| Amendment instruments | 106/106 PDF extractions; 12 require OCR review; 326 operation candidates | Proofreading, legal effect and official register reconciliation |
| Dated Constitution editions | 256-page 2020 edition extracted, fingerprinted, with no blank text pages; two other dated editions indexed | Independently verify wording and historical application |
| Historical reconstruction | Chronology for 153 versions; 25 gap-bearing versions, 13 distinct placeholders | Recover actual prior wording from authentic historical sources |
| Provision comparison | All 72,123 anchor pairs mechanically compared; 478 more notes have alternative structured navigation | 10,804 targeted notes initially lacked alternative navigation; regulatory scan identified eight additional candidates; no exact equivalences established |
| Regulatory reconciliation | All 554,191 rows across 12 collections scanned; 23,020 relationship candidates; 1,579 commencement clause candidates | Verify source matches, duplicate labels, unresolved references and legal effects |
| Alternative statutory recovery | 1,264 additional provision-navigation notes and 595 source-row-only notes; six conflict groups indexed | 8,945 of the 10,804-note review baseline still lack alternative navigation; authoritative identity review pending |
| Gazette source links | 55,474 route candidates, 1,854 exact-ID mention edges | Four PDF pilot requests failed TLS certificate verification; complete source coverage and PDF identities unverified |
| Delegation and commencement | 3,899 authority candidates and 12,017 commencement clauses | Verify each provision's legal authority, notification, appointed date and exceptions |
| Court and tribunal sources | Existing citation and catalogue coverage retained | Date coverage, precedent semantics, district courts, authentic tribunal and judgment text |
 
## Evidence and manifests

- [Amendment extraction evidence](../data/amendment-evidence/manifest.json)
- [Historical chronology](../data/constitutional-history/manifest.json)
- [Provision review](../data/provision-review/manifest.json)
- [Gazette and authority evidence](../data/gazette-evidence/manifest.json)

## Reproduce private text extractions

Run from the repository root in an isolated environment. Python 3.12, Git, Tesseract English OCR and requests, beautifulsoup4, pymupdf and pyarrow are used by the recovery scripts. OCR is only a fallback. Source TLS verification must remain enabled.

```sh
python -m pip install requests beautifulsoup4 pymupdf 'pyarrow>=18,<24'
python scripts/amendment_evidence.py --ocr --local-text local/amendment-evidence
python scripts/amendment_evidence.py --ocr --retry-missing
python scripts/constitutional_history_evidence.py
python scripts/gazette_evidence.py --local-text local/gazette --id CG-DL-E-18082023-248184
```

The first command running amendment_evidence exports unreviewed text locally; the retry-only command preserves already successful fingerprints and retries unresolved source records, but does not export previous text. The GitHub Actions runner's private local outputs are ephemeral, not retained artifacts or downloadable public files. The public repository keeps metadata, page hashes, routes and review candidates. Do not add local text, court metadata or private artifacts to Git. Only distribute material after checking applicable source terms, legal requirements and redaction.

The court register has incompatible TLS renegotiation configuration from the runner. The e-Gazette pilot failed certificate validation. Neither security control is disabled. Remaining placeholders and legal-effect claims require authoritative sources and human review; do not fill them by guessing.
