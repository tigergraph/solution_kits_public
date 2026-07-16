# Implementation Notes

## Evaluator (`evaluate_decision`)

The evaluator is a true interpreter of the metamodel. It walks live `HAS_BRANCH` / `GUARDED_BY` / `GROUP_CONTAINS` structure at runtime and evaluates `Condition` rows against a JSON context plus governed `LookupTable` / `LookupRow` data linked by `USES_LOOKUP`.

**Fail-closed:** On missing ACTIVE version, scope mismatch, missing required attributes, unsupported operators, ambiguous priorities, missing default branch, missing outcome, or max depth, the query returns `status=NO_DECISION` and `decision_code=NO_DECISION` with `findings` codes. It never invents a business outcome such as `MONITOR_AND_CONTINUE`.

**Generic attributes:** Operators resolve `context_json` keys using `Condition.attribute_name` / `lookup_key` via `JSONOBJECT` accessors (`getString` / `getInt` / `getBool`). No sample-specific attribute names are hard-coded in the walk.

**Generic lookups:** `LOOKUP_ALLOW` / `LOOKUP_DENY` follow `Condition -(USES_LOOKUP)-> LookupTable -(HAS_ROW)-> LookupRow` and match `lookup_key` + context value + `allowed` flag. Missing rows are informational (`LOOKUP_MISS`) and do not by themselves fail the whole evaluation; the branch simply does not fire.

**Scope-aware version selection:** ACTIVE versions in the effective window are filtered to those with at least one matching `PolicyScope` (`applies_to` / `region` / `criticality`, with wildcards `ANY` / `GLOBAL` / `*`). Highest `priority` wins.

**Audit:** Optional `write_audit` inserts `ExecutionAudit` and `AUDITED_BY` when a version was selected.

**Operators (v1):** `DEFAULT`, `BOOL_EQ`, `STRING_EQ`, `INT_EQ`, `RANGE_INT`, `LOOKUP_ALLOW`, `LOOKUP_DENY`.

See `docs/API_CONTRACT.md` for response shapes and finding codes.

## Validation (`validate_policy_structure`)

Checks include: missing/multiple roots, missing outcomes on terminals, nonterminals without branches or defaults, multiple defaults, duplicate non-default priorities, empty non-DEFAULT groups, LOOKUP conditions without `USES_LOOKUP`, and bounded BFS depth (cycle / too deep).

## Trace (`trace_policy_graph`)

Returns an authoring-friendly dump: nodes, structured branch rows (`from|to|id|label|priority|is_default`), guards, group members, conditions, lookups, rows, outcomes, and AttributeDefs.

## Sample policy

Manufacturing maintenance triage remains the golden CI sample. Attribute vocabulary is canonicalized to `applies_to`, `criticality`, etc. Scopes use `ANY` wildcards so demo contexts (including `criticality=LOW`) still match.

## Co-location & scale

Medium-term workstreams (not fully implemented in this pass):

- `colocation/supply_chain/` — Decision* types co-located with SCM domain entities
- `data_generator/` — large synthetic lookups, audits, and domain rows

## Workstation

`apps/decision_workstation/` provides FastAPI + React authoring shell (read / validate / evaluate). Mutations (Phase 3) use REST upserts against the same graph.
