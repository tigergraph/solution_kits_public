# Entitiy Resolution (ER) and Know Your Customer (KYC)
This solution kit provides a comprehensive graph-based approach to Entity Resolution (ER)
and Know Your Customer (KYC) compliance. It enables the creation of a Single Customer 
View (SCV) by linking scattered records through weighted attribute matching, 
detecting fraud rings in real-time, and generating powerful graph features for
downstream machine learning models.

---

## Contents

- [Overview](#overview)
- [Components](#components)
- [ML Features](#ml-features-er-derived-features-for-risk-scoring)
- [Instructions](#instructions)
  - [Setup and Installation](#setup-and-installation)
  - [Query Execution Order and Explanations](#query-execution-order-and-explanations)

---

## Overview

Accurate **Entity Resolution (ER)** is the foundation of effective Know Your Customer (KYC) compliance and financial crime detection. Traditional systems often fail to link scattered customer records, leading to gaps in risk profiles. This TigerGraph solution addresses this by:

* **Establishing a Single Customer View (SCV):** By clustering all PII-linked records (via the **`Same_As`** edge) into a single **`Connected_Component`**, the solution creates an authoritative view of the customer, crucial for compliance.
* **Weighted Weakly Connected Components (WCC):** We use an approximate **weighted matching algorithm** where shared attributes (Email, Phone, Name, etc.) contribute a customizable **score** to the total match. This provides a high-fidelity, tunable mechanism for linking parties.
* **Real-Time Fraud Linkage:** Any new Party is instantly matched against existing entities using `incremental_party_match`. If a match is found and the existing entity belongs to a component linked to a known fraudulent party, the new entity is immediately flagged, drastically reducing risk exposure.
* **Feature Engineering for Downstream ML:** The resulting `Connected_Component` structure allows for powerful feature extraction, providing machine learning models with metrics like "Count of Parties in Component" or "Shortest Path to Known Fraudulent Party."

***

## Components

This repository is structured to provide a comprehensive, ready-to-deploy graph solution.

| Component | Description |
| :--- | :--- |
| `Schema` | Definition of the database schema, focusing on the **`Party`** vertex, PII, and the `Connected_Component` structure (18 core vertices). |
| `Queries` | A collection of **GSQL queries** for matching, unification, feature engineering, and real-time lookup. |
| `Mock Data` | Sample data for Party, PII, and relationship loading. |
| `Loading Jobs` | Two loading jobs: one for cloud integration and the other for on-prem local deployment. |
| `README.md` | This usage guide. |
| `setup.sh` | Automated setup script for schema creation, loading, and query installation. |

***

##  ML Features: ER-Derived Features for Risk Scoring

The structure created by the Entity Resolution process generates powerful features for risk scoring and identifying high-risk entities.

1.  **Community Size :**
    * **Feature:** The total count of **`Party`** vertices belonging to the same **`Connected_Component`**.
    * **Insight:** Larger components may indicate potential fraud rings, as numerous distinct records share PII/attributes.
    * **Query Source:** `batch_party_cc_features` or `get_party_cc_features`.

2.  **Shortest Path Length to Fraud:**
    * **Feature:** The shortest path length from a given **`Party`** or **`Connected_Component`** to any known **fraudulent Party** (`Party.is_fraud = 1`).
    * **Insight:** Direct proximity (short path) is a primary risk metric for linkage analysis.
    * **Query Source:** `batch_party_distance_and_path` or `distance_and_path_to_fraud_party`.

3.  **PII Overlap Count:**
    * **Feature:** The accumulated weighted score of matching PII attributes (Full Name, DOB, Email, etc.) between a target Party and other Parties in the graph.
    * **Insight:** Quantifies the **strength** and **type** of common links that resulted in the entity match.
    * **Query Source:** Calculated within `incremental_party_match` and `match_party_entities`.

4.  **PII Multi-Party Degree:**
    * **Feature:** The out-degree of a critical PII vertex (e.g., `Email`, `Phone`) that is shared by multiple distinct parties.
    * **Insight:** High-degree PIIs (like an IP address used by many accounts) are strong indicators of shared risk or a single fraud operation.

5.  **Linked Asset Count:**
    * **Feature:** The number of unique `Account`, `Card`, and `Application` vertices linked to the Party's **`Connected_Component`**.
    * **Insight:** Assesses the total scope and exposure of the consolidated customer view.

***

## Instructions

### Setup and Installation

1.  **Schema Creation:** Run the general schema creation script, followed by the specific ER/KYC schema script.
2.  **Data Loading:** Load data into the schema by running the data loading job script (`local_loading_job.gsql`).
3.  **Query Installation:** Install all **15 GSQL queries** by executing the `install_queries.sh` script.

### Query Execution Order and Explanations

The solution requires a sequential execution of the batch queries to populate the core ER structure.

#### Step 1: Graph Cleanup (Maintenance)

*(Optional, but highly recommended before a fresh batch run)*

| Query | Purpose |
| :--- | :--- |
| **`delete_all_party_cc_connections`** | Deletes old `Entity_In_Ring` edges to clear previous clustering results. |
| **`delete_unused_cc_nodes`** | Removes `Connected_Component` vertices that no longer link to any `Party`. |

#### Step 2: Batch Entity Resolution (Matching and Unification)

This is the core process to establish the links and the clusters.

| Query | Purpose | Resulting Edges/Vertices |
| :--- | :--- | :--- |
| **`match_party_entities`** | Calculates the weighted similarity score between all potential Party pairs and inserts the **`Same_As`** edge if the score exceeds the `threshold`. | Inserts **`Same_As`** edges |
| **`unify_party_entities`** | Runs the Connected Components algorithm based on all existing `Same_As` edges. | Creates **`Connected_Component`** vertices; Inserts **`Entity_In_Ring`** edges |

#### Step 3: Feature Engineering (Batch Calculation)

These queries run after Step 2 is complete. They calculate the ML features and output the results.

| Query | Purpose | Output/Target |
| :--- | :--- | :--- |
| **`batch_party_cc_features`** | Calculates structural features (e.g., CC size) for every Party in the graph. | Writes results to output file. |
| **`batch_party_distance_and_path`** | Finds the shortest path and minimum distance from all parties to known fraud (`Party.is_fraud = 1`). | Writes results to output file. |
| **`output_party_cc_to_file`** | Exports the final Party-to-Connected\_Component mapping. | Writes mapping to CSV file. |

#### Step 4: Real-Time / Incremental Queries

These queries are used for real-time lookups and transactional updates.

| Query | Purpose | Type |
| :--- | :--- | :--- |
| **`incremental_party_match`** | Inserts a new Party and attempts to match it to an existing `Connected_Component`. | Real-Time Insert/Match |
| **`incremental_party_unify`** | Creates a new `Connected_Component` for a Party that did not match any existing component. | Real-Time Unification |
| **`set_party_fraud_status`** | Updates the `is_fraud` attribute for a given Party. | Real-Time Update |
| **`get_party_cc_features`** | Retrieves pre-computed features for a single Party. | Real-Time Lookup |
| **`distance_and_path_to_fraud_party`** | Retrieves the path to fraud for a single Party. | Investigation/Lookup |
| **`find_shared_piis_of_two_parties`** | Finds the specific PII attributes that connect any two parties. | Investigation/Lookup |

