# Decision Engine tests

Live tests against a TGCloud (or self-managed) instance with the kit installed.

## Setup

```bash
# from repo root or kit folder — set credentials
export TG_HOST=https://your-instance.i.tgcloud.io
export TG_USER=tigergraph
export TG_PASSWORD=...
export TG_GRAPH=Decision_Engine

cd solution_kits/decision_engine
python -m pip install pytest pyTigerGraph python-dotenv
python -m pytest -s -vv tests/
```

Windows PowerShell:

```powershell
$env:TG_HOST="https://your-instance.i.tgcloud.io"
$env:TG_USER="tigergraph"
$env:TG_PASSWORD="..."
$env:TG_GRAPH="Decision_Engine"
python -m pytest -s -vv tests/
```

## Coverage

- Five golden manufacturing triage outcomes
- Fail-closed: unknown model, missing required attribute
- Structural validation on golden version

Tests **do not** install schema by default (`--skip-setup` implied). Install the kit first via `setup.sh` / loading jobs / `install_queries.sh`.
