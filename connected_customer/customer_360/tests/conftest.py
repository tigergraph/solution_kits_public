import pytest
import pyTigerGraph as tg
import json
import pathlib
import os
import shutil
from dotenv import load_dotenv

# Load Env Variables
load_dotenv()

def pytest_addoption(parser):
    parser.addoption("--drop", action="store", default="True")
    parser.addoption("--global_schema_path", action="store", default="../library/schema/")
    parser.addoption("--loading_job_path", action="store", default="loading_job/")


def drop_graph(conn = None, graphname = None):
    """ Drops everything from the instance

    Args:
        connection:
            TigerGraph Connection 
    """
    # Drop everything
    print("\n Dropping Graph {}".format(graphname))
    conn.gsql(""" USE GLOBAL
        DROP ALL """)
    print("\n Graph {} Dropped".format(graphname))

# Loads graphname from env and returns it
@pytest.fixture(scope="session")
def graphname():
    graphname = os.getenv("graphname")
    return graphname


@pytest.fixture(scope="session")
def tg_conn(pytestconfig, graphname):
    """
    A fixture to create the TigerGraph "connection"

    Returns:
        REST APIs to communicate with TigerGraph Database

    """

    # Load Env Variables and Schema File Path
    hostName = os.getenv("hostName")
    userName = os.getenv("userName")
    password = os.getenv("password")

    global_schema_file = os.path.join(pytestconfig.getoption("global_schema_path"),os.listdir(pytestconfig.getoption("global_schema_path"))[0])
    local_schema_file = os.path.join("schema/", os.listdir("schema/")[0])

    # Establish Connection
    conn = tg.TigerGraphConnection(host=hostName, username=userName, password=password)

    # Create Graph with Schema File
    for f in [global_schema_file, local_schema_file]:
        with open(f, 'r') as file:
            gsql_cmd = file.read()
        
        # In case Graph already exists this will fail silently 
        try:
            conn.gsql(gsql_cmd)
        except:
            pass
        
    # Add Graph Name
    conn.graphname = graphname

    # Create token and attach token 
    conn.apiToken = conn.getToken(conn.createSecret())

    yield conn
    # print("Drop option is ", pytestconfig.getoption("--drop"))
    if pytestconfig.getoption("--drop")=="True":
        drop_graph(conn)

# SCHEMA FIXTURES
##############################

@pytest.fixture(scope="function")
def all_vertices():
    vertices = {'Community': 0 , 'Address': 999, 'City': 735, 'Merchant': 693, 'State': 50, 'Zipcode': 962, 'Payment_Transaction': 860141, 
                'Card': 999, 'Merchant_Category': 14, 'Party': 1692, 
                'Phone': 999, 'Email': 997, 'IP': 999, 'Device': 999, 'ID': 999, 'Full_Name': 997, 'DOB': 989, 'Concept': 0}
    return vertices

@pytest.fixture(scope="function")
def all_edges():
    edges = {'Merchant_Merchant': 0, 'Merchant_Receive_Transaction': 860141, 'Card_Send_Transaction': 860141, 'Card_Card':0, 
            'Merchant_Assigned':700, 'Is_SubCategory':0, 'Has_Interaction_With_Merchant':406019, 'Has_Address':999, 'Is_Merchant':693, 
            'Party_Has_Card':999, 'Has_Phone':999, 'Has_Email':999, 'Has_Community':0, 
            'Has_ID':999, 'Has_IP':999, 'Has_Device':999, 'Assigned_To':1966, 'Located_In':1794, 
            'Has_DOB':1003, 'Has_Full_Name':1001, 'DESCRIBES': 0, 'IS_CHILD_OF': 0}
    return edges

# LOAD DATA FIXTURES
####################
@pytest.fixture(scope="session")
def loading_job_path(request):
    return os.path.join(request.config.getoption("--loading_job_path"),os.listdir(request.config.getoption("--loading_job_path"))[0])

# QUERY FIXTURES
#####################
@pytest.fixture(scope="function")
def query_data(graphname):
    query_dir = 'queries/'
    endpoint_fmt = "GET /query/{}/".format(graphname)
    query_endpoints = []
    # create query endpoints
    for filename in os.listdir(query_dir):
        query_endpoint = endpoint_fmt+os.path.splitext(filename)[0]
        query_endpoints.append(query_endpoint)

    return {'query_dir': query_dir, 'endpoints': query_endpoints}


###################
# SET UP TESTING ORDER
###################    
def pytest_collection_modifyitems(items):
    """Modifies test items in place to ensure test classes run in a given order."""
    CLASS_ORDER = ["TestBase","TestSchema", "TestData", "TestQueries"]
    class_mapping = {item: item.cls.__name__ for item in items}

    sorted_items = items.copy()
    # Iteratively move tests of each class to the end of the test queue
    for class_ in CLASS_ORDER:
        sorted_items = [it for it in sorted_items if class_mapping[it] != class_] + [
            it for it in sorted_items if class_mapping[it] == class_
        ]
    items[:] = sorted_items

