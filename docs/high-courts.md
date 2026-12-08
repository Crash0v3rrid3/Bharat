# High Court indexing

The workflow scans the pinned overthelex/indian-court-decisions release across all three High Court splits (14,600,029 source rows). Each shard reads only its assigned Parquet row groups via HTTPS range reads. Only aggregate counts and constitutional citation candidates are written into Git; no names or full texts. The final job checks all 12 shards and split row counts before publishing. This is citation discovery, not judicial interpretation or legally verified case law. Private GitHub Actions runner usage may consume repository/account minutes.


Classification recovery uses the upstream [25-court code crosswalk](https://github.com/vanga/indian-high-court-judgments#court-codes), whitelisted court names and conservative leading-caption candidates. Conflicting or unknown labels remain Unknown. The sample gate and final coverage gate require at least 25% classification coverage before replacing the previous aggregate index. The completed rerun classified all 14,600,029 source records using documented court codes, with 25 court labels, zero unknown records and 2,060,652 constitutional citation candidates. Only aggregate counts are published.
