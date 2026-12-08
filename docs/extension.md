# Corpus extension

- `scripts/provisions.py`: generates per-instrument Markdown with individually addressable headings; strict heading candidates, not verified complete section decomposition. Unparsed documents are counted. Exact source notes are retained. Edges only for unique instrument-title/year matches and explicit local citations. Ambiguous references are not asserted.
- `scripts/import_additional.py`: imports pinned KanoonGPT/indian-legal-documents (35,851 advertised rows; Apache-2.0 compilation) into a separate namespace. Sources may overlap; no assertion of unique laws or official validity. Contains notifications, circulars and regulations but is not a complete Gazette archive.
- `scripts/import_cases.py`: downloads accessible Supreme Court and High Court Parquet splits at pinned revision 30e604222ae94c9881dd42626b2cd07294cf1e56. Run locally: `python scripts/import_cases.py --court supreme_court`, or `--court high_courts`. Add `--include-text` only in a secure private local environment. About 24.8 GB compressed upstream. Case archive is not committed; no party names are exported. Export only reviewed/redacted texts. Dataset CC BY 4.0, attributed to overthelex; original court restrictions still apply.
- Official Gazette and constitutional source monitoring uses a separate workflow. Hashes and diffs identify changes, not commencement or validity.

Full historical versions require authenticated dated source editions; do not reverse-engineer missing text from amendment titles. Full tribunal, Gazette and historical coverage is not yet available from these sources.
