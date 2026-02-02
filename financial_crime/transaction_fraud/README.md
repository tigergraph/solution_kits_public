# Credit Card Transaction Fraud Detection 

A real-time, graph-powered solution for detecting credit card fraud rings, 
busting coordinated attacks, and preventing financial losses using TigerGraph.

## Contents

- [Overview](#overview)
- [Components](#components)
- [Prerequisites](#prerequisites)
- [Quickstart Guide](#quickstart-guide)
- [Query Execution Order and Explanations](#query-execution-order-and-explanations)
- [ML Features](#ml-features)
- [Graph Schema](#graph-schema)
- [Sample Dataset](#sample-dataset)
- [Using Your Own Data](#using-your-own-data)
- [Cleanup (Optional)](#cleanup-optional)
- [Insights Applications](#insights-applications)
- [ML Model and Insights Application](#ml-model-and-insights-application)

---


## Overview

Credit card transaction fraud detection identifies and prevents unauthorized 
or deceptive transactions in real-time. It analyzes transaction data, 
including cardholder information, transaction details, and historical patterns,
to detect anomalies and suspicious activity indicative of fraud. TigerGraph 
models complex relationships and patterns among entities such as cardholders, 
merchants, transactions, and geographic locations. This enable detection of 
fraudulent networks and patterns that may be difficult to uncover using traditional
relational databases. Using graph algorithms enable organizations to detect and 
respond to fraudulent transactions quickly and efficiently, ultimately reducing
financial losses and protecting consumers from fraudulent activity.

## Components
- Schema - Graph schema definition
- Queries - Complete GSQL query library
- Query Installation Script - 3_install_queries.sh (handles dependencies automatically)
- Mock Data - Realistic synthetic dataset
- Loading Job - loading_job/load_data.gsql
- Insights Applications - Pre-built JSON dashboards
- Machine Learning Model - Training code & docs in ./model
- Unit Tests - Validation suite

## Prerequisites
- TigerGraph 3.x or 4.x (Cloud or Enterprise)
- GSQL client access
- RESTPP endpoint enabled
- Linux shell or Windows WSL

## Quickstart Guide
One-command full setup (recommended):
```bash
./setup.sh
```
This would run the following commands

```bash
# 1. Create global vertex/edge types (run once per instance)
gsql /home/tigergraph/solution_kits/financial_crime/library/schema/general_global_financial_crime_super_schema.gsql
# 2. Create the TransactionFraud graph and local schema
gsql /home/tigergraph/solution_kits/financial_crime/transaction_fraud/schema/create_schema_bottomup.gsql
# 3. Load sample data
gsql -g TransactionFraud run loading_job load_data
# 4. Install all queries (automatically respects mer_shortest_path_length dependency)
./3_install_queries.sh
```
You are now ready to explore fraud patterns and launch the Insights apps!

## Query Execution Order and Explanations

### Step 1: Insert Edges for Merchant and Card Networks

To initiate the `wcc` and `pagerank` algorithms on the Merchant and Card network, it's essential to first execute the following two queries:

- `merchant_merchant_with_weights`
- `card_card_with_weights`

### Step 2: Form Communities

The provided solution kit includes two variations of the `wcc` community algorithm. The first employs the default community algorithm found in the built-in algorithm library (i.e. `tg_wcc_card` and `tg_wcc_merchant`), while the second leverages edge weight-based `wcc` to enhance community detection according to the dataset. If user has own dataset, the first option is recommended. Users have the flexibility to select either option for clustering purposes. For this solution kit, we use `weighted wcc` for community detection, so the following two queries need to be executed in step 2:

- `tg_wcc_card_weight_based`
- `tg_wcc_merchant_weight_based`

Subsequent queries can be run following the completion of the aforementioned two.

### Step 3: Feature Engineering Queries

The feature engineering queries generate feature values to feed the downstream ML model. These queries aggregate the values and propagate the features as attributes of the `Payment_Transaction` vertex. To use the ML model documented in the `model` folder, the following feature engineering queries need to be executed. The right column lists the attribute name of `Payment_Transaction` corresponding to the query.

| Query                                          | Attribute                                     | Type   |
| ---------------------------------------------- | --------------------------------------------- | ------ |
| `community_size`                               | `mer_com_size / cd_com_size`                  | INT    |
| `tg_pagerank_wt_merchant`                      | `mer_pagerank`                                | FLOAT  |
| `tg_pagerank_wt_card`                          | `cd_pagerank`                                 | FLOAT  |
| `mer_shortest_path_length`                     | `shortest_path_length`                        | INT    |
| `all_shortest_path_length`                     | `shortest_path_length`                        | INT    |
| `card_merchant_max_amount_within_interval`     | `max_txn_amt_interval`                        | FLOAT  |
| `gender`                                       | `gender`                                      | STRING |
| `age`                                          | `age`                                         | INT    |
| `city_pop`                                     | `city_pop`                                    | INT    |
| `occupation`                                   | `occupation` (job is a reserved keyword)      | STRING |
| `NA` (original attribute value)                | `unix_time`                                   | INT    |
| `card_merchant_max_txn_count_in_interval`      | `max_txn_cnt_interval`                        | INT    |
| `number_of_repeated_card`                      | `cnt_repeated_card`                           | INT    |
| `community_transaction_count`                  | `com_mer_txn_cnt / com_cd_txn_cnt`            | INT    |
| `community_transaction_total_amount`           | `com_mer_txn_total_amt/ com_cd_txn_total_amt` | FLOAT  |
| `community_average_amount`                     | `com_mer_txn_avg_amt/ com_cd_txn_avg_amt`     | FLOAT  |
| `community_maximum_amount`                     | `com_mer_txn_max_amt/com_cd_txn_max_amt`      | FLOAT  |
| `community_minimum_amount`                     | `com_mer_txn_min_amt/com_cd_txn_min_amt`      | FLOAT  |
| `merchant_category`                            | `mer_cat`                                     | STRING |
| `merchant_category_transaction_count`          | `mer_cat_cnt`                                 | INT    |
| `merchant_category_transaction_total_amount`   | `mer_cat_total_amt`                           | FLOAT  |
| `merchant_category_transaction_avg_amount`     | `mer_cat_avg_amt`                             | FLOAT  |
| `merchant_category_transaction_maximum_amount` | `mer_cat_max_amt`                             | FLOAT  |
| `merchant_category_transaction_minimum_amount` | `mer_cat_min_amt`                             | FLOAT  |
| `degrees`                                      | `indegree` / `outdegree`                      | INT    |

### Step 4: Investigation Queries and Information Retrieval Queries

These queries can be executed at any time and have no dependencies on the previous queries. The investigation queries are designed to help investigate certain merchants, cards, and transactions, facilitating deep analysis. These queries include:

- `merchant_with_single_large_transaction`: Identifies merchants with a single, notably large transaction.
- `merchant_has_frequent_transactions`: Finds merchants with a high frequency of transactions.
- `merchant_has_large_total_amount`: Locates merchants with large total transaction amounts.
- `card_with_single_large_transaction`: Identifies cards involved in a single, notably large transaction.
- `card_has_frequent_transactions`: Finds cards with a high frequency of transactions.
- `card_has_large_total_amount`: Locates cards with large total transaction amounts.
- `single_card_lookup`: Allows for the lookup of a single card's transaction history.
- `single_transaction_lookup`: Enables the lookup of a single transaction's details.
- `single_merchant_lookup`: Allows for the lookup of a single merchant's transaction history.
- `single_party_PII`: Provides personally identifiable information for a party involved in transactions.
- `attributes_to_party_traversal`: Traverses from transaction attributes to the parties involved.
- `party_full_address`: Retrieves the full address details for a party involved in transactions.
- `merchant_transactions_stats`: Provides statistical analysis of transactions per merchant.
- `card_transactions_stats`: Offers statistical analysis of transactions per card.
- `merchant_category_transaction_stats`: Delivers transaction statistics categorized by merchant types.

## ML Features
Graph-derived features automatically attached to each Payment_Transaction vertex for the included machine learning model:
Feature                                    | Query                                      | Attribute on Payment_Transaction       | Type
-------------------------------------------|--------------------------------------------|----------------------------------------|-------
Community Size (Merchant & Card)           | tg_wcc_*_weight_based                      | mer_com_size, cd_com_size              | INT
PageRank (Merchant & Card)                 | tg_pagerank_wt_*                           | mer_pagerank, cd_pagerank              | FLOAT
Shortest Path to Known Fraud               | all_shortest_path_length                   | shortest_path_length                   | INT
Max Amount in Recent Interval              | card_merchant_max_amount_within_interval   | max_txn_amt_interval                   | FLOAT
Max Tx Count in Interval                   | card_merchant_max_txn_count_in_interval    | max_txn_cnt_interval                   | INT
Repeated Card Count                        | number_of_repeated_card                    | cnt_repeated_card                      | INT
Community Tx Stats (count,total,avg,max,min)| community_transaction_*                    | com_mer_* / com_cd_*                   | INT/FLOAT
Merchant Category Stats (count,total,avg,max,min) | merchant_category_*                  | mer_cat_*                              | INT/FLOAT
In/Out Degree                              | degrees                                    | indegree, outdegree                    | INT
Demographics & Context                     | direct attributes                          | gender, age, city_pop, occupation, unix_time, mer_cat | STRING/INT

## Graph Schema
Main vertices: Cardholder, Credit_Card, Payment_Transaction, Merchant, Merchant_Category, Location
Full schema available in ./schema/

## Sample Dataset
Realistic synthetic data with intentionally injected fraud patterns:
- Multi-card / multi-merchant fraud rings
- Single large transactions
- High-frequency attacks
- Geographic and demographic enrichment
Ideal for testing all queries, ML model, and visualizations end-to-end.

## Using Your Own Data
1. Place your files in **/data/your_sources/**
2. Modify column mappings in **loading_job/load_data.gsql**
3. Adjust thresholds or feature logic as needed

## Cleanup (Optional)
```bash
gsql drop graph TransactionFraud
# or
gsql -g TransactionFraud drop all
```

## Insights Applications
**ROI Dashboard**
1. Shows the transaction fraud losses.
2. Live total fraud losses and amount saved by TigerGraph.
3. Live fraud distribution.
4. ML performance.
**Transaction Fraud Analytics**
1. Merchant network pagerank.
2. Shortest path to frauds with user-specified limit.
3. Community.
4. Card With Large Total Transaction Amount.
5. Card with high transaction frequency.
**Note**: For ```Card With Large Total Transaction Amount``` and ```Card with high transaction frequency,``` the graph only shows fraudulent transactions to avoid overcrowded visualizations.


## Mock Data

The `data` folder is populated with sample data files. These files are crafted to closely mimic real-world scenarios, providing a realistic context for testing and demonstration purposes.

## ML Model and Insights Application

- You can find the instructions for training the ML model and its performance metrics within the documentation located in the model folder.
- The Insights Applications are available as JSON files in the meta folder.

### Insights Applications

There are two insights applications:

- **ROI Dashboard**

  - Shows the transaction fraud losses.
  - Live total fraud losses and amount saved by TigerGraph.
  - Live fraud distribution.
  - ML performance.

- **Transaction Fraud**
  - The application has 5 pages:
    - Merchant network pagerank.
    - Shortest path to frauds with user-specified limit.
    - Community.
    - Card With Large Total Transaction Amount.
    - Card with high transaction frequency.
  - **Note:** For "Card With Large Total Transaction Amount" and "Card with high transaction frequency," the graph only shows fraudulent transactions to avoid overcrowded visualizations.
