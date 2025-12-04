# Supply Chain Management (TigerGraph Solution Kit)

The Supply Chain Management solution for TigerGraph delivers a complete,
enterprise-ready graph that models an end-to-end manufacturing and distribution
supply chain. It is built for manufacturers and distributors and mirrors
real-world ERP structures such as **Material Masters**, multi-level **Bills of
Materials (BOMs)**, **Purchase Orders**, **Sales Orders**, **Inventory**,
**Production Batches (SFC)**, **Plants**, **Shipments**, and full batch
genealogy.

Unlike traditional relational warehouses that struggle with deep, recursive
questions, this graph enables real-time, highly connected analytics, including:

- Impact analysis of **plant** or **supplier** failures.
- Full **forward/backward traceability** of production batches.
- Real-time **Available-to-Promise (ATP)**, with optional inventory freshness rules.
- **Country-of-origin** and domestic vs. international sourcing analysis.
- **Demand–supply matching** and identification of bottlenecks or constraints.

By leveraging TigerGraph’s native parallel engine and bi-directional traversals,
analysts, planners, sourcing managers, and risk teams can get instant answers to
complex multi-hop questions, improving agility, resilience, and decision quality
across the supply chain.

---

## Contents

- [Overview](#overview)
- [Features](#features)
- [Repository layout](#repository-layout)
- [Prerequisites](#prerequisites)
- [Quickstart](#quickstart)
- [Working with the graph](#working-with-the-graph)
  - [Query explanations](#query-explanations)
  - [Scalability](#Scalability)

---

## Overview

This solution kit models the **end-to-end flow** of materials and orders across
a manufacturing supply chain:

- **Master data**
  - `Material` and `BOM` for finished goods, subassemblies, and components.
  - `Supplier`, `Customer`, `Plant`, `Nation`, `Region`, `Feature`.
- **Production & genealogy**
  - `SFC_Material` and `SFC_Assembly` represent actual production batches and
    assembly operations.
  - Graph edges capture “produced at”, “used for”, and BOM relationships.
- **Orders & pricing**
  - `Purchase_Order`, `Line_Number` for inbound procurement.
  - `Sales_Order`, `Sales_Order_Item` for outbound customer demand.
- **Inventory & movements**
  - `Inventory_Held` for stock levels by location.
  - `Material_Document_Item` for stock movements and their impact.
- **Shipments & logistics**
  - `Shipment_Doc`, `Shipment_Item`, `Shipping_Doc`, `Delivery_Doc` for
    transportation and fulfillment.
- **Geography & ownership**
  - `Belongs_To`, `is_located_in` edges connect plants, suppliers, and
    customers to `Nation` and `Region`, enabling regional risk and origin
    analysis.

> **Graph name:** This kit creates and uses a graph named `Supply_Chain_Management`.

You can use the included queries for operations, planning, risk, and analytics
— or extend the graph with your own entities, KPIs, and business rules.

---
# Components
This repository includes multiple components:

* `data`         - Realistic sample dataset (CSV files) with master and transactional data.
* `load_jobs`    - Data loading jobs and scripts (supports offline batch and optional AWS S3 loading).
* `meta`         - Solution Kit metadata includes the Insights application.
* `queries`      - Complete set of 13 production-ready GSQL analytical queries.
* `schema`       - Full graph schema definition (vertices, edges, indexes).
* `readme.md`    - This usage guide.
* `setup.sh`     - One-click automated installation script.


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

> **Graph name:** This kit creates and uses a graph named
> `Supply_Chain_Management`.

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

1. **Schema Creation**: Creates the global graph `Supply_Chain_Management` and runs all schema definition files located in the `schema/` folder.

2. **Data Loading**: Executes all loading jobs defined in `load_jobs/` to populate master data (Materials, Plants, BOMs) and transactional data (Purchase Orders, Sales Orders, Inventory, Shipments, SFC batches, etc.).

3. **Query Installation**: Automatically installs the full library of 13 analytical queries from the `queries/` folder.

After the script finishes (typically within minutes), the graph is fully loaded and ready for immediate use in GraphStudio or via REST API.


## Query Execution Order and Explanations
The queries are independent and can be executed in any order for day-to-day analysis. There is no mandatory sequential workflow except when performing inventory simulation or batch allocation.

### Core Operational Queries (run on-demand)
- `product_quantity_sales_order` – Standard Available-to-Promise (ATP): checks if sufficient quantity exists for a Sales Order.
- `datewise_product_availability` – Smart ATP with freshness: only considers inventory updated within the last X months.
- `unfulfilled_orders` – Batch allocation engine: processes a set of Sales Orders and virtually reserves inventory.
- `check_shipment_capacity` – Compares ordered vs shipped quantities to find partially fulfilled items.
- `add_purchase_to_inventory` – Simulates the effect of receiving a Purchase Order on current stock levels.

### Traceability & Risk Queries (recursive – run anytime)
- `explore_BOM` – Explodes a Bill of Materials downstream or traces where-used upstream to any depth.
- `explore_BOM_line` – Traces the actual physical genealogy of a specific batch (SFC) across production and consumption.
- `plant_failure_impact_nodes` – BFS impact analysis: returns all customers, orders, and finished goods affected if a Plant fails.
- `trace_BOM_line_nations` – Calculates the exact percentage of domestic vs international raw materials in a finished good.

### Analytics & Reporting Queries (aggregation – run on-demand)
- `get_biggest_customers` – Top-K customers by ordered quantity (optional date range and nation filter).
- `get_biggest_suppliers` – Top-K suppliers by supplied quantity (optional date range and nation filter).
- `top_k_products_sales_order` – Most demanded finished goods across all Sales Orders.
- `top_k_products_purchase_order` – Most purchased raw/semi-finished materials.

All queries are distributed, highly parameterized (depth, date ranges, top-K, nation filters, etc.), and complete in seconds even on datasets with millions of orders and multi-level BOMs.

## Scalability
The heaviest queries (`explore_BOM`, `explore_BOM_line`, `plant_failure_impact_nodes`, `unfulfilled_orders`) use TigerGraph’s native parallel traversal and recursion engines and scale linearly across the cluster.

For extremely large supply chains (hundreds of millions of SFC instances or deep BOMs):
- Depth/hop limits are built into queries to guarantee predictable runtime.
- When an enormous number of temporary edges is expected (e.g., massive impact analysis), configure the engine to spill edges to disk instead of RAM:

```bash
gadmin config set GPE.EdgeDataMemoryLimit 0
gadmin config apply -y
gadmin restart -y
```

## Mock Data
The data folder is populated with sample data files. These files are crafted for testing and demonstration purposes.
