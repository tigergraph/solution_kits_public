# Decision Tree Maintenance Triage

## Overview

Decision Tree Maintenance Triage is a graph-native solution kit for deterministic manufacturing maintenance triage. It models the policy as connected graph data so users can inspect versions, scopes, branches, condition groups, lookup rows, and outcomes instead of hunting through application code or rule-engine configuration.

## Why decision trees belong in TigerGraph

Traditional decision logic is often hidden in application code or rule-engine configuration. TigerGraph is a good fit because the decision path, business reference data, versioning, and explainability trace are all connected data. The first draft intentionally avoids arbitrary dynamic expression evaluation and instead uses a finite condition vocabulary so decisions remain deterministic and auditable.

## Manufacturing scenario: Atlas Industrial Robotics

Atlas Industrial Robotics uses this kit to triage robotic palletizing-cell faults. The sample policy handles safety-interlock escalation, supplier-lot quarantine, severity triage, inventory availability, standard scheduling, and monitoring. Policy data can be changed by loading new graph data while the metamodel remains stable, which makes it easy to revise rules without rewriting the decision engine.

## Graph schema overview

The graph centers on `DecisionModel` and `DecisionModelVersion`, which identify the active policy and its applicable scopes. `DecisionNode` captures the policy tree, while `ConditionGroup` and `Condition` hold the finite branch logic. `AttributeDef`, `LookupTable`, and `LookupRow` provide governed reference data for runtime evaluation. `Outcome` stores the business result for a terminal node, and `ExecutionAudit` records execution traces for review and governance.

## Sample data overview

The sample data includes one policy model, one active version, a small decision tree, and lookup tables for part availability, supplier lot watchlists, regional coverage, and warranty entitlement. The data is intentionally small and readable so it is easy to understand how each branch is selected and how the explainability trace is assembled.

## Setup instructions

Make the shell scripts executable and run the setup script:

```bash
chmod +x setup.sh
chmod +x queries/install_queries.sh
./setup.sh
```

## Included queries

`list_available_models()` shows active models, versions, and scopes. `trace_policy_graph(version_id)` prints the decision structure for explainability and governance. `validate_policy_structure(version_id)` checks the loaded policy for practical structural issues. `evaluate_maintenance_policy(...)` executes the sample policy against runtime fault context and returns the maintenance action plus trace.

## Example RUN QUERY commands and expected business outcomes

```bash
RUN QUERY list_available_models()
RUN QUERY trace_policy_graph("maintenance_triage_policy_v1")
RUN QUERY validate_policy_structure("maintenance_triage_policy_v1")
RUN QUERY evaluate_maintenance_policy("req_safety_001", "maintenance_triage_policy", "AR-PAL-900", "F-ROBOT-STOP", 5, "MIDWEST", "ACTIVE", "encoder_a7", "lot_green_2026", "HIGH", true, "2026-06-01 08:30:00", "{}")
RUN QUERY evaluate_maintenance_policy("req_lot_001", "maintenance_triage_policy", "AR-PAL-900", "F-VIBRATION", 4, "MIDWEST", "ACTIVE", "encoder_a7", "lot_red_2026", "HIGH", false, "2026-06-01 08:31:00", "{}")
RUN QUERY evaluate_maintenance_policy("req_part_001", "maintenance_triage_policy", "AR-PAL-900", "F-MOTOR", 5, "MIDWEST", "ACTIVE", "servo_motor_x1", "lot_green_2026", "HIGH", false, "2026-06-01 08:32:00", "{}")
RUN QUERY evaluate_maintenance_policy("req_standard_001", "maintenance_triage_policy", "AR-PAL-900", "F-ENCODER", 5, "MIDWEST", "ACTIVE", "encoder_a7", "lot_green_2026", "HIGH", false, "2026-06-01 08:33:00", "{}")
RUN QUERY evaluate_maintenance_policy("req_monitor_001", "maintenance_triage_policy", "AR-PAL-900", "F-MINOR", 2, "MIDWEST", "ACTIVE", "encoder_a7", "lot_green_2026", "LOW", false, "2026-06-01 08:34:00", "{}")
```

Expected outcomes:

- `req_safety_001 -> DISPATCH_SAFETY_TECH`
- `req_lot_001 -> QUARANTINE_SUPPLIER_LOT`
- `req_part_001 -> EXPEDITE_REPLACEMENT_PART`
- `req_standard_001 -> SCHEDULE_STANDARD_REPAIR`
- `req_monitor_001 -> MONITOR_AND_CONTINUE`

## How to adapt the kit to your own policy

Replace the sample model, version, nodes, condition groups, and lookup data with your own policy data while keeping the metamodel stable. You can add more versions, more scopes, or additional lookup tables without changing the high-level structure. Start by loading new CSVs that preserve the same vertex and edge types, then update the query logic to reflect the branches you want to enforce.

## Validation and governance

The validation query checks for practical governance issues such as terminal nodes without outcomes, missing branches, missing default branches, empty condition groups, and conditions that reference lookup tables without lookup edges. That gives policy owners a quick structural review before the decision tree is used in production.
The validator intentionally keeps to feasible checks in this first draft. Duplicate-priority and broader reachability checks are left as follow-ups so the query stays compact and compatible across TigerGraph versions.

## Reset instructions

```bash
gsql reset/reset.gsql
```

## Limitations and next steps

The first draft intentionally uses a finite operator set and bounded traversal depth so the policy stays deterministic and easy to audit. The evaluator follows the sample policy tree explicitly rather than interpreting arbitrary expressions at runtime. Next steps typically include expanding the sample data, adding more policy versions and scopes, and broadening the validation checks as the policy library grows.
