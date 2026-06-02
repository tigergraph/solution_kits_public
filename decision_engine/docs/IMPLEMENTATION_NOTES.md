# Implementation Notes

The evaluator is a true interpreter of the metamodel. It walks the live HAS_BRANCH / GUARDED_BY / GROUP_CONTAINS structure at runtime, evaluating Condition rows (DEFAULT, BOOL_EQ, RANGE_INT, LOOKUP_DENY/ALLOW, and extensible STRING_EQ/INT_EQ) against a JSON context plus governed LookupTables. This keeps policies deterministic, fully explainable via the returned trace, and updatable by loading data only—no engine or app changes required.

Validation (`validate_policy_structure`) is practical rather than exhaustive. It checks for missing outcomes on terminals, nonterminals without branches or defaults, empty non-DEFAULT groups, and LOOKUP conditions without USES_LOOKUP targets. It now walks the full reachable tree (no hard-coded 5-level limit). Duplicate-priority and deeper reachability/cycle checks remain follow-ups for very large policy libraries.

The sample manufacturing policy is intentionally small and self-describing. The same metamodel and evaluator support any vertical; decision trees can be co-located in other graphs (Supply Chain, Customer 360, fraud, network, etc.) by first running the library schema and including the Decision* types.

New policy versions, scopes, conditions, or whole models are loaded as graph data while the metamodel and `evaluate_decision` query remain stable.
