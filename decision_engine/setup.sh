#!/bin/bash

set -euo pipefail

gsql library/schema/decision_engine_core_schema.gsql
gsql schema/create_decision_engine_graph.gsql
gsql loading_job/load_jobs.gsql
bash queries/install_queries.sh
