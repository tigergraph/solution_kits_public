#!/bin/bash

set -euo pipefail

gsql schema/schema.gsql
gsql loading_job/load_jobs.gsql
. queries/install_queries.sh
