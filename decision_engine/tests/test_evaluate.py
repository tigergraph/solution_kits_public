"""Golden + fail-closed evaluate_decision tests (requires live TGCloud)."""

from __future__ import annotations

import pytest

from conftest import first_scalar, run_evaluate

EVENT_TIME = "2026-06-01 08:30:00"
BASE = {
    "applies_to": "AR-PAL-900",
    "fault_code": "F-ROBOT-STOP",
    "severity": 5,
    "region": "MIDWEST",
    "warranty_state": "ACTIVE",
    "part_id": "encoder_a7",
    "supplier_lot": "lot_green_2026",
    "criticality": "HIGH",
    "safety_interlock_triggered": False,
}


@pytest.mark.parametrize(
    "request_id,ctx_overlay,expected_code",
    [
        (
            "req_safety_001",
            {"safety_interlock_triggered": True, "fault_code": "F-ROBOT-STOP"},
            "DISPATCH_SAFETY_TECH",
        ),
        (
            "req_lot_001",
            {
                "safety_interlock_triggered": False,
                "fault_code": "F-VIBRATION",
                "severity": 4,
                "supplier_lot": "lot_red_2026",
            },
            "QUARANTINE_SUPPLIER_LOT",
        ),
        (
            "req_part_001",
            {
                "safety_interlock_triggered": False,
                "fault_code": "F-MOTOR",
                "part_id": "servo_motor_x1",
                "supplier_lot": "lot_green_2026",
            },
            "EXPEDITE_REPLACEMENT_PART",
        ),
        (
            "req_standard_001",
            {
                "safety_interlock_triggered": False,
                "fault_code": "F-ENCODER",
                "part_id": "encoder_a7",
                "supplier_lot": "lot_green_2026",
            },
            "SCHEDULE_STANDARD_REPAIR",
        ),
        (
            "req_monitor_001",
            {
                "safety_interlock_triggered": False,
                "fault_code": "F-MINOR",
                "severity": 2,
                "criticality": "LOW",
            },
            "MONITOR_AND_CONTINUE",
        ),
    ],
)
def test_golden_paths(tg_conn, model_id, request_id, ctx_overlay, expected_code):
    ctx = {**BASE, **ctx_overlay}
    results = run_evaluate(tg_conn, request_id, model_id, ctx, EVENT_TIME)
    status = first_scalar(results, "status")
    code = first_scalar(results, "decision_code")
    assert status == "OK", results
    assert code == expected_code, results


def test_unknown_model_fail_closed(tg_conn):
    results = run_evaluate(
        tg_conn, "req_bad_model", "does_not_exist", BASE, EVENT_TIME
    )
    assert first_scalar(results, "status") == "NO_DECISION"
    assert first_scalar(results, "decision_code") == "NO_DECISION"
    findings = first_scalar(results, "findings") or []
    assert any("NO_ACTIVE_VERSION" in str(f) for f in findings), findings


def test_missing_required_attribute_fail_closed(tg_conn, model_id):
    ctx = {k: v for k, v in BASE.items() if k != "severity"}
    results = run_evaluate(tg_conn, "req_missing_sev", model_id, ctx, EVENT_TIME)
    assert first_scalar(results, "status") == "NO_DECISION"
    findings = first_scalar(results, "findings") or []
    assert any("MISSING_REQUIRED_ATTRIBUTE" in str(f) for f in findings), findings
