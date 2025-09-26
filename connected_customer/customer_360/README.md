# Narratives

Customer 360 allows financial institutions to gain a comprehensive view of each customer's interactions, preferences, and needs across all touchpoints. Tigergraph can connect data silos across an institution such as banking transactions, online interactions, customer service inquiries, and social media engagements.

The Customer 360 platform provides valuable insights for targeted product offerings. Additionally, it fosters stronger customer relationships, improves retention rates, and ultimately drives profitability through increased customer satisfaction and loyalty.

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

1. **Schema Creation**: Initiates the schema creation process with the `schema/1_create_schema.gsql` script.
2. **Data Loading**: Load data into the schema by running the data loading jobs with the `loading_job/load_data.gsql` scripts.
3. **Query Installation**: Completes the setup by installing necessary queries through the `queries/install_queries.sh` script.

## Query Explanations

We have different queries to perform the following tasks:

1. **Engagement Information**: Find accounts and customers that have the most engagement. There are multiple queries that allow the user to find accounts and individuals with certain engagement patterns. There are also queries to identify accounts with the most engagement and a breakdown of engagement based on the holding of loans and credit cards.

2. **Find Potential Sale Opportunities**: Find accounts and individuals who have been searching for products or browsing your product offering. Find individuals who have started an application but never finished it and what their account profile looks like.

3. **Find Customer Engagement Patterns**: Find accounts and individuals and identify their engagement patterns and customer's that have never engaged before.

## Mock Data

The `data` folder is populated with sample data files. These files are crafted for testing and demonstration purposes.
