#!/bin/bash

set -euo pipefail

GRAPH_NAME="Decision_Engine_Manufacturing"
QUERY_DIR="./queries"

for file in \
  "$QUERY_DIR/list_available_models.gsql" \
  "$QUERY_DIR/trace_policy_graph.gsql" \
  "$QUERY_DIR/validate_policy_structure.gsql" \
  "$QUERY_DIR/evaluate_maintenance_policy.gsql"
do
  echo "Running $file..."
  gsql -g "$GRAPH_NAME" "$file"
done

echo "All scripts have been executed."

gsql --graph "$GRAPH_NAME" INSTALL QUERY ALL
