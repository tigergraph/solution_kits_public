# Windows-friendly Decision Engine setup (requires gsql on PATH / TGCloud remote gsql).
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "1/4 Library schema..."
gsql library/schema/decision_engine_core_schema.gsql

Write-Host "2/4 Create graph..."
gsql schema/create_decision_engine_graph.gsql

Write-Host "3/4 Load data (S3). For local files use loading_job/load_jobs_local.gsql after uploading CSVs."
gsql loading_job/load_jobs.gsql

Write-Host "4/4 Install queries..."
bash queries/install_queries.sh
# If bash is unavailable, run each query file with: gsql -g Decision_Engine queries\<file>.gsql
# then: gsql --graph Decision_Engine "INSTALL QUERY ALL"

Write-Host "Done. Graph: Decision_Engine"
