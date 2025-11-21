#!/bin/bash
set -e

# Graph name for this solution kit
GRAPH_NAME="Product_Recommendation"

echo "=== Creating schema for $GRAPH_NAME ==="
gsql schema/1_create_schema.gsql

echo "=== Loading sample data into $GRAPH_NAME ==="
gsql loading_job/load_data.gsql

echo "=== Installing queries for $GRAPH_NAME ==="
QUERY_DIR="./queries"

# Run each .gsql query file against the graph
for file in "$QUERY_DIR"/*.gsql; do
    echo "Running $file..."
    gsql -g "$GRAPH_NAME" "$file"
done

echo "Installing all queries on $GRAPH_NAME..."
gsql --graph "$GRAPH_NAME" INSTALL QUERY ALL

echo "=== Setup complete for $GRAPH_NAME ==="
echo "You can now open the GSQL console and run, for example:"
echo "  USE GRAPH Product_Recommendation"
echo "  RUN QUERY recommend_products({}, 0, 1)"
