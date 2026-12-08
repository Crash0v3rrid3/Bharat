# Bulk ingestion

## Accessible document corpus

[Indian Law Corpus for Continued Pretraining](https://huggingface.co/datasets/ddycorp/CPT-Dataset-Indian-Constitution) contains 169,340 rows (1.02 GB Parquet), including deliberate duplicates, general-English text, statutes, rules and judgments. The importer pins revision 9f9bf098860aa524d23b03fa7ea11ec5132eee9a, excludes judgments, general text and the redundant Constitution, skips training copies, preserves source text and writes per-document notes and a manifest. The upstream text is cleaned, lacks some footnotes and excludes amendment Acts; not authoritative or comprehensive. No claim of current legal effect.

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests
python scripts/import_statutes.py --output vault/Statutes
```

Use --limit 20 --output /tmp/india-preview for a smoke import or --parquet /path/to/train.parquet for a local file. Output must be empty. Commit generated notes only to a private repo after rights review. The upstream warns that judgments may contain protected identities; do not republish them. Store case corpora separately with appropriate redaction.

## Section-level source

[Open India Law](https://github.com/Vaquill-AI/open-india-law) has a CC BY 4.0 compilation license and over a million statutory and regulatory provisions. Its [Hugging Face dataset](https://huggingface.co/datasets/vaquill/open-india-law) is gated for the connected account; request access or use an approved provider mirror. Not ingested yet. Amendment tracking, section-level relations, Gazette and judgments remain pending.
