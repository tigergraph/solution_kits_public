# Narratives

[Temp Placeholder]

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
2. **Data Loading**: Load data into the schema by running the data loading jobs with the scripts in the `loading_job` and `loading_job` folder.
3. **Query Installation**: Completes the setup by installing necessary queries through the `queries/install_queries.sh` script.

## Main Queries

[Temp Placeholder]

### Additional Queries

[Temp Placeholder]

## Mock Data

The `data` folder is populated with sample data files. These files are crafted for testing and demonstration purposes.
