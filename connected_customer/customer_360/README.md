# Customer 360 - Financial (TigerGraph Solution Kit)

A TigerGraph solution kit that builds a Customer 360 degree view for financial institutions.

This project provisions a complete graph environment - schema, sample data,
and GSQL queries - to analyze customer behavior and engagement across accounts,
products, and digital touchpoints.

With this kit you can:

- Identify your most engaged customers.
- Find customers who browse products but never apply.
- Spot abandoned applications and the individuals behind them.
- Analyze engagement patterns across loans, credit cards, email, web, and apps.

---

## Contents

- [Overview](#overview)
- [Features](#features)
- [Prerequisites](#prerequisites)
- [Setup Instructions](#setup-instructions)
- [Query Explanations](#query-explanations)
- [Run Example Queries](#run-example-queries)
- [Using Your Own Data](#using-your-own-data)
- [Resetting the Environment](#resetting-the-environment)

---

## Overview

Customer_360 is about consolidating all customer interactions - accounts,
transactions, digital engagement, and product holdings - into a single, 
connected view. Graph databases like TigerGraph are well-suited for this 
because they can traverse deeply connected data (e.g., customers -> sessions -> 
actions -> products) in real time.

This solution kit models a retail banking environment with:

- **Individuals** and their **Accounts**  
- **Products** (Loans and Credit Cards) held by those accounts  
- **Sessions** and **Engagement events** (like web search, product browsing, email,
    device, and application activity)  
- **Contact information** (phone, email, address, and app contact points)

You can use the included queries as building blocks for marketing, risk, 
and analytics use cases, or extend the graph with your own entities and interactions.

---

## Features

- **Pre-built TigerGraph schema**  
  Vertices and edges for Individuals, Accounts, Contact Points, Sessions, 
  and Engagement events, defined in `schema/1_create_schema.gsql`.

- **Sample Customer 360 dataset**  
  Mock CSV data for individuals, accounts, and sessions is stored in the data/
  directory for reference and visualization. At runtime, the application 
  actually loads this data from a public S3 bucket.

- **End-to-end loading job**  
  A single loading job in `loading_job/load_data.gsql` that:
  - Defines a data source pointing at S3.
  - Loads vertices and edges from three CSV files:
    - `Session.csv`
    - `Account_Info.csv`
    - `Individual_Info.csv`

- **Curated query library**  
  Example GSQL queries in `queries/` that cover:
  - Engagement analysis (top-k engaged individuals, never-engaged customers).
  - Application funnel (started vs submitted vs never applied).
  - Product interest and email engagement by product.
  - Product holdings by account.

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

This script will:
* Create the Customer_360_Financial graph and schema by defining all the
  vertices, edges and their attributes with the command:
  ```bash

  gsql schema/1_create_schema.gsql
  ```

* Loads all the data from TigerGraph's public s3 bucket using the command:
  ```bash

  gsql loading_job/load_data.gsql
  ```

* Installs all the queries using another shell script located in:
```bash
  queries/install_queries.sh

```
  This script runs through all the queries in the repository and installs them
  one by one.

* To check if all the queries have run successfully, please run the following
  command:
  ```bash
  gsql -g Customer_360_Financial "SHOW QUERY *"
  ```

You should see entries such as Individuals_K_Most_Engagement, Application_Starts,
Customers_No_Engagement, Email_Engagement_By_Product, and others.


## Query Explanations

This solution kit includes several pre-built queries. Below are the most useful
queries and what you can get from each of them, grouped by business
purpose.
### 1. Engagement Information


**Individuals_K_Most_Engagement(k)**  
Returns the top *k* most engaged individuals based on all of their session
activities. Use this to quickly identify your most active customers for VIP
programs, targeted campaigns, or deeper segmentation, across every digital
touchpoint captured in the graph.

---

**Customers_With_Sessions**  
Returns all individuals who have created at least one session. This effectively
gives you your "digitally active" customer population and can be used to
segment customers into active versus inactive, or to measure adoption of your
digital channels over time.

---

**Customers_No_Engagement**  
Returns individuals who have never created a session and therefore have no
recorded digital engagement. This is a useful starting point for activation
campaigns, outreach, or branch-based follow-ups to encourage adoption of
online or mobile banking services.

---
### 2. Potential Sale Opportunities

**Individuals_No_Application**  
Returns individuals who have shown interest (for example, browsing products or
searching) but have never started an application. This is ideal for identifying
warm leads who may need a nudge, clearer information, or a simplified process
to move from research to application.

---

**Application_Starts**  
Returns individuals who have started but not submitted an application. This
represents abandoned applications and is useful for recovery campaigns, UX
diagnostics, and understanding friction points in your onboarding funnel across
products such as loans or credit cards.

---

**Application_Submissions**  
Returns individuals who have started and successfully submitted at least one
application. You can use this as a "converted" cohort, analyze their profiles
and behaviors, or compare them against abandoned-application segments to
understand which attributes or journeys correlate with successful completion.

---
### 3. Channel & Product Engagement

**Individuals_Product_Browse**  
Returns individuals who have browsed one or more products during their
sessions. This gives you a population of customers actively looking at your
offerings, which can be sliced further by product type or combined with
holding data to spot cross-sell and up-sell opportunities.

---

**Individual_WebSearch**  
Returns individuals who have engaged via web search around your products or
services. This can help you understand which customers are researching more
deeply, evaluate search-driven campaigns, or combine with application data to
see how search behavior correlates with eventual conversion.

---

**Email_Engagement_Accounts**  
Returns accounts associated with individuals who have engaged via email. This
lets you move beyond open/click metrics at the individual level and see which
accounts (often households or relationships) are actually interacting with your
email campaigns, supporting more accurate relationship-level marketing and
measurement.

---

**Email_Engagement_By_Product**  
Returns email engagement rates broken down by product type, such as loan types
or card categories. You can use this to compare how well email performs across
different products, identify under-engaged product lines, and prioritize where
to adjust messaging, targeting, or channels for better response.

---
This is a good starting point for product-level channel performance analysis.

## Run Example Queries

After the setup is complete and the data is loaded, you can run example
queries to validate that everything is working correctly.

The graph name is `Customer_360_Financial` and that you are running them
from a shell where the `gsql` command is available.

### Example: Top-K Most Engaged Individuals

Find the top 10 individuals by total engagement (based on their session
actions):

```bash
gsql -g Customer_360_Financial "RUN QUERY Individuals_K_Most_Engagement(10)"
```

## Using Your Own Data

By default, this solution kit loads **mock data** from a TigerGraph-hosted 
public S3 bucket, using the data source and loading job defined in 
`loading_job/load_data.gsql`. The three CSV files it loads are:

- `Session.csv`
- `Account_Info.csv`
- `Individual_Info.csv`

If your data lives in cloud storage or another external system 
(for example, Amazon S3, Google Cloud Storage, Azure Blob Storage, or a data warehouse), 
you can keep the `CREATE DATA_SOURCE` pattern from the sample and adapt it to your environment.

If your data is stored on the TigerGraph server's local filesystem instead, you can
skip `CREATE DATA_SOURCE` entirely and point `DEFINE FILENAME` directly to your local paths.

TigerGraph supports multiple loading options. For detailed, up-to-date examples,
please refer to the official documentation:

- **Data loading overview** - supported sources and general workflow  
  https://docs.tigergraph.com/tigergraph-server/current/data-loading/data-loading-overview

- **Data loading entry page** - index of all loading methods (local files, cloud storage, warehouses, Spark, etc.)  
  https://docs.tigergraph.com/tigergraph-server/current/data-loading/

- **Load data from cloud storage** - step-by-step guide for Amazon S3, Google Cloud Storage, and Azure Blob Storage  
  https://docs.tigergraph.com/tigergraph-server/current/data-loading/load-from-cloud

At a high level, the steps are:

1. For cloud or external systems, define a `DATA_SOURCE` object that matches your storage system and credentials.  
   For local files on the TigerGraph server, you can omit `DATA_SOURCE`.
2. Update the `DEFINE FILENAME` lines in `load_all` so they point to your cloud URIs
3. Keep the `LOAD` blocks the same unless your column structure changes and if it does,
adjust the `VALUES(...)` mappings so each vertex/edge attribute receives the correct column.

Once those changes are in place, you can reload your data with:

```bash
gsql loading_job/load_data.gsql
```


## Resetting the Environment

Sometimes you'll want to wipe the graph data and start fresh - for example, when
switching to a new dataset or after updating the schema and loading logic.

This repository provides a utility query to delete all data, and a separate
reset script for more advanced workflows.

>  **Warning**  
> All of the commands in this section permanently delete data.  
> Use them only in development or when you are sure you want to clear the graph.

### 1. Clear all data using `delete_all.gsql`

The file `queries/delete_all.gsql` defines a GSQL query named `delete_all()` that
removes all vertices and edges from the `Customer_360_Financial` graph.

Under the hood it uses the GSQL `DELETE` statement, which cascades deletions:
when a vertex is deleted, all incident edges are removed automatically.

To use it:

1. **Ensure the query is installed**

   Normally `queries/install_queries.sh` installs all queries, including
   `delete_all`. If you need to (re)install just this one:

   ```bash
   gsql -g Customer_360_Financial queries/delete_all.gsql
    ```

2. **Run the delete query**

Once `delete_all()` is installed, run it to clear all vertices and edges:

```bash
gsql -g Customer_360_Financial "RUN QUERY delete_all()"
```


After this completes, the **schema and queries remain**, but **all data** has been
removed.

---

### 2. Full reset using the `reset` script

If you need a complete reset of the solution kit - not just data, but also the
loading job, data source, queries, and the graph definition - you can use the
`reset/reset.gsql` script.

This script performs the following operations on `Customer_360_Financial`:

```gsql
USE GRAPH Customer_360_Financial

-- data loading job & data source
DROP JOB load_all
DROP DATA_SOURCE s1

-- clear all installed queries
DROP QUERY ALL

-- clear schema and data
DROP GRAPH Customer_360_Financial
```

