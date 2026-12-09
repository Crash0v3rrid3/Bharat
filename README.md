# Bharat — legal knowledge vault

Open `vault/` as an Obsidian vault; start at [Home.md](vault/Home.md).

**[Legal Network](https://crash0v3rrid3.github.io/Bharat/legal-network/)** — searchable legal entities and typed source-evidence relationships, without navigation index nodes. [Obsidian graph guide](vault/Legal%20Network/Network%20Guide.md) · [Graph manifest](data/legal-network/manifest.json).

## Coverage snapshot — 2026-12-08

| Corpus | Imported / indexed | Important limitation |
|---|---:|---|
| Constitution | 506 article records, 12 schedules, 3 appendices, preamble | Source records, not independently verified operative text |
| Constitutional amendments | 106 register entries; 106 instrument source extractions (12 OCR-review); 326 operation candidates | All instruments extracted; no new full text committed; court register TLS unavailable |
| Semantic legal network | 17,105 initial named entities; 29,330 relationship combinations; zero index nodes | Generated projection; graph manifest tracks subsequent rebuilds; candidate evidence, not legal holdings |
| Constitutional relationship graph | 462 article notes; 27,373 evidence-typed edges | Editorial and court-source mentions, not verified legal holdings |
| Constitutional history | 153 reconstructed versions; chronology and 25 gap-bearing versions indexed; December 2020 edition extracted (256 pages) plus 2 existing dated editions | 13 distinct missing-wording placeholders; no operative-text verification |
| Primary statutory corpus | 10,458 source notes | May overlap with additional corpus |
| Additional legal corpus | 35,845 source notes | Includes rules, notifications, circulars and non-legislation |
| Strict provision pass | 441,249 candidate provisions in 23,062 documents | 23,241 documents without confident boundaries |
| Second navigation pass | 12,561 navigation candidates in 1,087 additional documents | 22,145 documents without confident headings according to second-pass manifest; distinct method and baseline, not a verified provision count |
| Third navigation pass | 909 additional navigation candidates in 102 documents | 22,043 remaining without confident navigation, including 11,282 targeted statutory documents requiring source review |
| Supreme Court | 50,053 source rows scanned; 29,828 reporter mentions; 5,205 uniquely metadata-resolved citation candidates | Source-row identity and precedent treatment require further verification |
| High Courts | 14,600,029 source rows scanned; 4,392,881 reporter mentions; 25 court labels | Metadata-resolution scan submitted; aggregate mentions, not verified cases or holdings |
| Structured legislation and regulations | 1,098,269 checksum-verified source rows; 22,264 instrument IDs; 3,935 match candidates | Catalogue and local import only; possible overlap |
| Instrument reconciliation graph | 19,003 identity candidate groups; 3,897 cross-corpus matches; 72,123 number-anchor matches; 9,875 relationship candidates | Six conflicting Act-number groups; zero equal normalized text fingerprints; no automatic legal equivalence |
| Regulatory reconciliation | 554,191 source rows; 12,152 source instrument IDs; 23,020 reference candidates; 1,579 commencement clauses | All 12 collections scanned; 76 instrument-match candidates, 21 ambiguous groups; no legal equivalence asserted |
| Structured tribunal archive | 813,168 matters across 15 source files | Year aggregates, not unique judgments or full text |
| NCLAT | 4,242 archive records | Catalogue only |
| Alternative statutory recovery | 469,280 structured rows scanned; 1,264 additional provision-navigation notes; 595 source-row-only notes | 8,945 of this review queue lack alternative navigation; 6 Act-number conflicts indexed for review |
| Provision text comparison | 72,123 anchor pairs reviewed; 478 additional notes with alternative navigation | 10,804 targeted notes still without alternative navigation; no legal equivalence established |
| Delegation and commencement | 3,899 delegated-authority candidates; 12,017 commencement clause candidates | Candidate evidence only; actual legal effects unresolved |
| Central Gazette | 55,474 PDF route candidates; 1,854 ID-to-note edges | 0/4 sampled PDF identities confirmed; not a complete archive |

## Navigation and verification

- [Judicial citation metadata resolution](vault/Judgments/Precedent%20Evidence/Citation%20Metadata%20Resolution.md) · [Metadata manifest](data/citation-resolution/manifest.json)

- [Alternative statutory recovery](vault/Legal%20Graph/Statutory%20Recovery/Index.md) · [Manifest](data/statutory-recovery/manifest.json)

- [Regulatory evidence](vault/Legal%20Graph/Regulatory%20Evidence/Index.md) · [Manifest](data/regulatory-evidence/manifest.json)

- [Amendment evidence](vault/Constitution/Instrument%20Evidence/Index.md) · [Manifest](data/amendment-evidence/manifest.json) · [Constitutional chronology and gaps](vault/Constitution/Reconstructed%20History/Chronology%20and%20gaps.md)
- [Provision review](vault/Legal%20Graph/Provision%20Review/Index.md) · [Manifest](data/provision-review/manifest.json) · [Gazette evidence](vault/Gazette/Source%20Evidence/Index.md) · [Manifest](data/gazette-evidence/manifest.json)

- [Instrument reconciliation graph](vault/Legal%20Graph/Index.md) · [Manifest](data/legal-graph/manifest.json) · [Graph architecture](docs/legal-graph.md)

- [Constitutional relationship graph](vault/Legal%20Graph/Constitutional%20Relationships/Index.md) · [Relationship manifest](data/constitutional-graph/manifest.json)

- [Structured law and tribunal catalogue](vault/Structured%20Law%20Sources/Index.md) · [Checksum-verified import manifest](vault/Structured%20Law%20Sources/manifest.json) · [Complete constitutional amendment source routes](vault/Constitution/Amendment%20Sources/Complete%20Source%20Routes.md)

- [Provision manifest](data/provision-manifest.json) · [Second-pass manifest](data/second-pass-manifest.json) · [Third-pass manifest](data/third-pass-manifest.json)
- [Amendment instrument sources](vault/Constitution/Amendment%20Sources/Index.md) · [PDF recovery](vault/Constitution/Amendment%20Sources/Recovery.md) · [High Court aggregates](vault/Judgments/High%20Courts/Index.md) · [Gazette catalogue](vault/Gazette/Central%20Catalogue/Index.md)
- [Sources](sources.md) · [Model](docs/model.md) · [Extension](docs/extension.md) · [Official sources](docs/official-sources.md)

Weekly upstream source monitoring is configured; this does not establish operative legal text or coverage completeness.

## Remaining work

See [partial-recovery status](docs/partial-recovery.md) and the individual manifests. Remaining legal verification includes OCR proofreading, historical wording gaps, statutory source reconciliation, Gazette PDF verification and tribunal/court text coverage. Candidates are not verified legal relationships.

This public research repository is neither exhaustive nor legally verified. Counts refer to source records, heuristic candidates or catalogue entries, not unique laws in force. Keep unreviewed court text, identifying case metadata and private artifacts outside the public repository. Review source terms, applicable restrictions and redaction before redistribution.
