# Network Infrastructure – Cybersecurity (TigerGraph Solution Kit)

Cybersecurity is a crucial aspect of large organizations. Enterprises operate
their own data centers and network infrastructure involving many different
devices. Cyberattacks and other incidents can lead to issues such as data
breaches, corrupted files, and loss of data — resulting in billions of
dollars lost each year. One key capability for detecting and responding to
these threats is a deep understanding of your organization’s network
infrastructure and how devices are connected.

TigerGraph allows you to connect data from multiple sources and load data
at terabyte scale. With TigerGraph visualizations, users can see the
topology of their network infrastructure, understand how components relate,
and run graph algorithms at scale to discover related incidents and events
based on device topology in near real time.

This solution kit provisions a complete graph environment — schema, sample
data, and GSQL queries — to help you:

- Visualize router–firewall–switch–server topologies.
- Identify single points of failure and the blast radius of device failures.
- Trace incidents and alerts through network paths and time.
- Find unsecured routes and devices with frequent alerts and incidents.

---

## Contents

- [Overview](#overview)
- [Features](#features)
- [Repository layout](#repository-layout)
- [Prerequisites](#prerequisites)
- [Quickstart](#quickstart)
- [Working with the graph](#working-with-the-graph)
  - [Query explanations](#query-explanations)
  - [Insights application](#insights-application)

---
## Overview

Modern enterprises operate complex on-premise and hybrid data centers with
routers, firewalls, switches, and servers forming intricate topologies.
Cyber attacks, misconfigurations, and hardware failures can cascade across
these networks, causing outages, data loss, and service disruptions.

Graph databases like TigerGraph are well-suited for this type of analysis:
they can represent topology, events, alerts, and incidents as a connected
model and traverse it in real time. This solution kit combines:

- **Network devices**  
  A generic `Device` vertex plus specialized device types:
  `Router`, `Firewall`, `Switch`, and `Server`.

- **Events, alerts, and incidents**  
  `Event`, `Alert`, and `Incident` vertices with associated classification
  vertices (`Event_Type`, `Alert_Type`, `Incident_Type`) to capture what
  happened and how it was categorized.

- **Time hierarchy**  
  A time dimension for temporal analysis and visualization:
  `Time_Year`, `Time_Date_Month`, `Time_Date`, `Time_Date_Hour`,
  `Time_Date_Minute`.

- **Topology and connectivity**  
  `Connect_To` edges between devices and impact/causal relationships such as:
  `Impacts`, `Linked_With_Alert`, `Linked_With_Incident`, `From_Device`,
  `To_Device`, plus relationships along the time hierarchy
  (`Has_Minute`, `Has_Hour`, `Has_Date`, `Has_Month`, `Has_Year`).

You can use the included queries as building blocks for operations,
security analysis, and incident investigation — or extend the graph with
your own device types, log sources, or analytics.

> **Graph name:** This kit creates and uses a graph named `Network_Infrastructure`.

---
# Components

This repository includes multiple components:

- `data` - Sample data.
- `load_jobs` - Scripts for data loading tasks.
- `meta` - Solution Kit metadata - includes a TG Insights application.
- `queries` - Collection of GSQL queries.
- `schema` - Definition of database schema.
- `readme.md` - This usage guide.
- `setup.sh` - Automated setup script.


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
> `Network_Infrastructure`.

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
