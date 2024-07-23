# Narratives

Inventory Management is the process of ordering, storing, and using a company's inventory. In retail, manufacturing, and other inventory-intensive sectors, a company's raw materials and finished goods are the core of its business. A shortage of inventory when and where needed can be detrimental and at the same time a large inventory is at risk of spoilage, theft, damage, or shifts in demand. To manage inventory and transport logistics, it is important to understand the quantity of materials or products available in inventory.

Products in inventory management have intricate relationships with various components of the supply chain also having a network of dependencies for each calculation. TigerGraph's ability to model and navigate complex relationships makes it the ideal choice. Querying is also more intuitive and faster with TigerGraph leading to more efficient querying. The large volumes of products, their inventories, along with the other components in a supply chain require a scalable database platform which has the ability to maintain the large data like TigerGraph.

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

1. **Schema Creation**: Initiates the schema creation process with the `schema/create_inventory_management_graph.gsql` script.
2. **Data Loading**: Load data into the schema by running the data loading jobs with the scripts in the `loading_job` folder.
3. **Query Installation**: Completes the setup by installing necessary queries through the `queries/install_queries.sh` script.

## Query Explanations

We have different queries to perform the following tasks:

1. **Available Inventory Measure:** This query shows the available inventory for every product. It also tells us how many inventories a particular product is stored at and the time at which the inventory stock value was last updated. With this we can get a general idea of inventory and make decisions regarding re-stocking the inventory or putting a halt on the manufacturing of products.
2. **Determine Fulfillment of Sales Orders : ** This query determines the stock of product required in each sales order placed by a customer. It then determines the quantity of available stock of the product in the inventory which is used to realise fulfillment of sales orders. If a sales order can be fulfilled, it tells us the result stock in the inventory after fulfillment of sales order.
3. **Impact of Plant Failure on the Components : ** This query gives us the impact that the failure of a plant has. With this query we can keep a track of affected products and inventories and make analysis based on this information.
4. **Top Products in a Sales Order/Purchase Order : ** To maintain inventory levels, it is necessary to know the product that is most required and its required quantity. Among all the sales orders, certain products can most popular and important which should also require maintainance of a certain quantity of these products.
7. ---

## Mock Data

The `data` folder is populated with sample data files. These files are crafted for testing and demonstration purposes.
