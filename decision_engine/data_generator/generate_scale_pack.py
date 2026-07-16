#!/usr/bin/env python3
"""
Synthetic scale pack for Decision Engine demos (Phase 5).

Generates large LookupRow sets and optional ExecutionAudit CSVs without
requiring external public datasets. Policy tree CSVs remain the golden sample
unless --emit-policy is passed (copies kit data/).

Usage:
  python generate_scale_pack.py --size M --out ./out_scale
  python generate_scale_pack.py --size L --out ./out_scale --audits 100000
"""

from __future__ import annotations

import argparse
import csv
import random
import shutil
from pathlib import Path

KIT_DATA = Path(__file__).resolve().parents[1] / "data"

SIZES = {
    "S": {"lots": 1_000, "parts": 500, "audits": 1_000},
    "M": {"lots": 20_000, "parts": 5_000, "audits": 50_000},
    "L": {"lots": 200_000, "parts": 50_000, "audits": 200_000},
}


def write_lookup_rows(path: Path, lots: int, parts: int, seed: int) -> None:
    rng = random.Random(seed)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
        w.writerow(
            [
                "lookup_row_id",
                "lookup_key",
                "lookup_value",
                "allowed",
                "score",
                "description",
            ]
        )
        # Preserve golden rows first
        w.writerow(
            ["lot_red_2026", "supplier_lot", "lot_red_2026", "FALSE", 100, "Red lot blocked"]
        )
        w.writerow(
            ["lot_green_2026", "supplier_lot", "lot_green_2026", "TRUE", 0, "Green lot cleared"]
        )
        w.writerow(
            [
                "inv_servo_motor_x1",
                "part_id",
                "servo_motor_x1",
                "FALSE",
                0,
                "Servo motor unavailable",
            ]
        )
        w.writerow(
            ["inv_encoder_a7", "part_id", "encoder_a7", "TRUE", 10, "Encoder available"]
        )
        w.writerow(
            [
                "inv_power_supply_p2",
                "part_id",
                "power_supply_p2",
                "TRUE",
                8,
                "Power supply available",
            ]
        )

        for i in range(lots):
            lot = f"lot_syn_{i:06d}"
            allowed = rng.random() > 0.08
            w.writerow(
                [
                    f"syn_lot_{i:06d}",
                    "supplier_lot",
                    lot,
                    "TRUE" if allowed else "FALSE",
                    0 if allowed else rng.randint(50, 100),
                    "synthetic lot",
                ]
            )

        for i in range(parts):
            part = f"part_syn_{i:06d}"
            allowed = rng.random() > 0.15
            w.writerow(
                [
                    f"syn_part_{i:06d}",
                    "part_id",
                    part,
                    "TRUE" if allowed else "FALSE",
                    rng.randint(0, 10),
                    "synthetic part availability",
                ]
            )


def write_audits(path: Path, n: int, seed: int) -> None:
    rng = random.Random(seed + 1)
    codes = [
        "DISPATCH_SAFETY_TECH",
        "QUARANTINE_SUPPLIER_LOT",
        "EXPEDITE_REPLACEMENT_PART",
        "SCHEDULE_STANDARD_REPAIR",
        "MONITOR_AND_CONTINUE",
        "NO_DECISION",
    ]
    terminals = [
        "n_dispatch_safety",
        "n_quarantine_lot",
        "n_expedite_part",
        "n_schedule_repair",
        "n_monitor",
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
        w.writerow(
            [
                "audit_id",
                "request_id",
                "decision_code",
                "terminal_node_id",
                "created_at",
                "trace",
            ]
        )
        for i in range(n):
            idx = rng.randrange(len(codes))
            w.writerow(
                [
                    f"audit_syn_{i:08d}",
                    f"req_syn_{i:08d}",
                    codes[idx],
                    terminals[idx],
                    f"2026-06-{(i % 28) + 1:02d} {(i % 24):02d}:{(i % 60):02d}:00",
                    f"synthetic trace step count={rng.randint(2, 8)}",
                ]
            )


def write_has_rows(path: Path, lots: int, parts: int) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["from_id", "to_id"])
        for golden in [
            ("inventory_availability", "inv_servo_motor_x1"),
            ("inventory_availability", "inv_encoder_a7"),
            ("inventory_availability", "inv_power_supply_p2"),
            ("supplier_lot_watchlist", "lot_red_2026"),
            ("supplier_lot_watchlist", "lot_green_2026"),
        ]:
            w.writerow(list(golden))
        for i in range(lots):
            w.writerow(["supplier_lot_watchlist", f"syn_lot_{i:06d}"])
        for i in range(parts):
            w.writerow(["inventory_availability", f"syn_part_{i:06d}"])


def write_audited_by(path: Path, n: int) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["from_id", "to_id"])
        for i in range(n):
            w.writerow(["maintenance_triage_policy_v1", f"audit_syn_{i:08d}"])


def main() -> None:
    p = argparse.ArgumentParser(description="Generate Decision Engine scale pack CSVs")
    p.add_argument("--size", choices=sorted(SIZES), default="S")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--audits", type=int, default=None, help="Override audit count")
    p.add_argument(
        "--emit-policy",
        action="store_true",
        help="Copy golden policy CSVs from kit data/ into out/",
    )
    args = p.parse_args()
    cfg = SIZES[args.size]
    audits = args.audits if args.audits is not None else cfg["audits"]

    out: Path = args.out
    out.mkdir(parents=True, exist_ok=True)

    if args.emit_policy:
        for f in KIT_DATA.glob("*.csv"):
            shutil.copy2(f, out / f.name)

    write_lookup_rows(out / "lookup_rows.csv", cfg["lots"], cfg["parts"], args.seed)
    write_has_rows(out / "has_rows.csv", cfg["lots"], cfg["parts"])
    write_audits(out / "execution_audits.csv", audits, args.seed)
    write_audited_by(out / "audited_by.csv", audits)

    print(
        f"Wrote scale pack size={args.size} lots={cfg['lots']} parts={cfg['parts']} "
        f"audits={audits} -> {out}"
    )


if __name__ == "__main__":
    main()
