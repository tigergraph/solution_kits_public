#!/bin/bash

# Check if the password argument is provided and set the password option accordingly
if [ "$#" -eq 1 ]; then
    PASSWORD_OPTION="-p $1"
else
    PASSWORD_OPTION=""
fi

# Use the PASSWORD_OPTION variable in the gsql commands
gsql $PASSWORD_OPTION /home/tigergraph/solution_kits/financial_crime/library/schema/general_global_financial_crime_super_schema.gsql
gsql $PASSWORD_OPTION /home/tigergraph/solution_kits/financial_crime/transaction_fraud/schema/create_schema_bottomup.gsql
gsql $PASSWORD_OPTION /home/tigergraph/solution_kits/financial_crime/transaction_fraud/2_load_local_data.gsql
GRAPH_NAME="Transaction_Fraud"

# Directory containing your .gsql files
QUERY_DIR="./queries"

gsql $PASSWORD_OPTION -g Transaction_Fraud ./queries/mer_shortest_path_length.gsql
gsql $PASSWORD_OPTION -g Transaction_Fraud INSTALL QUERY mer_shortest_path_length

# Iterate over each .gsql file in the directory
for file in "$QUERY_DIR"/*.gsql; do
    # Skip the mer_shortest_path_length.gsql file and install_query.gsql file
    if [[ "$(basename "$file")" != "mer_shortest_path_length.gsql" &&  "$(basename "$file")" != "install_query.gsql" ]]; then
        echo "Running $file..."
        gsql -p "graphtiger" -g "$GRAPH_NAME" "$file"
    else
        echo "Skipping $file..."
    fi
done

echo "All scripts have been executed."

gsql -p "graphtiger" --graph "$GRAPH_NAME" INSTALL QUERY ALL

gsql $PASSWORD_OPTION -g Transaction_Fraud /home/tigergraph/solution_kits/financial_crime/transaction_fraud/queries/process-data.gsql
