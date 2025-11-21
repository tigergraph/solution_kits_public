# Product Recommendations – Retail (TigerGraph Solution Kit)

A TigerGraph solution kit that builds a graph-powered product recommendation 
engine for retail and e-commerce.

This kit provides a complete graph environment — schema, sample data,
and GSQL queries — to understand customer behavior and generate personalized
product recommendations based on purchases, attributes, and shared affinities.

With this kit you can:

- Cluster customers by behavior and numeric attributes (e.g., age).
- Discover products that are frequently co-purchased or share similar audiences.
- Build and explore combined “feature” nodes (clusters, styles, attributes).
- Generate ranked product recommendations for one or many customers.

---

## Contents

- [Overview](#overview)
- [Features](#features)
- [Prerequisites](#prerequisites)
- [Setup Instructions](#setup-instructions)
- [Working-with-the-graph](#working-with-the-graph)
  - [Query-Explanations](#query-explanations)
  - [Running-example-queries](#running-example-queries)
- [Using-your-own-data](#using-your-own-data)
- [Resetting-the-environment](#resetting-the-environment)

---

## Overview

Product recommendations are about connecting who your customers are with
what they buy and why they choose certain products — and then turning
those insights into relevant suggestions in real time. Graph databases like
TigerGraph are well-suited for this because they can traverse deeply connected
data (e.g., customers → purchases → products → attributes → clusters) efficiently.

This solution kit models a retail / e-commerce environment with:

- Customers and their attributes (like age).
- Products and Product Variants organized under a category hierarchy.
- Attributes for both customers and products (e.g., style and color).
- Clusters and Combined_Feature nodes that represent higher-level
  behavioral or attribute groupings.
- Interactions capturing purchase events between customers and product variants.

You can use the included queries as building blocks for recommendation, marketing,
and analytics use cases, or extend the graph with your own entities, attributes,
and interaction types.

---

## Features

- **Pre-built TigerGraph schema**  
  Vertices and edges for Customers, Products, Product Variants, Product Categories,
  Attributes, Clusters, Combined_Features, and Interactions, all defined in
  `schema/schema.gsql`.

- **Sample product recommendation dataset**  
  Mock CSV data for customers, products, categories, styles, and purchases is
  provided in the `data/` directory for inspection and column mapping, while the
  actual data used by the loading job is pulled from a public S3 bucket.

- **End-to-end loading job**  
  A single loading job in `loading_job/load_jobs.gsql` that:
  - Defines an S3 data source for the solution-kit dataset.
  - Loads vertices and edges from:
    - `product_categories.csv`
    - `products.csv`
    - `customers.csv`
    - `customer_styles.csv`
    - `customer_purchases.csv`

- **Curated query library**  
  GSQL queries in `queries/queries.gsql` that cover:
  - `k_means`: clustering vertices using numeric attributes.
  - `combine_features`: merging high-degree feature nodes into Combined_Feature vertices.
  - `recommend_products`: generating ranked product recommendations per customer.

- **Reset script**  
  `reset/reset.gsql` cleans up the environment by dropping the loading job,
  data source, queries, and the `Product_Recommendation` graph itself.


## Prerequisites

Before you run this solution kit, make sure you have:

- **A running TigerGraph instance**  
  - TigerGraph installed and running (TigerGraph Server or TigerGraph Cloud).  
  - Permissions to create/drop graphs and run GSQL commands.

- **GSQL client access**
  - The `gsql` command-line tool available on the same machine/container where you cloned this repo.
  - Ability to connect to your TigerGraph service

- **Network access for sample data**  
  - Outbound internet access from the TigerGraph machine to read the sample 
    CSV files from the public S3 bucket used in `loading_job/load_data.gsql`.  

- **Shell environment**  
  - A Unix-like shell (Linux, macOS, or WSL) to run `gsql` commands and any helper scripts you may add.

- **(Optional) Python environment for local mock data**  
  - Python 3.x if you want to run `data/data_generator.py` to regenerate local mock CSVs.  
  - Python packages:
    - `numpy`
    - `scipy`

> **Graph name:** This kit creates and uses a graph named `Product_Recommendation`.

---

## Setup Instructions

The instructions below assume that:

- You have cloned or copied this repository onto the TigerGraph server.
- The `gsql` command is available in your shell.

If you don't yet have the `gsql` command available, see the TigerGraph documentation:

- **Local GSQL shell on the server**  
  [The GSQL Shell](https://docs.tigergraph.com/tigergraph-server/4.2/gsql-shell/)  
  (explains how to run `gsql` directly on a TigerGraph server)

- **Remote GSQL client (from your laptop or another machine)**  
  [Using a Remote GSQL Client](https://docs.tigergraph.com/tigergraph-server/4.2/gsql-shell/using-a-remote-gsql-client)  
  (explains how to download the GSQL client JAR, configure SSL, and create a `gsql` alias)

### 1. Create the graph and schema

From the root of the repository, run:

```bash
gsql schema/schema.gsql
```

This command will create the Product_Recommendation graph, define all
vertices, edges and all their attributes, and add these to the graph.
You can vertify this with the confirmation messages that you receive.

### 2. Load the data from the cloud

Running the following command will load all the necessary data from the
cloud:

```bash
gsql schema/schema.gsql
```
The mock data in the data/ folder is provided so that you can understand the
columns in the actual data being loaded, since they have the same structure.
These columns are directly mapped onto the vertices and edges of the graph.


### 3. Install the queries

Once all the data has been loaded, install all the recommended querries using:

```bash
gsql queries/queries.gsql
```

Verify that all the queries have been installed with the following command:
```bash
gsql -g Product_Recommendation "SHOW QUERY *"
```

## Query Explanations

This solution kit includes several pre-built queries. Below are the most useful
queries and what you can get from each of them, grouped by business purpose.

---

### 1. Customer Segmentation & Profiling

**k_means(v_type, attr_set, min_cluster_count, max_cluster_count, …)**  
This uses the K-Means algorithm to turn random data into groups of k clusters.
Clusters customers (or any vertex type) are grouped into behaviorally similar 
groups based on numerical attributes. The query normalizes the selected 
attributes, tries different numbers of clusters, and uses the elbow method to 
pick a good number of clusters. The output is a set of Cluster vertices and In_Cluster edges 
linking every input vertex to its assigned cluster. 

Use this to build customer segments for look-alike modeling, targeted campaigns,
A/B tests, or to enrich downstream analytics with stable cluster labels.

---

### 2. Feature Engineering & Graph Compression

**combine_features(hub_v_type, e_type, target_v_type, feature_v_type, hub_threshold, split_threshold)**  
This builds combined feature concepts from frequently co-occurring attributes. 
The query first finds “hub” feature vertices whose degree is above hub_threshold.
Hub vertices are those that have a very high degree - above our threshold.
It then looks for other feature vertices that share a moderate number of common 
target vertices with each hub vertex, where the shared neighbor count is between 2 and
split_threshold. For each such pair of features, the query:
    1. Makes a Combined_Feature representing the pattern
    2. Links these Combined_Features to the original via Linked edges
    3. Links the target vertex that qualitied via a Has_Attribute edge
We flag `e.ignore_edge =  TRUE` on the Combined_Feature edges for future queries
to avoid them and reduce noise.

Use this to turn very popular but generic features into more informative 
interaction features (e.g. “Nike × RunningShoes” instead of just “Nike”), 
to enrich recommendation or similarity queries with more meaningful combinations
of customer and product attributes.

---

### 3. Product Recommendations & Personalization

**recommend_products(src_customer_input, batch_index, num_batches, target_batch,
ignore_threshold, recommendation_count, data_types, edge_importance_factors, vertex_degree_scales, customer_popularity_scale, item_popularity_scale)**  
Generates a ranked list of product recommendations (at the `Product_Variant`
level) for each source customer. It combines:

- **Customer–customer similarity** based on shared interactions and features.
- **Item–item co-purchasing patterns** (which products are often bought together).
- Optional **category importance** and **degree-based scaling** to downweight
  overly popular items and emphasize more informative signals.

Use this when you want to:

- Produce personalized product suggestions for an individual customer or a batch
  of customers.
- Blend “people like you also bought…” (customer-based) with
  “also frequently purchased with this item…” (item-based) logic.
- Experiment with different weightings for edges and categories via
  `edge_importance_factors`, `vertex_degree_scales`, `customer_popularity_scale`,
  and `item_popularity_scale`.

The query can operate in two modes:

- **Direct**: You pass specific customers in `src_customer_input`.
- **Batch**: You leave `src_customer_input` empty and use `batch_index` and
  `num_batches` to process the full customer base in chunks.

The output is printed as:

- Each source customer plus a list of recommended `Product_Variant` vertices with
  their normalized recommendation scores, ready to be exported, inspected in
  GraphStudio, or integrated into an application layer.

---
