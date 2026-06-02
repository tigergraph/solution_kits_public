#!/bin/bash

set -euo pipefail

gsql schema/schema.gsql
gsql loading_job/load_jobs.gsql
bash queries/install_queries.sh
