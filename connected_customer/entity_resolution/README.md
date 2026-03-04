# Entity Resolution - Connected Customer (TigerGraph Solution Kit)

# Narratives

Entity Resolution is the cornerstone of our approach to handling the vast array
of customer data in today's interconnected digital landscape. Specifically
tailored to the **Connected Customer** use case, this TigerGraph solution kit
excels at accurately identifying and linking entities across disparate
datasets, focusing on **Personally Identifiable Information (PII)** such as
email addresses, phone numbers, and physical addresses. By seamlessly
integrating PII from multiple sources, businesses can create a **unified view
of each customer**. This comprehensive understanding enables personalized
marketing campaigns, tailored product recommendations, and optimized customer
service interactions, fostering stronger customer relationships and driving
business success.

Under the hood, the kit provisions a complete graph environment to **resolve, connect, and unify customer
records** at scale. Entities are grouped using a combination of deterministic
matching (shared PII) and fuzzy matching (MinHash + similarity scoring), then
organized into connected components that represent real-world customers.

With this kit you can:

- Build unified, cross-system customer profiles using shared and fuzzy-matched PII.
- Detect and link duplicate or overlapping customer records across data sources.
- Form connected components of matching entities for downstream analytics and activation.
- Export resolved entity clusters for use in MDM, CDP, or downstream data pipelines.

## Contents

- [Overview](#overview)
- [Components](#components)
- [Prerequisites](#prerequisites)
- [Setup Instructions](#setup-instructions)
- [Query Execution Order and Explanations](#query-execution-order-and-explanations)
- [Scalability](#scalability)
- [Mock Data](#mock-data)

---

## Overview

Modern customer data is fragmented across CRM systems, product platforms,
billing systems, marketing tools, and more. The same person may appear under
slightly different names, email addresses, phone numbers, or addresses.

This solution kit demonstrates how to use **TigerGraph** to resolve those
fragments into unified entities:

- **Entity** represents a person or customer instance as it appears in source data.
- **PII vertices** (Email, Phone, Name, Address components, Tax ID, etc.) represent
  individual attributes used for matching.
- **Same_As** edges connect Entities that appear to represent the _same real-world individual_.
- **Connected_Component** vertices represent final unified clusters of Entities,
  each cluster being a resolved "real-world entity".

The kit includes both:

- A **deterministic** matching layer using shared PII.
- A **fuzzy** matching layer using **MinHash** and **Jaro-Winkler** similarity on
  name, email, and phone.

You can:

- Run the full entity resolution workflow on sample data.
- Tune matching thresholds and weights.
- Re-run incremental matching as new Entities arrive.
- Export results to CSV for external consumption.

---
# Components

This repository includes multiple components:

- `data` - Sample data.
- `load_jobs` - Scripts for data loading tasks.
- `meta` - Solution Kit metadata.
- `queries` - Collection of GSQL queries.
- `schema` - Definition of database schema.
- `readme.md` - This usage guide.
- `setup.sh` - Automated setup script.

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

> **Graph name:** This kit creates and uses a graph named `Entity_Resolution`.

# Setup Instructions
The following instructions assume that you are running the following scripts
with `gsql` command installed.

If you don't yet have the `gsql` command available, see the TigerGraph documentation:

- **Local GSQL shell on the server**  
  [The GSQL Shell](https://docs.tigergraph.com/tigergraph-server/current/gsql-shell/)  
  (explains how to run `gsql` directly on a TigerGraph server)

- **Remote GSQL client (from your laptop or another machine)**  
  [Using a Remote GSQL Client](https://docs.tigergraph.com/tigergraph-server/current/gsql-shell/using-a-remote-gsql-client)  
  (explains how to download the GSQL client JAR, configure SSL, and create a `gsql` alias)
Ensure that the script is executable with:
```bash

chmod +x setup.sh

```
Then, run the automated script using:
```bash
./setup.sh
```


The `setup.sh` script is designed to streamline the initial setup process by sequentially executing the following steps:

1. **Schema Creation**: Initiates the schema creation process with the `schema/add_to_er_graph.gsql` script.
2. **Data Loading**: Load data into the schema by running the data loading jobs with the `loading_job/load_data_to_er_graph.gsql` and `loading_job/load_hash_to_er_graph.gsql` scripts.
3. **Query Installation**: Completes the setup by installing necessary queries through the `queries/install_queries.sh` script.

## Query Execution Order and Explanations

### Step 1: Delete Edges of Connected Components

**Note**: This step **can be skipped** if running the Entity Resolution process for **the first time** on a graph.

Run the `delete_all_cc_connections` query to delete the `Entity_In_Ring` edges on the graph.

The default batching parameters allows the user to execute this query in one batch:

- INT num_of_batches = 1
- INT batch_id = 0

By setting the params differently the user can execute this query in multiple batches:

To execute this process in 50 hard batches, we need to run this query 50 times
while incremeting the `batch_id` value each time.
In that case, we'll set the value of `num_of_batches` to `50` each call, but 
the value of `batch_id` will initially be `0` and we'll increment it each run
until `49`.
Instead of running this query 50 times manually from the UI, we can run this 
query 50 times as a REST endpoint from Linux shell:
```bash

for i in {0..49};do 
    curl -X GET "http://<IP_ADDRESS>:9000/query/ER_2023/delete_all_cc_connections?num_of_batches=50&batch_id=${i}";
done;
```

**Note**: By calling this query multiple times and deleting data in hard 
batches it allows us to delete data in parallel, and make the deltion process 
run smoother and substantially faster on high scale.

### Step 2: Insert Edges between Matching Entities

After loading historical Entity and PII data and configuring wcc weights for 
matching, run `match_entities` to perform matching on the entire graph.

The `match_entities` query creates `Same_As` edges (similarity edges) between 
Entity vertices that match.

This query has weights for each PII attribute and threshold parameters used by
the weighted WCC matching process:

- FLOAT customer_has_birthdate_weight = 0.5
- FLOAT customer_has_email_address_weight = 0.5
- FLOAT customer_has_name_weight = 0.2
- FLOAT customer_has_phone_weight = 0.5
- FLOAT customer_has_std_city_weight = 0.2
- FLOAT customer_has_std_postcode_weight = 0.2
- FLOAT customer_has_std_state_weight = 0.2
- FLOAT customer_has_std_street_address_weight = 0.2
- FLOAT customer_has_tax_id_number_weight = 0.5
- FLOAT customer_has_source_customer_id_weight = 0.5
- FLOAT threshold = 1.0

When an Entity matches another Entity through shared PII attribute(s) the 
respective weight(s) will accumulate and any accumulated weights equal or over
threshold is considered a match. For example if a phone number has a weight of
1.0 and the threshold is 1.0 then any single matching phone between any Entities
will cause those respective Entities to be put into the same Connected_Component
community. If phone number has a weight of 0.5 and threshold is 1.0 then it 
would require at least two shared phones between any Entities to match etc. 
Default weights and thresholds are assigned to these queries but should be 
adapted if there are different business rules for matching required to satisfy.

This query also has batching parameters:

- INT num_of_source_batches = 10
- INT num_of_target_batches = 1

Setting `num_of_source_batches` to a **higher number** can potentially help 
**reduce memory consumption** at runtime, but the query will take **longer to execute**.
Setting `num_of_target_batches` has the same pros/cons as `num_of_source_batches`,
while both pros and cons are to a **greater extent**.

This query also has degree limitation parameters:

- INT pii_low_connections_limit = 100
- INT pii_high_connections_limit = 25000

Setting `pii_low_connections_limit` to a **higher number** will allow us to 
**detect more matches**, but **the risk is an exponential increase in memory 
consumption and computation time**.
Setting `pii_high_connections_limit` to a **higher number** will allow us to 
**detect more matches** while there is **no memory consumption penalty**, but 
the query will take **longer to execute**.

The logic behind these parameters determines if a pair of entities will be evaluated
for a potential match or not, depending on the connectivity of their shared 
PIIs. If the query finds at least one low-connectivity PII connecting a pair of
entities (while the connectivity limit is determined by `pii_low_connections_limit`),
the query will then also include all other PIIs shared between the two entities 
in the decison-making process (as long as these other PIIs' degree does not 
exeed the value set by `pii_high_connections_limit`).

**Note**: Fine-tuning of the parameters in this query allows the process to 
identify matches more accuratly while also taking computation time and memory 
efficiency into account.

This query also has a timestamp parameter:

- DATETIME compute_entities_after_date = to_datetime("1970-01-01 00:00:00")

The `compute_entities_after_date` defaults to the minimum DATETIME value, 
which will make this query execute on all the entities in the graph.
If this parameter is set to another timestamp, then this query will calculate 
similarities only for the newer entities inserted to the system after this time 
(it will compare these entities to eachother and also compare them to the older 
entities, but it won't compare older entities to one another).
This parameter's value could be set to the timestamp we got from the 
`unify_entities` query after we executed Entity Resolution in the previous time.

### Step 3: Form Communities

Run the `unify_entities` query to associate all matched Entities from the 
previous step into a Connected_Component community.

Subsequent queries can be run following the completion of the aforementioned two.

This query's output includes a timestamp we can pass into the `match_entities`
query as the `compute_entities_after_date` parameter the next time we execute 
the Entity Resolution process.

### Step 4 (Optional): Clear Out Remaining Disconnected Nodes of Connected Components

**Note**: This step **can be skipped** if running the Entity Resolution 
process for **the first time** on a graph.

Run the `delete_unused_cc_nodes` query to delete the unused `Connected_Component`
vertices that are not connected to anything as a result of re-running the Entity
Resolution process.

The default batching parameters allows the user to execute this query in one batch:

- INT num_of_batches = 1
- INT batch_id = 0

By setting the params differently the user can execute this query in multiple 
batches:

To execute this process in 50 hard batches, we need to run this query 50 times 
while incremeting the `batch_id` value each time.
In that case, we'll set the value of `num_of_batches` to `50` each call, 
but the value of `batch_id` will initially be `0` and we'll increment it each run
until `49`.
Instead of running this query 50 times manually from the UI, we can run this 
query 50 times as a REST endpoint from Linux shell:

```bash
for i in {0..49};
    do curl -X GET "http://<IP_ADDRESS>:9000/query/ER_2023/delete_unused_cc_nodes?num_of_batches=50&batch_id=${i}";
done;
```

**Note**: By calling this query multiple times and deleting data in hard batches 
it allows us to delete data in parallel, and make the deltion process run 
smoother and substantially faster on high scale.

### Additional Queries

  - `results_file`: Takes a file path as a parameters. This query prints out 
  the Entity Resolution results to a CSV file.
  - `find_shared_piis_of_two_entities`: Takes two Entity IDs as parameters. 
  This query returns the attribute type, value, and degree for each PII that 
  is shared between the provided entities.

## Scalability

The main heavy query in the Entity Resolution process is `match_entities`, as 
it performs the entire matching computation.
The `unify_entities` query is light, and the other deletion queries can be run 
in hard batches.

If the user wishes to execute the Entity Resolution process on high scale and 
it is expected to find an inourmous amount of pairs of matching entities, it 
might be wise to consider saving the edges on disk instead of RAM.

The steps to configure the system to save all edges on disk instead of Ram are as follows:

- Run the command: `gadmin config entry GPE.EdgeDataMemoryLimit`
- Set the value to `0`
- Run the command: `gadmin config apply -y`
- Restart cluster: `gadmin restart -y`

```bash
gadmin config set GPE.EdgeDataMemoryLimit 0
gadmin config apply -y
gadmin restart -y
```

**Note**: Additional scalability-related information is noted in the query details above.

Please reference the following link for more information on MinHash:

[MinHash Based Fuzzy Match on Graph](https://www.tigergraph.com/blog/minhash-based-fuzzy-match-on-graph/)

## Mock Data

The `data` folder is populated with sample data files. These files are crafted for testing and demonstration purposes.
