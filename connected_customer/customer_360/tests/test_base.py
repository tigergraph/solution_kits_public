import pytest
import os

class TestBase:
    """
    A class for testing graph schema
    """
    def test_conn(self, tg_conn):
        """
        Pings the TigerGraph Database to check if the connection has been correctly set up
        """
        
        response = tg_conn.echo()
        assert response == "Hello GSQL", "Did not successfully connect to TigerGraph"

    def test_get_vertices(self, tg_conn, all_vertices):
        """
        Checks all vertices loaded into the schema correctly
        """

        response = tg_conn.getVertexTypes()
        assert response.sort() == list(all_vertices.keys()).sort(), "Vertices did not load correctly"

    def test_get_edges(self, tg_conn, all_edges):
        """
        Check all edges loaded into schema correctly
        """

        response = tg_conn.getEdgeTypes(force=True)
        assert response.sort() == list(all_edges.keys()).sort(), "Edges did not load correctly"

    # def test_create_load_data_job(self, tg_conn, loading_job_path, graphname):
    #     """
    #     Creates loading job, requires a loading job that does not define the file path or run the loading job as that is done by test_data_load
    #     """
    #     # Create Graph with Schema File
    #     with open(loading_job_path, 'r') as file:
    #         gsql_cmd = file.read()
        
    #     try:
    #         print(tg_conn.gsql(gsql_cmd))
    #     except:
    #         pytest.fail("Loading job failed")

    def test_query_upload(self, graphname, tg_conn, query_data):
        """
        Upload all queries from the queries folder
        """

        use_graph_str = "USE GRAPH {}".format(graphname)
        for filename in os.listdir(query_data["query_dir"]):
            query_file = os.path.join(query_data["query_dir"], filename)
            with open(query_file, 'r') as file:
                gsql_cmd = file.read()
            tg_conn.gsql(use_graph_str + " " + gsql_cmd)
        
        # Install Queries
        tg_conn.gsql(use_graph_str + " INSTALL QUERY ALL")

        # Check if returned install queries match expected value
        res = tg_conn.getInstalledQueries()
        assert list(res.keys()).sort() == query_data["endpoints"].sort()
