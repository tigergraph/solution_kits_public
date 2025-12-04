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
  provided in the `data/` directory for inspection and column mapping. The
  actual data used by the loading job is pulled from a public S3 bucket but it
  contains the same data as the CSV files.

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

    Note that regenerating the data by itself does NOT change the data in the 
    graph. You may also want to be careful if there's already some data being 
    loaded if there's a new mock data you want to put in.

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

###  Run the setup script (recommended)

From the root of the repository, make the setup script executable (once), then run it:

```bash
chmod +x setup.sh
./setup.sh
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
ignore_threshold, recommendation_count, data_types, edge_importance_factors, 
vertex_degree_scales, customer_popularity_scale, item_popularity_scale)**  

This query generates personalized product recommendations for each customer by 
combining customer–customer similarity and item–item co-purchasing patterns 
over the graph.

It outputs a ranked list of Product_Variant vertices for each source 
customer, with scores that reflect both what similar customers like and which 
products are frequently bought together. 

Use this to power e-commerce product recommendations, cross-sell/upsell offers,
and personalized merchandising experiences directly on top of your TigerGraph data.

---

## Run Example Queries

After the setup is complete and the data is loaded, you can run an example query
to validate that everything is working correctly.

On TigerGraph Cloud (or locally), open the **GSQL Console** (the interactive `gsql`
shell) for your `Product_Recommendation` graph, then run:

```gsql
USE GRAPH Product_Recommendation
RUN QUERY recommend_products({}, 0, 1)
```

The first parameter (`{}`) leaves `src_customer_input` empty, so the query falls
back to **batch mode** (controlled by `batch_index` and `num_batches`).

`batch_index = 0` and `num_batches = 1` mean “run for all customers in a single batch,”
returning up to the default `recommendation_count` recommendations per customer.

## Using Your Own Data

By default, this solution kit loads **sample product recommendation data** from a
TigerGraph-hosted public S3 bucket, using the data source and loading job defined in
`loading_job/load_data.gsql`. The five CSV files it loads are:

- `product_categories.csv`
- `products.csv`
- `customers.csv`
- `customer_styles.csv`
- `customer_purchases.csv`

TigerGraph supports multiple loading options. For detailed, up-to-date examples,
please refer to the official documentation:

- **Data loading overview** – supported sources and general workflow  
  https://docs.tigergraph.com/tigergraph-server/current/data-loading/data-loading-overview

- **Data loading entry page** – index of all loading methods (local files, cloud storage, warehouses, Spark, etc.)  
  https://docs.tigergraph.com/tigergraph-server/current/data-loading/

- **Load data from cloud storage** – step-by-step guide for Amazon S3, Google Cloud Storage, and Azure Blob Storage  
  https://docs.tigergraph.com/tigergraph-server/current/data-loading/load-from-cloud

At a high level, the steps to use your own data are:

1. For cloud or external systems, define a `DATA_SOURCE` object that matches your storage system and credentials.  
   For local files on the TigerGraph server, you can omit `DATA_SOURCE`.
2. Update the `DEFINE FILENAME` lines in `load_all` so they point to your own
   URIs (for example, your customer, product, and transaction files).
3. Keep the `LOAD` blocks the same unless your column structure changes—if it
   does, adjust the `VALUES(...)` mappings so each vertex/edge attribute
   (for example `Customer.id`, `Product_Variant.id`, `Interacted.timestamp`,
   `Has_Attribute.score`) receives the correct input column.

Once those changes are in place, you can reload your data with:

```bash
gsql loading_job/load_data.gsql
```

## Resetting the Environment

Sometimes you’ll want to wipe the graph environment and start fresh — for example,
when switching to a new dataset or after changing the schema, loading logic, or
recommendation queries.

This repository provides a reset script for this purpose.

> **Warning**  
> All of the commands in this section permanently delete data (and, for a full reset,
> the graph and its queries). Use them only in development or when you are sure
> you want to clear the environment.

### Full reset using the `reset` script

If you need a complete reset of the Product Recommendation solution kit — not just
data, but also the loading job, data source, queries, and the graph definition —
you can use the `reset/reset.gsql` script.

This script performs the following operations on the `Product_Recommendation` graph:

```gsql
USE GRAPH Product_Recommendation

-- data loading job & data source
DROP JOB load_all
DROP DATA_SOURCE s1

-- clear all installed queries (e.g., recommend_products, k_means, combine_features)
DROP QUERY ALL

-- clear schema and data
DROP GRAPH Product_Recommendation
