# Structured legal source import

The public vault contains source catalogues and forum/year aggregates from Open India Law v2026.08.1. The checksummed import processed 1,098,269 legislative and regulatory rows, 22,264 source instrument IDs across files, and 813,168 tribunal matter rows. Counts overlap other corpora and are not deduplicated legal instruments. 3,935 exact normalized title/year/jurisdiction matches are candidates for reconciliation, not asserted equivalence. 36,734 source rows have no provision number.

## Private full-text Obsidian import

Use a trusted local machine. From the repository root:

```sh
python -m pip install 'pyarrow>=18,<24' requests beautifulsoup4 pymupdf
python scripts/import_structured_law.py --local-text local/structured-law-v2026.08.1
python scripts/recover_amendment_sources.py --local-text local/amendments
```

Open the local directory in Obsidian separately, or selectively copy reviewed notes into a private vault. Local extraction has not been executed or verified in this session. Do not put the raw corpus or case-identifying records in the public repository; assess source-specific redistribution terms and legal restrictions. The structured importer verifies each file against the upstream checksum before processing, preserves source row order and retains duplicate provision numbers rather than silently dropping them. Local output must be empty on first import; the script rejects nonempty output to avoid duplicate append. Tribunal files remain aggregate-only in this importer. Scanned amendment instruments need a separate reviewed transcription process. Source routes for all 106 amendment Acts are recorded in the vault; 94 passed automated text identity checks, nine additional were visually confirmed on the first page, and three use compilation-level routes.

## Next reconciliation stage

Compare existing notes and structured sources by jurisdiction, Act number and year before asserting identical instruments. Verify heading, source edition, amendment history, commencement and repeal separately. Keep alternative transcriptions and source fingerprints. Missing provision numbers and ambiguous source matches require manual review.
