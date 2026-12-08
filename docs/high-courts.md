# High Court indexing

The workflow scans the pinned overthelex/indian-court-decisions release across all three High Court splits (14,600,029 source rows). Each shard reads only its assigned Parquet row groups via HTTPS range reads. Only aggregate counts and constitutional citation candidates are written into Git; no names or full texts. The final job checks all 12 shards and split row counts before publishing. This is citation discovery, not judicial interpretation or legally verified case law. Private GitHub Actions runner usage may consume repository/account minutes.
