# Narratives

Cybersecurity is a crucial aspect of big organizations. Enterprises have their own data centers and their own network infrastructure involving a lot of devices. Cyberattacks and other incidents can lead to issues such as data breach, corrupted files, and loss of data, resulting in billions of dollars lost each year. One aspect that can help with detecting those attacks and other incidents is to gain a better understanding of the network infrastructure of your organization.

TigerGraph allows you to connect data from different sources and load data in scale of terabytes into TigerGraph. With visualizations in TigerGraph, users can gain a better visibility of the platform by seeing different components and the topology of their Network Infrastructure. Different graph algorithms can be run at scale and allows for discovery of related incidents and events based on the device topology close to real-time.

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

1. **Schema Creation**: Initiates the schema creation process with the `schema/create_network_infrastructure_graph.gsql` script.
2. **Data Loading**: Load data into the schema by running the data loading jobs with the scripts in the `loading_job` folder.
3. **Query Installation**: Completes the setup by installing necessary queries through the `queries/install_queries.sh` script.

## Query Explanations

We have different queries to perform the following tasks:

1. **Topology Visualization**: Explore the topology of the devices in the current dataset. There are multiple queries in this group that are suitable for different visualizations. The topology can be shown starting from router all the way down to the server, or it can be shown downstream, starting from other vertex like a router or switch.

2. **Statistics**: Provide more statistics into the current network infrastructure. For instance, we can find top devices with highest amount of alerts or incidents.

3. **Device Failure Impact Visualization**: Provide visualizations for a potential single point of failure. If one device along the path fails, we want to know if it's possible for other devices downstream to fail as well. The criteria for potential failed device is if there is no path from that device back to the working router.

4. **Unsecure Server Visualization**: Provide visualizations of unsecured servers where it is possible to go from the router to the server without passing through the hardware firewall.

5. **Incident Impact**: Find the impact of an incident based on the topology of the device within a specified radius.

6. **Events Filtering**: Find the events based on some filters, like the device that is impacted by the event and the time range that the event occurs.

7. **Find Potential Incidents that Cause an Event**: Find the potential source or cause of an event based on the connection of the different devices. The source or cause of the event has to be an Incident, although this can be changed.

8. **Find Potential Events that Got Affected by an Incident**: Find the potential events that are caused by the input incident based on the connections of the different devices.

## Mock Data

The `data` folder is populated with sample data files. These files are crafted for testing and demonstration purposes.


## Insights Application

We have provided an insights application called "Network Infrastructure Insights". The applications provided the users with an intuitive view of the information in the graph.

There are currently 4 pages in the Insights Application :
- Network Infrastructure Topology Exploration
- Network Infrastructure Topology Analysis
- Event Visualizations
- Event Causes Visualizations
