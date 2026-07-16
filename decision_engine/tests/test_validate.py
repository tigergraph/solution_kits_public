"""validate_policy_structure tests (requires live TGCloud)."""

from __future__ import annotations


def test_golden_version_has_no_hard_findings(tg_conn, version_id):
    results = tg_conn.runInstalledQuery(
        "validate_policy_structure", {"version_id": version_id}
    )
    findings = []
    for block in results:
        if isinstance(block, dict) and "findings" in block:
            findings = block["findings"] or []
    # Golden sample should be structurally clean
    assert findings == [] or findings is None, findings
