pass="tigergraph"
gsql -p $pass /home/tigergraph/financial_crime/library/schema/general_global_financial_crime_super_schema.gsql
gsql -p $pass /home/tigergraph/financial_crime/transaction_fraud/schema/create_schema_bottomup.gsql

gsql -p $pass 2_load_data.gsql
source 3_install_queries.sh
