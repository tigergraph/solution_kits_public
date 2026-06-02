# Implementation Notes

The evaluator is intentionally conservative. It uses explicit sample-tree routing, bounded traversal depth, and lookup-table reads rather than arbitrary expression evaluation. That keeps the policy deterministic and makes the trace easy to review.

Validation is also practical rather than exhaustive. The query checks the sample policy shape for missing outcomes, missing branches, missing default branches, empty non-default condition groups, and lookup conditions without lookup tables.
Duplicate-priority and broader reachability checks are intentionally deferred to follow-up work if the policy grows more complex.

The sample data is small by design so the policy can be understood quickly. New policy versions can be loaded as graph data while the metamodel remains unchanged.
