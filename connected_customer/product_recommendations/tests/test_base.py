import pytest
import os

class TestBase:
    """
    A class for testing graph schema
    """
    def test_conn(self, tg_conn, graphname):
        """
        Pings the TigerGraph Database to check if the connection has been correctly set up
        """
        
        response = tg_conn.echo()
        assert response == "Hello GSQL", "Did not successfully connect to TigerGraph"


    def test_create_load_data_job(self, tg_conn, loading_job_path):
        """
        Creates loading job, requires a loading job that does not define the file path or run the loading job as that is done by test_data_load
        """
        tg_conn.gsql("DROP DATA_SOURCE *")
        # Create Graph with Schema File
        with open(loading_job_path, 'r') as file:
            gsql_cmd = file.read()
        
        try:
            resp = tg_conn.gsql(gsql_cmd)
        except:
            pytest.fail("Loading job failed")

    def test_query_upload(self, graphname, tg_conn, query_data):
        """
        Upload all queries from the queries folder
        """

        use_graph_str = "USE GRAPH {}".format(graphname)
        for filename in os.listdir(query_data["query_dir"]):
            query_file = os.path.join(query_data["query_dir"], filename)
            if query_file == "queries/install_queries.sh":
                continue
            print(query_file)
            with open(query_file, 'r') as file:
                gsql_cmd = file.read()
            
            print(tg_conn.gsql(use_graph_str + " " + gsql_cmd))
        
        # Install Queries
        print(tg_conn.gsql(use_graph_str + " INSTALL QUERY ALL"))


        # Check if returned install queries match expected value
        res = tg_conn.getInstalledQueries()
        assert list(res.keys()).sort() == query_data["endpoints"].sort()
