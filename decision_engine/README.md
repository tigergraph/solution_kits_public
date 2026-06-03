# Decision Engine (TigerGraph Solution Kit)

A graph-native solution kit for modeling, versioning, evaluating, and governing deterministic decision trees and policies as data.

## Overview

The Decision Engine kit lets you represent decision logic (policies, rules, trees) as queryable, versioned, and auditable graph data inside TigerGraph. Instead of embedding rules in application code, Drools, or config files, you load your policy as vertices and edges: models, versions, decision nodes, condition groups, typed conditions, lookup tables, scopes, and outcomes.

Key benefits:
- **Decision logic as data**: The structure, branches, and reference data are first-class graph citizens you can inspect with `trace_policy_graph`, validate with `validate_policy_structure`, and query with standard GSQL.
- **Update without release cycles**: Change behavior by loading new CSV versions of the policy (new DecisionModelVersion + nodes/conditions). The engine (metamodel + evaluator query) stays stable—no app code changes, no redeploys.
- **Lives alongside your data**: Include the Decision Engine types (via the provided library schema) in any other graph (Supply Chain, Customer 360, Fraud, Network Infrastructure, etc.). Run decisions in the same context as your operational entities for richer, connected use cases.

This kit ships with a realistic manufacturing maintenance triage sample (the prior "decision tree maintenance" kit) but the metamodel and generic `evaluate_decision` evaluator work for any vertical.

## Why decision trees (and policies) belong in TigerGraph

Traditional rules engines hide logic in opaque code or proprietary config, making them slow to change, hard to explain, and expensive to maintain. TigerGraph turns the "tree of decisions" into connected data that lives with your business entities:

- Traversals are fast and parallel even for deep or wide trees.
- Versioning, scoping (by region, product, customer segment), lookup tables, and execution traces are all just edges and vertices.
- You get built-in explainability: the path taken, which conditions fired, and rejected alternatives are first-class outputs.
- Policy updates are data loads (or upserts via REST), not application releases.

This approach has been proven at scale: real Forbes top-20 enterprises use graph rules engines in TigerGraph for high-stakes decisions (drug suitability for a global healthcare payer; warranty coverage for a global technology company), achieving agility, auditability, and millions in savings.

See also:
- [Decision Trees in TigerGraph](https://www.tigergraph.com/blog/decision-trees-in-tigergraph/)
- [How Two Forbes Top 20 Businesses Transformed Their Core Rules Engines](https://www.tigergraph.com/blog/rulesengine/)

## Real-world verticals and examples

The sample policy is manufacturing maintenance triage for robotic cells (safety interlocks, supplier lot quarantine, severity-based parts, inventory, scheduling).

The same kit applies broadly:

- **Financial services / lending**: credit decisioning, loan origination routing, exception pricing, collections strategies. Scopes by product, credit tier, region, channel. Lookups for policy exceptions, blacklists, rate cards.
- **Insurance**: claims intake routing, fraud escalation, coverage determination, SIU referral. Trees over policy type, loss type, jurisdiction, prior claims.
- **Healthcare / life sciences**: prior authorization, clinical protocols, formulary routing, patient eligibility. Deterministic paths over diagnosis, procedure, member segment, network status.
- **Retail / e-commerce**: dynamic pricing, promotion eligibility, fraud review, return authorization. Context includes customer segment, cart attributes, device signals, inventory.
- **Manufacturing / supply chain** (sample): maintenance triage, quality hold/release, supplier lot quarantine, ATP exception handling, safety escalation.
- **Cybersecurity / IT ops**: alert triage, incident routing, access revocation, change risk scoring. Trees over asset criticality, blast radius, user context, threat intel lookups.
- **Telecom / utilities**: service qualification, credit/collections, outage prioritization, technician dispatch.

In each case you keep the Decision Engine metamodel; only the loaded policy data (nodes, conditions, lookups, scopes, outcomes) changes.

## Graph schema overview

The core types (provided as a library for reuse):

**Vertices**
- `DecisionModel`, `DecisionModelVersion` (versioning + effective dates + priority + status)
- `DecisionNode` (ROOT / DECISION / TERMINAL, with label, sequence)
- `ConditionGroup` (ALL for conjunctions, DEFAULT for fallbacks)
- `Condition` (typed: attribute_name + operator + expected/min/max/lookup_key)
- `AttributeDef` (governed context schema for conditions)
- `LookupTable` + `LookupRow` (governed reference data for LOOKUP_* conditions)
- `PolicyScope` (applies_to, region, criticality for version applicability)
- `Outcome` (decision_code, severity, message, next_action)
- `ExecutionAudit` (request, terminal, trace for governance)

**Edges**
- `HAS_VERSION`, `HAS_ROOT`, `HAS_BRANCH` (with branch_id, label, priority, is_default)
- `GUARDED_BY` (node -> ConditionGroup), `GROUP_CONTAINS`
- `USES_ATTRIBUTE`, `USES_LOOKUP`, `HAS_ROW`
- `APPLIES_TO_SCOPE`, `YIELDS`, `AUDITED_BY`

See `library/schema/decision_engine_core_schema.gsql` and `meta/schema.json`.

## How the generic evaluator works

`evaluate_decision(request_id, model_id, context_json, event_time)` does:

1. Select the highest-priority ACTIVE `DecisionModelVersion` whose effective window contains event_time (fallback to latest ACTIVE if no time match).
2. Compute matching `PolicyScope`s using the context (applies_to / region / criticality) with wildcard support (`ANY` / `GLOBAL` / `*` on scope fields). Scope matches are returned in the result for inspection but do not currently filter version selection; version selection is priority-and-status based only.
3. Start at the HAS_ROOT node and walk:
   - If TERMINAL, stop and YIELD its Outcome.
   - Otherwise, consider outgoing HAS_BRANCH children.
   - Each child is guarded by a ConditionGroup (via GUARDED_BY on the target node).
   - DEFAULT groups always qualify as fallback.
   - For ALL groups: every Condition in GROUP_CONTAINS must evaluate true.
   - Condition evaluation (data-driven):
     - DEFAULT → true
     - BOOL_EQ → context bool == expected_bool
     - RANGE_INT → min <= context int <= max
     - LOOKUP_DENY / LOOKUP_ALLOW → row exists in the linked LookupTable for the lookup_key value from context, with matching allowed flag
     - `STRING_EQ` / `INT_EQ` (stubs; extend the ACCUM block in `evaluate_decision.gsql` to add your attribute name and context value for each new operator)
   - Among non-default branches whose guard passes, take the highest priority; else the default branch on the edge.
4. Accumulate a human-readable trace (node labels + branch taken + conditions that fired).
5. On terminal: return decision_code / message / next_action from the Outcome, plus full trace and any rejected lookup notes.
6. Result shape is stable for easy integration and explainability.

The evaluator never interprets arbitrary expressions at runtime; the finite operator vocabulary keeps decisions deterministic and auditable.

(For the full flow, see the mermaid in the source plan or the GSQL in `queries/evaluate_decision.gsql`.)

## Setup instructions

Prerequisites (same as other kits):
- Running TigerGraph (Cloud or Enterprise).
- `gsql` client available and able to create graphs/queries.
- (For S3 sample data) outbound network from the TG server.

From inside the `decision_engine/` directory:

```bash
chmod +x setup.sh
chmod +x queries/install_queries.sh
./setup.sh
```

What it does:
1. `gsql library/schema/decision_engine_core_schema.gsql` — creates the global vertex/edge types (the "library").
2. `gsql schema/create_decision_engine_graph.gsql` — creates the `Decision_Engine` graph referencing those types.
3. `gsql loading_job/load_jobs.gsql` — loads the sample manufacturing policy from the public S3 bucket.
4. `bash queries/install_queries.sh` — installs the four queries and does `INSTALL QUERY ALL`.

After setup you can explore in GraphStudio or via GSQL shell / REST.

> **Graph name:** `Decision_Engine`

### Using the types alongside another solution kit

If you want decision trees inside, e.g., your Supply Chain graph:

```bash
gsql library/schema/decision_engine_core_schema.gsql
gsql -g Supply_Chain_Management -c "
  USE GRAPH Supply_Chain_Management;
  CREATE SCHEMA_CHANGE JOB add_decision FOR GRAPH Supply_Chain_Management {
    ADD VERTEX DecisionModel(...);  /* or just reference the globals */
    ... all 11 vertices + 12 edges (copy from library if needed) ...
  };
  RUN SCHEMA_CHANGE JOB add_decision;
"
```

Then load policy CSVs targeted at that graph (or use a loading job variant). Your decision trees now live next to BOMs, orders, and inventory.

## Included queries

- `list_available_models()` — active models, versions, scopes.
- `trace_policy_graph(version_id)` — full traversable structure for explainability (walks up to a configurable depth cap; default: 20 iterations).
- `validate_policy_structure(version_id)` — structural governance checks (missing outcomes/branches/defaults, empty non-default groups, orphan lookup refs). Walks up to a configurable depth cap (default: 20 iterations).
- `evaluate_decision(request_id, model_id, context_json, event_time)` — the generic engine. Returns decision + rich trace + outcome.

## Example RUN QUERY commands and expected business outcomes

```bash
RUN QUERY list_available_models()
RUN QUERY trace_policy_graph("maintenance_triage_policy_v1")
RUN QUERY validate_policy_structure("maintenance_triage_policy_v1")

RUN QUERY evaluate_decision("req_safety_001", "maintenance_triage_policy", "{\"applies_to\":\"AR-PAL-900\",\"fault_code\":\"F-ROBOT-STOP\",\"severity\":5,\"region\":\"MIDWEST\",\"warranty_state\":\"ACTIVE\",\"part_id\":\"encoder_a7\",\"supplier_lot\":\"lot_green_2026\",\"criticality\":\"HIGH\",\"safety_interlock_triggered\":true}", "2026-06-01 08:30:00")
RUN QUERY evaluate_decision("req_lot_001", "maintenance_triage_policy", "{\"applies_to\":\"AR-PAL-900\",\"fault_code\":\"F-VIBRATION\",\"severity\":4,\"region\":\"MIDWEST\",\"warranty_state\":\"ACTIVE\",\"part_id\":\"encoder_a7\",\"supplier_lot\":\"lot_red_2026\",\"criticality\":\"HIGH\",\"safety_interlock_triggered\":false}", "2026-06-01 08:31:00")
RUN QUERY evaluate_decision("req_part_001", "maintenance_triage_policy", "{\"applies_to\":\"AR-PAL-900\",\"fault_code\":\"F-MOTOR\",\"severity\":5,\"region\":\"MIDWEST\",\"warranty_state\":\"ACTIVE\",\"part_id\":\"servo_motor_x1\",\"supplier_lot\":\"lot_green_2026\",\"criticality\":\"HIGH\",\"safety_interlock_triggered\":false}", "2026-06-01 08:32:00")
RUN QUERY evaluate_decision("req_standard_001", "maintenance_triage_policy", "{\"applies_to\":\"AR-PAL-900\",\"fault_code\":\"F-ENCODER\",\"severity\":5,\"region\":\"MIDWEST\",\"warranty_state\":\"ACTIVE\",\"part_id\":\"encoder_a7\",\"supplier_lot\":\"lot_green_2026\",\"criticality\":\"HIGH\",\"safety_interlock_triggered\":false}", "2026-06-01 08:33:00")
RUN QUERY evaluate_decision("req_monitor_001", "maintenance_triage_policy", "{\"applies_to\":\"AR-PAL-900\",\"fault_code\":\"F-MINOR\",\"severity\":2,\"region\":\"MIDWEST\",\"warranty_state\":\"ACTIVE\",\"part_id\":\"encoder_a7\",\"supplier_lot\":\"lot_green_2026\",\"criticality\":\"LOW\",\"safety_interlock_triggered\":false}", "2026-06-01 08:34:00")
```

Expected outcomes (decision_code):

- req_safety_001 → DISPATCH_SAFETY_TECH
- req_lot_001 → QUARANTINE_SUPPLIER_LOT
- req_part_001 → EXPEDITE_REPLACEMENT_PART
- req_standard_001 → SCHEDULE_STANDARD_REPAIR
- req_monitor_001 → MONITOR_AND_CONTINUE

(The internal trace will be generic walk steps; the final decision/outcome matches the original sample.)

## Adapting the kit to your own policy / vertical

1. (Optional but powerful) Add the Decision Engine types to an existing graph by running the library schema first, then extending your CREATE GRAPH or a schema_change job with the 11 vertices + 12 edges.
2. Define your context attributes in `AttributeDef` CSVs (name, data_type, required, description). These are documentation + future validation hooks.
3. Model your policy:
   - One or more `DecisionModel` rows.
   - `DecisionModelVersion` rows (status ACTIVE, effective windows, priority).
   - `DecisionNode` tree (start with a ROOT, use DECISION nodes, end in TERMINAL nodes). sequence for ordering.
   - `ConditionGroup` rows (DEFAULT or ALL).
   - `Condition` rows with operator + values (use LOOKUP_* + linked tables for complex reference data).
   - Linkage CSVs: has_versions, has_roots, has_branches (important: priority + is_default), guarded_by, group_contains, uses_*, yields, applies_to_scopes (use your applies_to / region / criticality values), has_rows, audited_by (optional).
   - `LookupTable` + `LookupRow` for any LOOKUP conditions.
   - `Outcome` rows for every terminal; `PolicyScope` rows for version targeting.
4. Load the CSVs (use or adapt `loading_job/load_jobs.gsql`, or REST/parallel loading).
5. Call `evaluate_decision` with a context_json whose keys match your Condition.attribute_name / lookup_key values + scope dimensions. Receive the decision + full explainability trace.

No changes to the engine or application code are required to evolve the policy. Add versions, scopes, or whole new models by loading data.

## Using alongside other solution kits

Decision trees are a cross-cutting concern. Examples:
- Add a maintenance policy to the Supply Chain Management graph so planners see "this part is on quality hold per current policy" while exploring BOMs.
- Add offer/credit decisioning inside Customer 360 so engagement queries can also surface the next-best-action from the live policy.
- Add fraud escalation rules inside any of the financial_crime graphs; the same party/connected-component data powers both detection and the policy outcome.

Because the types are in the library, you pay the schema cost once and can evolve policies independently of the surrounding domain model.

## Validation and governance

`validate_policy_structure(version_id)` catches:
- Terminal nodes without a YIELDS Outcome
- Non-terminal nodes with no outgoing HAS_BRANCH
- Non-terminal nodes without a default branch
- Non-DEFAULT ConditionGroups that are empty
- LOOKUP_ALLOW/LOOKUP_DENY conditions without a USES_LOOKUP edge to a table

Run it after loading or before promoting a version. Broader checks (duplicate priorities, full reachability, cycle detection) can be added as the policy corpus grows.

Execution traces can be captured by loading `ExecutionAudit` rows (or by extending the evaluator to INSERT ... SELECT into audits).

## Reset instructions

From inside the kit directory:

```bash
gsql reset/reset.gsql
```

This drops the local graph, queries, loading job, and data source. Global types from the library remain (so other graphs using them are unaffected). To fully remove globals (rare), drop them explicitly after ensuring no dependent graphs.

## Limitations and next steps

- Finite, deterministic operators only (no arbitrary expression eval at runtime). This is intentional for auditability.
- Bounded walk depth (20). Increase in the query if your policies are deeper.
- No cycles in the decision graph (validation assumes trees/DAGs).
- Lookup and scope matching use exact + simple wildcards. Extend as needed.
- The evaluator does not yet auto-insert ExecutionAudit rows (you can load them or add DML).

Next steps commonly requested:
- Additional operators (IN lists, date ranges, regex, etc.) while staying declarative.
- Policy authoring UI / import from decision tables or PMML.
- In-graph tree learning / optimization against historical outcomes.
- Pre-built Insights dashboards for policy simulation and audit.
- Multi-language outcome messages or localization via lookup tables.

Contributions and extensions are welcome—change the policy data, not the engine.

## Metadata

See `meta/meta.yml`, `meta/schema.json`, `meta/style.json` for integration with TigerGraph Cloud / Savanna solution catalog and GraphStudio.

---

This kit turns "we need to change the rules" from a multi-week dev project into a data load and a one-line query call, while keeping every decision explainable and every version governed—exactly where your connected data already lives.