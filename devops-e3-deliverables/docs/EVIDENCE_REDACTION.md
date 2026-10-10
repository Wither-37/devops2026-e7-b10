# E3 evidence redaction record

Processed on 2026-10-20 with explicit user authorization for the three affected shared branches.
The user confirmed the four credential-looking environment values were synthetic test data.
No provider API was called. Only those four values in the make database log were replaced by <REDACTED_TEST_VALUE>; command structure, exit codes, outputs, source snapshots, and the independent C0/C1/C2 Git bundle are retained.

This log is a redacted derivative, not an unchanged raw original. Matching checksum entries were updated for this derivative. The original shared history and original checksums were retained in a separate local Git bundle before processing; that bundle is not committed.

Original Git blob: 920920f741e4540f972311b5fee3fe016374545c

Original log SHA-256: d5ca77883e837f11aea2e2b996e8e6c63a34d686c34545833db0e563fa7cb108

Redacted log SHA-256: deeef544da7fe9301fde7690a978af968fad8673093ca81fbec6367b7fc94184

Fields: DASHSCOPE_API_KEY, DEEPSEEK_API_KEY, OSS_ACCESS_KEY_SECRET, TAVILY_API_KEY.

The whole-delivery FILES.sha256.json was rebuilt from files actually present in this Git tree; pre-existing references to absent files were removed. Absent original entries: ["AI_USAGE.md", "docs/CONTRIBUTIONS.md", "docs/ZENGYY_TASKS.md"].
