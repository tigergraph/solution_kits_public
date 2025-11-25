# Narratives
The Supply Chain Management solution for TigerGraph delivers a complete, enterprise-ready property graph that models an end-to-end manufacturing and distribution supply chain. Built for manufacturers and distributors, it accurately reflects real-world ERP structures — Material Masters, multi-level Bills of Materials (BOMs), Purchase Orders, Sales Orders, Inventory, Production Batches (SFC), Plants, Shipments and full genealogy.

Unlike traditional relational data warehouses that struggle with deep recursive questions, this graph enables real-time, highly connected analytics that were previously slow or impossible: impact analysis of plant/supplier failures, full forward/backward traceability of batches, real-time Available-to-Promise (ATP) with freshness rules, country-of-origin compliance, demand-supply matching, and bottleneck identification. By leveraging TigerGraph’s native parallel graph engine and bi-directional edges, analysts, planners, sourcing managers, and risk teams gain instant answers to complex multi-hop questions, dramatically improving agility, resilience, and decision quality across the supply chain.

# Components
This repository includes multiple components:

* `data`         - Realistic sample dataset (CSV files) with master and transactional data.
* `load_jobs`    - Data loading jobs and scripts (supports offline batch and optional AWS S3 loading).
* `meta`         - Solution Kit metadata.
* `queries`      - Complete set of 13 production-ready GSQL analytical queries.
* `schema`       - Full graph schema definition (vertices, edges, indexes).
* `readme.md`    - This usage guide.
* `setup.sh`     - One-click automated installation script.

# Instructions
The `setup.sh` script is designed to streamline the initial setup process by sequentially executing the following steps:

1. **Schema Creation**: Creates the global graph `Supply_Chain_Management` and runs all schema definition files located in the `schema/` folder.

2. **Data Loading**: Executes all loading jobs defined in `load_jobs/` to populate master data (Materials, Plants, BOMs) and transactional data (Purchase Orders, Sales Orders, Inventory, Shipments, SFC batches, etc.).

3. **Query Installation**: Automatically installs the full library of 13 analytical queries from the `queries/` folder.

After the script finishes (typically within minutes), the graph is fully loaded and ready for immediate use in GraphStudio or via REST API.

```bash
git clone <your-repository-url>
cd Supply_Chain_Management_TigerGraph
chmod +x setup.sh
./setup.sh
```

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
