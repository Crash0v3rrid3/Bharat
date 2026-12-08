# Legal relationship graph

The graph is a source-preserving research index, not an authoritative consolidated legal text.

## Constitutional relationships

- Entry: [constitutional graph](../vault/Legal%20Graph/Constitutional%20Relationships/Index.md).
- The manifest at `data/constitutional-graph/manifest.json` records validated totals.
- Amendment edges represent references in the imported editorial register; they do not establish operative dates or precise legislative changes.
- Court edges count explicit article mentions by source court and year. They neither establish a holding nor indicate whether an earlier judgment was followed, distinguished or overruled.
- Source rows and court/year anchors are retained, and original article notes are unchanged.

## Instrument reconciliation

`scripts/reconcile_instruments.py` processes existing legal source notes and the checksum-verified structured legislative release recorded in `vault/Structured Law Sources/manifest.json`. Regulatory and case files are excluded from this pass.

Candidate identity keys use jurisdiction, instrument class, title year and normalized title. Amendment titles remain distinct; conflicting Act numbers disable automatic relationship resolution. Neither a shared identity key nor a matching provision label proves identical law or version. SHA-256 fingerprints of NFC/whitespace-normalized text distinguish actual normalized-text equality from number-only matches. Original source notes remain intact.

The reconciliation workflow publishes its manifest and JSONL evidence under `data/legal-graph/`, with Obsidian candidate notes and jurisdiction/relationship indexes under `vault/Legal Graph/`. The relationship types are statutory references, constitutional references, explicit amendment/repeal headings and catalogue repeal annotations. References that cannot be resolved uniquely are counted rather than guessed. Effective dates are not inferred.

## Regeneration

Run the **Legal instrument reconciliation** and **Constitutional relationship navigation** GitHub Actions workflows on main. Each runs self-tests first. Publication takes place only after the corresponding generation and endpoint/count checks pass.

Further review requires authoritative instruments, Gazette commencement notices, version histories and case reasoning. Binding-precedent and actual legal-effect relationships require separate evidence and review.
