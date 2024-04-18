# Narratives
Entity Resolution is the cornerstone of our approach to addressing the challenges posed by the vast array of data in today's interconnected digital landscape. Specifically tailored to the Connected Customer use-case, our Entity Resolution solution excels at accurately identifying and linking entities across disparate datasets, focusing on Personally Identifiable Information (PII) such as email addresses, phone numbers, and physical addresses. By seamlessly integrating PII from various sources, businesses can create a unified view of each customer. This comprehensive understanding empowers organizations to personalize marketing campaigns, tailor product recommendations, and optimize customer service interactions, fostering stronger customer relationships and driving business success.

# Components
This repository includes multiple components:

- `data` - Sample data.
- `load_jobs` - Scripts for data loading tasks.
- `meta` - Solution Kit metadata.
- `queries` - Collection of GSQL queries.
- `schema` - Definition of database schema.
- `readme.md` - This usage guide.
- `setup.sh` - Automated setup script.

# Instructions

The `setup.sh` script is designed to streamline the initial setup process by sequentially executing the following steps:

1. **Schema Creation**: Initiates the schema creation process with the `schema/add_to_er_graph.gsql` script.
2. **Data Loading**: Load data into the schema by running the data loading jobs with the `loading_job/load_data_to_er_graph.gsql` and `loading_job/load_hash_to_er_graph.gsql` scripts.
3. **Query Installation**: Completes the setup by installing necessary queries through the `queries/install_queries.sh` script.

## Installation Note for Queries

When installing the queries there is a **query** that require special attention:

- `match_entities`

This query has weights for each PII attribute and threshold parameters used by the weighted WCC matching process.  

  - FLOAT customer_has_birthdate_weight = 0.2
  - FLOAT customer_has_email_address_weight = 0.2
  - FLOAT customer_has_name_weight = 0.2
  - FLOAT customer_has_phone_weight = 0.2
  - FLOAT customer_has_std_city_weight = 0.2
  - FLOAT customer_has_std_postcode_weight = 0.2
  - FLOAT customer_has_std_state_weight = 0.2
  - FLOAT customer_has_std_street_address_weight = 0.2
  - FLOAT customer_has_tax_id_number_weight = 0.2
  - FLOAT customer_has_source_customer_id_weight = 0.2
  - FLOAT threshold = 1.0

When an Entity matches another Entity through shared PII attribute(s) the respective weight(s) will accumulate and any accumulated weights equal or over threshold is considered a match. For example if tax id has a weight of 1.0 and the threshold is 1.0 then any single matching tax id between any Entities will cause those respective Entities to be put into the same Connected_Component community. If tax id has a weight of 0.5 and threshold is 1.0 then it would require at least two shared tax ids between any Entities to match etc. Default weights and thresholds are assigned to these queries but should be adapted if there are different business rules for matching required to satisfy.

## Query Execution Order and Explanations

### Step 1: Insert Edges between Matching Entities

After loading historical Entity and PII data and configuring wcc weights for matching run `match_entities` to perform matching on the entire graph.

### Step 2: Form Communities

Run `unify_entities` to associate all matched Entities from Step 1 into a Connected_Component community.

Subsequent queries can be run following the completion of the aforementioned two.

## Mock Data

The `data` folder is populated with sample data files. These files are crafted for testing and demonstration purposes.