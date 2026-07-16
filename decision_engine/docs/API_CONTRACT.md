# Decision Engine API Contract

Version: `1.0.0`  
Status: freeze point for engine + workstation development

This document defines the stable request/response shapes shared by GSQL queries, the middle tier, and the policy authoring UI.

## Principles

1. **Fail closed** — never invent a business decision when the engine cannot safely produce one.
2. **Data-driven** — policy changes are graph data only; the evaluator is vertical-agnostic.
3. **Explainable** — every OK result includes a path; every NO_DECISION result includes machine-readable findings.
4. **API-first authoring** — the UI never embeds GSQL; it calls the middle tier only.

---

## Evaluate

### Request

| Field | Type | Required | Description |
|---|---|---|---|
| `request_id` | string | yes | Caller correlation id (also used in audits) |
| `model_id` | string | yes | `DecisionModel.model_id` |
| `context` | object | yes | Attribute map; keys match `AttributeDef.name` / condition `attribute_name` / `lookup_key` |
| `event_time` | string (datetime) | yes | Evaluation time for version windows and lookup validity |
| `write_audit` | bool | no | Default `false`. When `true`, persist `ExecutionAudit` (+ `AUDITED_BY` when version known) |

**Middle-tier JSON example**

```json
{
  "request_id": "req_safety_001",
  "model_id": "maintenance_triage_policy",
  "context": {
    "applies_to": "AR-PAL-900",
    "fault_code": "F-ROBOT-STOP",
    "severity": 5,
    "region": "MIDWEST",
    "warranty_state": "ACTIVE",
    "part_id": "encoder_a7",
    "supplier_lot": "lot_green_2026",
    "criticality": "HIGH",
    "safety_interlock_triggered": true
  },
  "event_time": "2026-06-01 08:30:00",
  "write_audit": false
}
```

**GSQL query parameters** (installed query `evaluate_decision`)

| Param | Type | Notes |
|---|---|---|
| `request_id` | STRING | |
| `model_id` | STRING | |
| `context_json` | STRING | Serialized JSON object (same as `context` above) |
| `event_time` | DATETIME | |
| `write_audit` | BOOL | default false |

### Response

| Field | Type | Description |
|---|---|---|
| `status` | `"OK"` \| `"NO_DECISION"` | Top-level result |
| `decision_code` | string | Business code, or `NO_DECISION` when status is fail-closed |
| `message` | string | Human-readable summary |
| `next_action` | string | Operational next step (empty on fail-closed) |
| `severity` | string | Outcome severity when OK; empty otherwise |
| `terminal_node_id` | string | Terminal node id when reached |
| `version_id` | string | Selected `DecisionModelVersion` id when known |
| `path` | array of steps | Ordered walk steps (see below) |
| `fired_conditions` | string[] | Condition ids that evaluated true on taken branches |
| `findings` | array | Structured fail/warn codes (see Finding codes) |
| `trace` | string[] | Human-readable narrative lines (superset of path) |
| `outcome` | object \| null | Full outcome fields when OK |
| `version_info` | object \| null | Selected version projection |
| `active_scopes` | array | Scopes that matched for the selected version |
| `root_node` | object \| null | Root node projection |

**Path step**

| Field | Type |
|---|---|
| `node_id` | string |
| `node_label` | string |
| `branch_id` | string (empty at root/terminal stop) |
| `branch_label` | string |
| `priority` | int |
| `is_default` | bool |

**OK example (abbreviated)**

```json
{
  "status": "OK",
  "decision_code": "DISPATCH_SAFETY_TECH",
  "message": "Dispatch safety-certified technician to inspect the cell",
  "next_action": "Create a safety ticket and isolate the cell",
  "severity": "HIGH",
  "terminal_node_id": "n_dispatch_safety",
  "version_id": "maintenance_triage_policy_v1",
  "path": [
    {"node_id": "n_fault_reported", "node_label": "Fault reported", "branch_id": "", "branch_label": "", "priority": 0, "is_default": false},
    {"node_id": "n_dispatch_safety", "node_label": "Dispatch safety-certified technician", "branch_id": "b_safety_interlock_true", "branch_label": "Safety interlock triggered", "priority": 1, "is_default": false}
  ],
  "fired_conditions": ["c_safety_interlock_true"],
  "findings": [],
  "trace": ["Selected version maintenance_triage_policy_v1", "..."]
}
```

**NO_DECISION example**

```json
{
  "status": "NO_DECISION",
  "decision_code": "NO_DECISION",
  "message": "No decision: no ACTIVE version matched model and scope",
  "next_action": "",
  "severity": "",
  "terminal_node_id": "",
  "version_id": "",
  "path": [],
  "fired_conditions": [],
  "findings": [
    {"code": "NO_SCOPE_MATCH", "detail": "ACTIVE versions exist but none matched applies_to/region/criticality"}
  ],
  "trace": ["No scoped ACTIVE version for model_id=..."]
}
```

### Finding codes

| Code | When |
|---|---|
| `INVALID_CONTEXT_JSON` | `context_json` is not a JSON object |
| `NO_ACTIVE_VERSION` | No ACTIVE version in effective window for `model_id` |
| `NO_SCOPE_MATCH` | ACTIVE version(s) exist but none have a matching `PolicyScope` |
| `MISSING_REQUIRED_ATTRIBUTE` | Required `AttributeDef` key absent from context |
| `NO_ROOT` | Selected version has no `HAS_ROOT` |
| `LOOKUP_MISS` | Informational: LOOKUP_* saw no matching row (branch does not fire) |
| `UNSUPPORTED_OPERATOR` | Condition uses an operator not implemented in v1 |
| `NO_QUALIFYING_BRANCH` | No satisfied non-default branch and no default branch |
| `AMBIGUOUS_BRANCH_PRIORITY` | Two+ satisfied non-default branches share the same max priority |
| `NO_OUTCOME` | Terminal node has no `YIELDS` outcome |
| `MAX_DEPTH` | Walk exceeded configured max depth |
| `INTERNAL_ERROR` | Unexpected engine state |

### Version selection rules

1. Candidates: `DecisionModel` → `HAS_VERSION` → `DecisionModelVersion` with `status == "ACTIVE"` and `effective_from <= event_time < effective_to` (implemented as `effective_to > event_time`).
2. Scope filter: version must have ≥1 `APPLIES_TO_SCOPE` → `PolicyScope` matching context dimensions:
   - `applies_to`, `region`, `criticality` from context (missing dimension treated as empty string)
   - Scope value matches if equal to context **or** scope value ∈ {`ANY`, `GLOBAL`, `*`} (for applies_to/region/criticality as documented in sample)
3. Among remaining, pick highest `DecisionModelVersion.priority` (deterministic tie-break by `version_id` ascending if needed).
4. Empty after (1) → `NO_ACTIVE_VERSION`. Empty after (2) → `NO_SCOPE_MATCH`.

### Operator vocabulary (v1)

| Operator | Semantics |
|---|---|
| `DEFAULT` | Always true (used with DEFAULT groups / documentation) |
| `BOOL_EQ` | `context[attribute_name]` bool == `expected_bool` |
| `STRING_EQ` | string equality vs `expected_string` |
| `INT_EQ` | int equality vs `min_int` (expected int stored in `min_int`) |
| `RANGE_INT` | `min_int <= context[attribute_name] <= max_int` |
| `LOOKUP_DENY` | Row exists on linked table: key=`lookup_key`, value=context[lookup_key], `allowed == false` |
| `LOOKUP_ALLOW` | Same with `allowed == true` |

Unsupported operators produce `UNSUPPORTED_OPERATOR` and do not count as true.

### Condition groups

| `group_type` | Semantics |
|---|---|
| `ALL` | Conjunction: every contained condition must be true |
| `DEFAULT` | Used for documentation of default paths; branch defaulting is driven by `HAS_BRANCH.is_default` |

`ANY` (OR) groups are deferred.

### Branch selection

1. Evaluate non-default outgoing `HAS_BRANCH` children via `GUARDED_BY` → `ConditionGroup` (`ALL`).
2. Among satisfied, take unique highest `priority`. Collision → `AMBIGUOUS_BRANCH_PRIORITY` / `NO_DECISION`.
3. Else take the unique `is_default == true` branch. None → `NO_QUALIFYING_BRANCH`.

---

## List models

**Query:** `list_available_models()`

**Response projections**

- `active_models`: `model_id`, `name`, `domain`, `owner`
- `active_versions`: `model_id`, `version_id`, `version_label`, `status`, `effective_from`, `effective_to`, `priority`
- `active_scopes`: `scope_id`, `applies_to`, `region`, `criticality`, `priority`

Middle tier: `GET /api/models`

---

## Trace policy graph (authoring tree)

**Query:** `trace_policy_graph(version_id)`

**Response**

| Collection | Fields |
|---|---|
| `version` | version_id, model_id, version_label, status, priority |
| `nodes` | node_id, node_type, label, description, sequence |
| `branches` | from_id, to_id, branch_id, branch_label, priority, is_default (edge attrs + endpoints) |
| `condition_groups` | group_id, group_type, description |
| `guards` | node_id → group_id (`GUARDED_BY`) |
| `group_members` | group_id → condition_id |
| `conditions` | full condition attributes |
| `lookups` / `rows` | lookup tables and rows reachable from conditions |
| `outcomes` | outcomes yielded by nodes |
| `attributes` | AttributeDef vertices (for form builders) |

Middle tier: `GET /api/versions/{version_id}/tree`

---

## Validate policy structure

**Query:** `validate_policy_structure(version_id)`

**Finding-style strings / structured checks**

| Check | Severity |
|---|---|
| Missing root | error |
| Multiple roots | error |
| Terminal without YIELDS | error |
| Nonterminal without HAS_BRANCH | error |
| Nonterminal without default branch | error |
| Multiple default branches on same parent | error |
| Duplicate non-default priorities on same parent | error |
| Empty non-DEFAULT condition group | error |
| LOOKUP_* without USES_LOOKUP | error |
| Cycle detected (bounded walk) | error |
| Unreachable nodes from root (among version-linked nodes if detectable) | warning |

Middle tier: `POST /api/versions/{version_id}/validate`  
Response: `{ "findings": string[], "error_count": int, "warning_count": int, ...projections }`

---

## Mutations (authoring)

Middle tier owns TG upserts/deletes. Integrity rules:

- One ROOT per version (enforced on write / promote)
- Promote blocked if validate has errors (override flag optional)
- Status enum: `DRAFT` | `ACTIVE` | `DEPRECATED` | `RETIRED`

| Operation | Method (planned) |
|---|---|
| Create/update model | `POST /api/models` |
| Create version (optional copy-from) | `POST /api/models/{id}/versions` |
| Promote / deprecate version | `POST /api/versions/{id}/promote` |
| CRUD node | `POST/PATCH/DELETE /api/versions/{id}/nodes...` |
| CRUD branch | `POST/PATCH/DELETE .../branches` |
| CRUD condition group / condition / links | `.../conditions` |
| CRUD outcome / yields | `.../outcomes` |
| CRUD lookup table / rows | `.../lookups` |
| CRUD attribute defs | `.../attributes` |
| CRUD scopes | `.../scopes` |
| Import / export policy pack | `POST/GET .../export` |

Phase 1B implements **read + evaluate + validate**. Full mutations land in Phase 3.

---

## Middle-tier routes (Phase 1B+)

| Method | Path | Backing |
|---|---|---|
| GET | `/health` | process health |
| GET | `/api/config` | graph name (no secrets) |
| GET | `/api/models` | `list_available_models` |
| GET | `/api/versions/{version_id}/tree` | `trace_policy_graph` |
| POST | `/api/versions/{version_id}/validate` | `validate_policy_structure` |
| POST | `/api/evaluate` | `evaluate_decision` |

---

## Error HTTP mapping

| Situation | HTTP |
|---|---|
| TG unreachable / auth failure | 502 / 401 |
| Unknown version_id for tree/validate | 404 when detectable |
| Evaluate completed with NO_DECISION | **200** with `status=NO_DECISION` (not an HTTP error) |
| Invalid body | 422 |
