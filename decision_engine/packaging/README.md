# Packaging for GraphStudio (TGCloud)

## Why the earlier import failed

GraphStudio **Import an Existing Solution** expects a **GraphStudio export** archive:

```text
graph/
  ExportedGraph.zip    ← required; contains global.gsql, DBImportExport_*.gsql, data, …
gui/
  (schema layout / icons)
```

The `solution_kits/decision_engine/` tree is the **catalog/source kit** layout used by the solution-kits repo and S3 publisher:

```text
decision_engine/
  meta/
  schema/
  data/
  queries/
  loading_job/
  …
```

That layout is **not** what GraphStudio unpacks. After upload it looks for  
`…/imports/import_*/graph/ExportedGraph.zip`, does not find it, and errors with:

```text
open .../graph/ExportedGraph.zip: no such file or directory
```

This is not a missing file inside our CSVs — it is the wrong **package format**.

Sibling kits in this monorepo share the catalog layout; they are normally installed via the **pre-built** `solution_with_data.tar.gz` artifacts (already converted to GraphStudio export format) from the solution catalog, not by uploading the raw git folder.

## Build the GraphStudio package

```bash
cd solution_kits/decision_engine
python packaging/build_graphstudio_package.py
# default output: <repo>/decision_engine_graphstudio.tar.gz
```

Then in TGCloud GraphStudio: **Home → Import an Existing Solution** → select `decision_engine_graphstudio.tar.gz` (or `.tgz`).

## Warning

Importing a solution can **drop/overwrite** the current database on the instance. Use an empty or disposable TGCloud graph/solution when possible.
