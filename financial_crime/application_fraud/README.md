# Application Fraud (TigerGraph Solution Kit)

A TigerGraph solution kit for detecting **application fraud** and uncovering
fraud rings using shared Personally Identifiable Information (PII) and **entity resolution**.

This project provisions a complete graph environment to analyze how applications are connected via devices, IPs,
addresses, and other identity signals.

With this kit you can:

- Link applications into fraud rings based on shared PII.
- Judge a new application's proximity to known fraud.
- Quantify the impact of graph features with uplift metrics and other insights
- Generate rich graph features for downstream fraud ML models.

---

## Contents

- [Overview](#overview)
- [Features](#features)
- [Prerequisites](#prerequisites)
- [Setup Instructions](#setup-instructions)
- [Installation Note for Queries](#installation-note-for-queries)
- [Query Execution Order and Explanations](#query-execution-order-and-explanations)
- [Run an Example Query](#run-an-example-query)
- [Using Your Own Data](#using-your-own-data)
- [Resetting the Environment](#resetting-the-environment)
- [ML Model and Insights Application](#ml-model-and-insights-application)

---

## Overview

Application fraud detection focuses on spotting suspicious credit applications
before they are approved, when:

- Multiple applications share the same PII.
- Applications are part of a larger, tightly connected ring.
- New applications appear "close" in the graph to known fraud.

Relational databases struggle to track these many-to-many, multi-hop
relationships at scale. TigerGraph's native graph engine is well suited
because it can:

**Fast traversals.** Move from an application through its PII and back to other
applications in just a few hops.

**Community detection.** Group related applications into communities that 
represent fraud rings or clusters of highly related applications.

**Real-time signals.** Compute graph-based fraud features on demand for 
scoring new applications as they arrive.

In this solution kit, we model a fraud detection environment with:

1. Application vertices
2. PII vertices such as name, DOB, email, phone, address, IP, ID, device, etc.
3. Location vertices
4. Connected_Component vertices: representing communities
5. Product vertices linked to applications.

You can use the included queries as building blocks for fraud analytics,
operational alerting, and model feature generation.

> **Graph name:** This kit creates and uses a graph named `Application_Fraud`.

---

## Features

- **Application Fraud Graph Environment**  
  
This kit includes a ready-to-use `Application_Fraud` graph schema, sample data,
and a loading job that pulls this data from a public S3 bucket into TigerGraph.
The loaded data is identical to the data found in the `data/` folder of the
kit.

- **Entity resolution pipeline**

Use queries to determine if different records with possibly different and
overlapping details actually refer to the same real-world entity -> the same
person, account or application.

We do this by creating a pipeline that computes similarity between
applications based on shared PII, groups related applications and then
supports incremental matching of new applications in real time.

- **Graph feature and proximity queries**  

Queries that generate:
  - Component-level features (ring size, number of fraud apps, distinct PII).
  - Distances and paths from a given application to known fraud.
  - CSV feature files for ML training.

- **Insights analysis**  

Queries that take confusion-matrix counts from your ML model and calculate:
  - Precision, recall, specificity, and NPV.
  - Detected and missed fraud amounts.
  - Net financial gain and relative performance uplift.

- **Automated setup script**  
  `setup.sh` creates the graph, loads the data, and installs all queries in one go.

---
## Prerequisites

Before you run this solution kit, make sure you have:

- **A running TigerGraph instance**  
  - TigerGraph installed and running, or use the prebuilt kit on TG cloud.
  - You must have permission to create graphs and run GSQL commands.

- **GSQL client access**
  - The `gsql` command-line tool available on the same machine/container where you cloned this repo.
  - Ability to connect to your TigerGraph service

- **Network access for sample data**
  - Outbound internet access from the TigerGraph machine to read the sample 
    CSV files from the public S3 bucket used in `loading_job/load_data.gsql`.  

- **Shell environment**
  - A Unix-like shell (Linux, macOS, or WSL) to run `setup.sh` and `queries/install_queries.sh`.
  - Executable permissions for the scripts:
    ```bash
    chmod +x setup.sh
    chmod +x queries/install_queries.sh
    ```

> **Graph name:** This kit creates and uses a graph named `Customer_360_Financial`.

# Setup Instructions
The following instructions assume that you are running the following scripts
with `gsql` command installed.

If you don't yet have the `gsql` command available, see the TigerGraph documentation:

- **Local GSQL shell on the server**  
  [The GSQL Shell](https://docs.tigergraph.com/tigergraph-server/4.2/gsql-shell/)  
  (explains how to run `gsql` directly on a TigerGraph server)

- **Remote GSQL client (from your laptop or another machine)**  
  [Using a Remote GSQL Client](https://docs.tigergraph.com/tigergraph-server/4.2/gsql-shell/using-a-remote-gsql-client)  
  (explains how to download the GSQL client JAR, configure SSL, and create a `gsql` alias)
Ensure that the script is executable with:
```bash

chmod +x setup.sh

```
Then, run the automated script using:
```bash
./setup.sh
```
This script with create and run the schema, load all the mock data into graph
and install all available queries.

To check if all the queries have run successfully, please run the following
  command:
  ```bash
  gsql -g Customer_360_Financial "SHOW QUERY *"
  ```


## Installation Note for Queries

When installing the queries there are **queries** that require special attention:

- `match_application_entities` and `incremental_match_application_entities`.

These queries have weights for each PII attribute and threshold parameters used by the weighted WCC matching process.  

  - FLOAT Application_Full_Name_weight = 0.2
  - FLOAT Application_DOB_weight = 0.2
  - FLOAT Application_Email_weight = 0.2
  - FLOAT Application_Phone_weight = 0.2
  - FLOAT Application_Address_weight = 0.2
  - FLOAT Application_IP_weight = 0.2
  - FLOAT Application_ID_weight = 1.0
  - FLOAT Application_Device_weight = 1.0
  - FLOAT Application_Party_weight = 1.0
  - FLOAT Application_Account_weight = 1.0
  - FLOAT Application_Card_weight = 1.0
  - FLOAT threshold = 1.0

When an Application matches another Application through shared PII attribute(s) the respective weight(s) will accumulate and any accumulated weights equal or over threshold is considered a match.  For example if device id has a weight of 1.0 and the threshold is 1.0 then any single matching device id between any Applications will cause those respective Applications to be put into the same Connected_Component community.  If device id has a weight of 0.5 and threshold is 1.0 then it would require at least two shared device ids between any Applications to match etc.  Default weights and thresholds are assigned to these queries but should be adapted if there are different business rules for matching required to satisfy.
## Query Execution Order and Explanations

### Step 1: Insert Edges between Matching Applications

After loading historical Application and PII data and configuring wcc weights for matching run `match_application_entities` to perform matching on the entire graph.

### Step 2: Form Communities

Run `unify_application_entities` to associate all matched Applications from Step 1 into a Connected_Component community.

Subsequent queries can be run following the completion of the aforementioned two.

### Step 3: Feature Engineering Queries

The feature engineering queries generate feature values to test and train the downstream ML model. These queries aggregate the following graph features as bulk CSV file output for all Applications in the graph:

`batch_application_cc_features`

Application, Application.is_fraud, Application Connected_Component, Application nodes in Connected_Component, Fraud Application Nodes in Connected_Component, distinct PII nodes in Connected_Component, number of Application nodes in Connected_Component connected by PII, number of Application nodes in Connected_Component only connected by PII.  PII includes Name, DOB, Email, Phone, Address, IP, ID, Device, Party, Account, and Card vertices.

`batch_application_distance_and_path`

Application, Application.is_fraud, Application Connected_Component, Fraud Application, Fraud Application Connected_Component, Degree of Connection from Application to Fraud Application, Path of Connection from Application to Fraud Application.

### Step 4: Add New Applications and Detect Fraud in Real-Time

As new Applications get submitted these can be added to the graph and associated to a Connected_Component community in near real time using `incremental_application_match` query accepting a JSON payload containing all Application and PII data including Name, DOB, Email, Phone, Address, IP, ID, Device, Party, Account, and Card vertices.  It's typical to have consistent weight and threshold settings between this and the former `match_application_entities` query for consistent matching behavior.

**Raw Request Example**

```http
GET http://18.217.164.69:14240/restpp/query/Application_Fraud/incremental_application_match

```

```json
{
  "application": "6f9e1ca5-e60c-48fd-a1c1-03d13348f888",
  "created_at": "2024-04-17 11:15:26.076265",
  "status": "740e989a-3614-427b-b3b0-21fc96ce2fc4",
  "line_of_credit": "9884.82",
  "annual_percentage_rate": "36.06",
  "fraud": true,
  "product": "414882cd-3fcb-42ef-8ee6-0423ce526124",
  "name": "3a58b7ce-33cb-46c2-ab65-527e1334927b",
  "dob": "a1d4472b-0f3c-4465-82a0-e2f889138989",
  "email": "18baaf68-12de-4291-8fae-8df7f2bf6026",
  "phone_numbers": [
    {
      "type": "mobile",
      "id": "5ed411af-e38c-4e97-b657-25017695148a"
    },
    {
      "type": "landline",
      "id": "60669163-67e7-4e0e-a46b-2c25bdd0ee6b"
    }
  ],
  "addresses": [
    {
      "type": "mailing",
      "line_1": "61d2bd45-57f1-4b3c-98a9-265cbcefdead",
      "line_2": "ed7020ae-35ef-4aae-a13d-3513222fcc50",
      "city": "fd1e10fb-91e4-4ecf-9ec1-afb2280dfbb5",
      "state": "694d083b-7006-4561-a2c1-913d80831ba7",
      "zipcode": "5b8eafe4-01c0-4b1e-8024-595ac6969a7c",
      "county": "fb4b12a7-bc0e-47cc-852f-ff7da7e61d66",
      "country": "US"
    },
    {
      "type": "physical",
      "line_1": "8f1a04ed-ef4a-4324-8321-be3fe85f17da",
      "line_2": "e9a58e29-68cd-4e35-a43b-f28914c56e5a",
      "city": "13cf8f10-814b-4db6-930d-c0a162ef24f1",
      "state": "d8d7e179-5bb7-4cde-8fb5-97f0e9e55bde",
      "zipcode": "ff1456dd-b2f8-4c55-9dcc-e2b13b42d05b",
      "county": "6ba0eec9-4e72-45f1-91aa-1fd246d7400c",
      "country": "US"
    }
  ],
  "ip_address": "83f7dc2f-928c-48a7-b157-0c50572071aa",
  "ids": [
    {
      "type": "Passport",
      "id": "36f26ab2-35ba-4361-b719-964ae23283b4"
    },
    {
      "type": "Driver's License Number",
      "id": "8cefe5da-9f83-4013-a1e8-2e59108726c7"
    }
  ],
  "device_id": "7a1f0167-1004-4d6c-8411-e38e414a6129",
  "party": "00cb01dc-e3e3-492d-b1fe-7c225ba3dde1",
  "accounts": [
    {
      "type": "savings",
      "id": "fb08e35b-b428-4840-8800-c0f841e7650e"
    },
    {
      "type": "checking",
      "id": "3f41189c-b55b-4ec5-b073-182f9f87ceee"
    }
  ],
  "cards": [
    {
      "type": "credit_card",
      "id": 241556
    },
    {
      "type": "debit_card",
      "id": 278916
    }
  ]
}
```
```Response

  {'Application': '6f9e1ca5-e60c-48fd-a1c1-03d13348f888', 'entity_resolution': True}

```

If the entity_resolution response is True the incoming Application was successfully able to be matched with the historical Application dataset using the matching logic.
The `distance_and_path_to_fraud_account` and `get_application_cc_features` queries can be called to retrieve the graph features to augment the downstream ML decision model in near real time.  
**Check Distance to Fraud**

```http
GET http://18.217.164.69:14240/restpp/query/Application_Fraud/distance_and_path_to_fraud_application
```

**Response**

```json
{
  "version": {
    "edition": "enterprise",
    "api": "v2",
    "schema": 59
  },
  "error": false,
  "message": "",
  "results": [
    {
      "result": [
        {
          "v_id": "31aeadde-d12a-486d-b2b4-a217daa9404d",
          "v_type": "Application",
          "attributes": {
            "input_application_id": "fa881c0a-adff-42d5-adf5-19de0cbe3547",
            "input_application_id_cc": "675282944",
            "degree_of_connection": 2,
            "is_fraud": true,
            "application_id": "31aeadde-d12a-486d-b2b4-a217daa9404d",
            "application_id_cc": "675282944",
            "path_of_connection": [
              "Device"
            ]
          }
        }
      ]
    }
  ]
}
```

**Get Application Connected Component Features**

```http
GET http://18.217.164.69:14240/restpp/query/Application_Fraud/get_application_cc_features
```

**Response**

```json
{
  "version": {
    "edition": "enterprise",
    "api": "v2",
    "schema": 59
  },
  "error": false,
  "message": "",
  "results": [
    {
      "result": [
        {
          "v_id": "31aeadde-d12a-486d-b2b4-a217daa9404d",
          "v_type": "Application",
          "attributes": {
            "connectedComponentID": 643825664,
            "total_cc_nodes": 2,
            "fraud_applications_in_cc": 2,
            "name_distinct_in_cc": 2,
            "name_number_nodes": 0,
            "name_number_nodes_only_connected": 0,
            "dob_distinct_in_cc": 2,
            "dob_number_nodes": 0,
            "dob_number_nodes_only_connected": 0,
            "email_distinct_in_cc": 2,
            "email_number_nodes": 0,
            "email_number_nodes_only_connected": 0,
            "phone_distinct_in_cc": 4,
            "phone_number_nodes": 0,
            "phone_number_nodes_only_connected": 0,
            "address_distinct_in_cc": 4,
            "address_number_nodes": 0,
            "address_number_nodes_only_connected": 0,
            "ip_distinct_in_cc": 2,
            "ip_number_nodes": 0,
            "ip_number_nodes_only_connected": 0,
            "id_distinct_in_cc": 4,
            "id_number_nodes": 0,
            "id_number_nodes_only_connected": 0,
            "device_distinct_in_cc": 1,
            "device_number_nodes": 0,
            "device_number_nodes_only_connected": 0,
            "party_distinct_in_cc": 0,
            "party_number_nodes": 0,
            "party_number_nodes_only_connected": 0,
            "account_distinct_in_cc": 4,
            "account_number_nodes": 0,
            "account_number_nodes_only_connected": 0,
            "card_distinct_in_cc": 4,
            "card_number_nodes": 0,
            "card_number_nodes_only_connected": 0
          }
        },
        {
          "v_id": "fa881c0a-adff-42d5-adf5-19de0cbe3547",
          "v_type": "Application",
          "attributes": {
            "connectedComponentID": 643825664,
            "total_cc_nodes": 2,
            "fraud_applications_in_cc": 2,
            "name_distinct_in_cc": 2,
            "name_number_nodes": 0,
            "name_number_nodes_only_connected": 0,
            "dob_distinct_in_cc": 2,
            "dob_number_nodes": 0,
            "dob_number_nodes_only_connected": 0,
            "email_distinct_in_cc": 2,
            "email_number_nodes": 0,
            "email_number_nodes_only_connected": 0,
            "phone_distinct_in_cc": 4,
            "phone_number_nodes": 0,
            "phone_number_nodes_only_connected": 0,
            "address_distinct_in_cc": 4,
            "address_number_nodes": 0,
            "address_number_nodes_only_connected": 0,
            "ip_distinct_in_cc": 2,
            "ip_number_nodes": 0,
            "ip_number_nodes_only_connected": 0,
            "id_distinct_in_cc": 4,
            "id_number_nodes": 0,
            "id_number_nodes_only_connected": 0,
            "device_distinct_in_cc": 1,
            "device_number_nodes": 0,
            "device_number_nodes_only_connected": 0,
            "party_distinct_in_cc": 0,
            "party_number_nodes": 0,
            "party_number_nodes_only_connected": 0,
            "account_distinct_in_cc": 4,
            "account_number_nodes": 0,
            "account_number_nodes_only_connected": 0,
            "card_distinct_in_cc": 4,
            "card_number_nodes": 0,
            "card_number_nodes_only_connected": 0
          }
        }
      ]
    }
  ]
}
```

If entity_resolution is False the incoming Application was not able to be matched with the historical Application dataset and the same respective Application should be sent to `incremental_unify_entity` query so it's eligible for matching against future Applications in near real time.


 Here is a write-up of
some of the queries along with their uses:

---

### 1. Entity Resolution & Fraud Ring Construction

**match_application_entities(...)**  
Creates a `Same_Application` similarity edge if the computed score of
application similarity exceeds a given threshold by comparing applications
using weighted matches on shared PII.

---

**unify_application_entities()**  
Scans the applications that are linked by `Same_Application` similarity edges,
and groups them into a shared `Connected_Component` vertex, and connects each
member via `Application_In_Ring`. Pairwise similarity links are turned into
"fraud ring" clusters.

---

**incremental_application_match(input JSON, weights..., threshold)**  
Scores a *single* new or updated application in near real time. It parses a 
JSON payload containing application attributes + PII, upserts it into the graph, and 
compares it against existing applications to see if it is part of the
`Connected_Component` or an existing fraud ring.

---

**incremental_application_unify(SET\<Application>)**  
Given a set of Application vertices, this query walks their existing 
Same_Application (if any) links to determine which applications belong together, 
ensures there is a Connected_Component vertex for each group, and creates the 
corresponding Application_In_Ring edges.

---

**delete_all_application_cc_connections(num_of_batches, batch_id)**  
Deletes all `Application_In_Ring` edges in batches. Use this before re-running
a full entity-resolution cycle so that you can rebuild communities from 
scratch without dropping the whole graph.

---

**delete_unused_cc_nodes(num_of_batches, batch_id)**  
Cleans up `Connected_Component` vertices that no longer have any edges.
This keeps the graph lean and avoids clutter from obsolete components.

---

**output_application_cc_to_file(output_file_path)**  
Exports a simple mapping of `Application` -> `Connected_Component` into a CSV 
file. This is useful for joining graph-based communities back into downstream
systems such as your warehouse, feature store, or BI dashboards.

---

### 2. Graph Features for Machine Learning

**batch_application_cc_features(connections, output_file_path)**  
Generates a CSV of connected-component features for every `Application`. 
For each application's community, it counts distinct PII nodes and how many 
applications are connected via each PII type. Use this to build offline 
training datasets capturing the structure and density of each fraud ring.

---

**batch_application_distance_and_path(depth, output_file_path)**  
For every `Application`, finds the closest fraud application reachable via 
shared PII within a maximum hop distance, and writes out features such as: 
degree of connection (number of hops), the specific fraud counterpart, and a 
path description. These features can further be used for ML training.

---

**get_application_cc_features(application, connections)**  
Computes graph features for the connected component of a single Application
Returns a structured result you can use directly at scoring time, with 
`connections` acting as a cap to filter out very high-degree PII hubs.

---

**get_application_fraud_status(SET\<Application>)**  
Given a set of application vertices, returns the `is_fraud` boolean label for 
each one. 

---

**set_application_fraud_status(application, fraud_status)**  
Updates the `is_fraud` attribute for a specific `Application`. Use this to push 
investigation outcomes or model decisions back into the graph so that future 
graph features and proximity queries are based on the latest fraud labels.

---

### 3. Fraud Proximity & Case Investigation

**distance_and_path_to_fraud_application(application, depth)**  
Starting from a single `Application`, this query traverses through shared PII 
to find any reachable fraud applications within a given hop limit. It returns 
the distance in hops, the matching fraud applications, their communities, and 
the path of connection.

---

**distance_and_path_to_fraud_application_vis(application, min_depth, max_depth)**  
Finds fraud applications reachable from the input Application between min_depth
and max_depth hops, then collects the vertices and edges on those paths.
Returns a subgraph that can be rendered in TigerGraph visualization.

---

**find_shared_piis_of_two_applications(...)**  
Highlights the PII elements shared between two selected applications, 
such as common device, IP, phone, or address.

---

**get_top_k_connected_components_by_num_applications(top_k)**  
Returns the `Connected_Component` communities with the most applications attached,
along with their member applications. Use this to find your largest rings.

---

### 4. Portfolio & Product Insights

**get_num_applications_by_app_status()**  
Counts applications by their status (e.g., PENDING, APPROVED, DECLINED). 
View your onboarding pipeline and how many applications are sitting in each decision bucket.

---

**get_num_applications_by_fraud_status()**  
Returns the total number of fraudulent versus legitimate applications. 

---

**get_top_k_products_by_num_applications(top_k, input_application_fraud_status, input_application_status)**  
Returns the top products ranked by number of connected applications, 
optionally filtered by application fraud status and/or application status. 

---

**get_top_k_products_by_num_applications_with_other(top_k, input_application_fraud_status, input_application_status)**  
Provides a "top-k + Other" breakdown: the top products by number of applications
plus an aggregated "Other Products" bucket. 

---

### 5. Business Impact & Uplift Analytics

These queries work together to quantify how much value you get from using graph
features (TigerGraph) versus your baseline ML model or rules. They take 
confusion-matrix counts *with* and *without* graph features and turn them 
into uplift and dollar amounts.

---

**insights_get_application_count_by_binary_classification(...)**  
Takes confusion-matrix counts for two model runs- a baseline model 
and a model augmented with graph features-and returns a side-by-side table 
plus totals. 

---

**insights_get_binary_classification_ratios(...)**  
Computes standard model performance metrics (precision, recall, specificity, 
negative predictive value) for both scenarios and expresses them as percentages.

---

**insights_get_detected_fraud_amount(no_tg_true_positive, tg_true_positive, avg_loss_per_app_fraud)**  
Given an average monetary loss per fraudulent application, this query converts
true positives into "detected fraud dollars" with and without graph features. 

---

**insights_get_missed_fraud_amount(no_tg_false_negative, tg_false_negative, avg_loss_per_app_fraud)**  
Calculates how much fraud slips through undetected in each scenario. This 
highlights the reduction in missed fraud when graph features improve recall.

---

**insights_get_net_gain_numbers_and_percentages(...)**  
Computes the *counts* and *percentages* of: additional fraud blocked, net 
reduction in missed fraud, and net reduction in false positives.

---

### 6. Metric Utility Functions

**utils_get_precision(true_positive, false_positive)**  
**utils_get_recall(true_positive, false_negative)**  
**utils_get_specificity(true_negative, false_positive)**  
**utils_get_negative_predictive_value(true_negative, false_negative)**  

---


## Run an Example Query

Once the schema and data are loaded, you can inspect graph-based features for a single application using `get_application_cc_features`.

1. Pick an `Application` ID from `data/application_fraud.csv` (for example `APP_10001`).
2. From the GSQL shell, run:

```bash
gsql 'USE GRAPH Application_Fraud RUN QUERY get_application_cc_features("7da7048b-16f3-46f0-bdf4-a1ddd5c8005a", 25000)'
```


This returns a JSON-style record with the application's connected-component 
ID, fraud count in its ring, and PII-based graph feature that you can feed 
directly into an ML model or rules engine.

## Using Your Own Data

By default, this solution kit loads **mock application and product data** from a
TigerGraph-hosted public S3 bucket, using the loading job defined in
`loading_job/load_data.gsql`. The two CSV files it loads are:

- `application_fraud.csv`
- `products.csv`

TigerGraph supports multiple loading options. For detailed, up-to-date examples,
please refer to the official documentation:

- **Data loading overview** - supported sources and general workflow  
  https://docs.tigergraph.com/tigergraph-server/4.2/data-loading/data-loading-overview

- **Data loading entry page** - index of all loading methods (local files, cloud storage, warehouses, Spark, etc.)  
  https://docs.tigergraph.com/tigergraph-server/4.2/data-loading/

- **Load data from cloud storage** - step-by-step guide for Amazon S3, Google Cloud Storage, and Azure Blob Storage  
  https://docs.tigergraph.com/tigergraph-server/4.2/data-loading/load-from-cloud



## Resetting the Environment

Sometimes you'll want to wipe the graph data and start fresh - for example, when
switching to a new dataset or after updating the schema and loading logic.

This repository provides a utility query to delete all data, and a separate
reset script for more advanced workflows.

To run it:

```bash
gsql reset/reset.gsql
```

## ML Model and Insights Application
 The Insights Applications are available as JSON files in the meta folder.

