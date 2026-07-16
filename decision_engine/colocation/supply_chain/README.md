# Co-location: Decision Engine + Supply Chain (planned)

**Status:** scaffold / medium-term (Phase 4)

## Goal

Run decision policies in the **same graph** as operational supply-chain entities (materials, plants, inventory, lots) so planners can evaluate quality-hold / maintenance triage without leaving the domain graph.

## Approach

1. Install Decision Engine **library** global types once (`library/schema/decision_engine_core_schema.gsql`).
2. Create a **demo graph** (recommended name: `Supply_Chain_Decisions`) that references:
   - Decision* vertex/edge types
   - A subset of SCM types (Material, Plant, Inventory_Held, Supplier, …)
3. Load SCM sample/generated data + decision policy CSVs into that graph.
4. Install `evaluate_decision` / `trace_policy_graph` / `validate_policy_structure` / `list_available_models` with `FOR GRAPH Supply_Chain_Decisions`.
5. Optional context builder: given `material_id` / `plant_id` / `lot_id`, assemble `context_json` and call evaluate.

Do **not** mutate the stock `Supply_Chain_Management` kit schema in place; keep vanilla SCM installable independently.

## Next artifacts

- `create_colocated_graph.gsql`
- loading jobs for domain + policy
- context assembly query or middle-tier helper
- workstation “co-located demo” mode

Until these land, use standalone `Decision_Engine` for authoring and golden tests.
