#!/usr/bin/env python3
"""
Build GraphStudio import package for Decision Engine.

Critical GraphStudio/TGCloud constraints learned from import logs:
1. Do NOT use `_ = SELECT` — invalid on this GSQL; use named sets (tmp = SELECT).
2. Do NOT declare locals inside WHILE/IF.
3. Data phase (run_loading_jobs.gsql) does not accept bare INSERT/UPSERT shell
   statements; use CREATE LOADING JOB + RUN LOADING JOB. Prefer $sys.data_root
   paths here (data phase), not in DBImportExport (schema phase).
4. HEADER only "true"|"false"; use HEADER="false" + positional $0..$n.
5. Package CSVs headerless under data/ next to the GSQL scripts.

Structure:
  graph/ExportedGraph.zip
    global.gsql, tuple.gsql
    DBImportExport_Decision_Engine.gsql  (schema + queries only)
    run_loading_jobs.gsql                (CREATE+RUN loading job)
    data/*.csv                           (headerless)
  gui/
"""

from __future__ import annotations

import argparse
import io
import shutil
import tarfile
import zipfile
from pathlib import Path

KIT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = KIT_ROOT / "data"
QUERIES_DIR = KIT_ROOT / "queries"
META_DIR = KIT_ROOT / "meta"
GRAPH_NAME = "Decision_Engine"

GLOBAL_GSQL = ""
TUPLE_GSQL = ""

_DATA_FILES = [
    "decision_models",
    "decision_model_versions",
    "decision_nodes",
    "condition_groups",
    "conditions",
    "attribute_defs",
    "lookup_tables",
    "lookup_rows",
    "policy_scopes",
    "outcomes",
    "execution_audits",
    "has_versions",
    "has_roots",
    "has_branches",
    "guarded_by",
    "group_contains",
    "uses_attributes",
    "uses_lookups",
    "has_rows",
    "applies_to_scopes",
    "yields",
    "audited_by",
]

SCHEMA_AND_QUERIES_HEADER = f"""// DBImportExport_{GRAPH_NAME}.gsql
// Schema + queries only (no loading job — data phase uses run_loading_jobs.gsql)

CREATE GRAPH {GRAPH_NAME} ()

CREATE SCHEMA_CHANGE JOB add_decision_engine_schema FOR GRAPH {GRAPH_NAME} {{
  ADD VERTEX DecisionModel(PRIMARY_ID model_id STRING, name STRING, description STRING, domain STRING, owner STRING) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true";
  ADD VERTEX DecisionModelVersion(PRIMARY_ID version_id STRING, model_id STRING, version_label STRING, status STRING, effective_from DATETIME, effective_to DATETIME, priority INT) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true";
  ADD VERTEX DecisionNode(PRIMARY_ID node_id STRING, node_type STRING, label STRING, description STRING, sequence INT) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true";
  ADD VERTEX ConditionGroup(PRIMARY_ID group_id STRING, group_type STRING, description STRING) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true";
  ADD VERTEX Condition(PRIMARY_ID condition_id STRING, attribute_name STRING, operator STRING, expected_string STRING, min_int INT, max_int INT, expected_bool BOOL, lookup_key STRING, description STRING) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true";
  ADD VERTEX AttributeDef(PRIMARY_ID attribute_id STRING, name STRING, data_type STRING, required BOOL, description STRING) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true";
  ADD VERTEX LookupTable(PRIMARY_ID lookup_table_id STRING, name STRING, description STRING, valid_from DATETIME, valid_to DATETIME) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true";
  ADD VERTEX LookupRow(PRIMARY_ID lookup_row_id STRING, lookup_key STRING, lookup_value STRING, allowed BOOL, score INT, description STRING) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true";
  ADD VERTEX PolicyScope(PRIMARY_ID scope_id STRING, applies_to STRING, region STRING, criticality STRING, priority INT) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true";
  ADD VERTEX Outcome(PRIMARY_ID outcome_id STRING, decision_code STRING, severity STRING, message STRING, next_action STRING) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true";
  ADD VERTEX ExecutionAudit(PRIMARY_ID audit_id STRING, request_id STRING, decision_code STRING, terminal_node_id STRING, created_at DATETIME, trace STRING) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true";

  ADD DIRECTED EDGE HAS_VERSION(FROM DecisionModel, TO DecisionModelVersion) WITH REVERSE_EDGE="reverse_HAS_VERSION";
  ADD DIRECTED EDGE HAS_ROOT(FROM DecisionModelVersion, TO DecisionNode) WITH REVERSE_EDGE="reverse_HAS_ROOT";
  ADD DIRECTED EDGE HAS_BRANCH(FROM DecisionNode, TO DecisionNode, branch_id STRING, branch_label STRING, priority INT, is_default BOOL) WITH REVERSE_EDGE="reverse_HAS_BRANCH";
  ADD DIRECTED EDGE GUARDED_BY(FROM DecisionNode, TO ConditionGroup) WITH REVERSE_EDGE="reverse_GUARDED_BY";
  ADD DIRECTED EDGE GROUP_CONTAINS(FROM ConditionGroup, TO Condition) WITH REVERSE_EDGE="reverse_GROUP_CONTAINS";
  ADD DIRECTED EDGE USES_ATTRIBUTE(FROM Condition, TO AttributeDef) WITH REVERSE_EDGE="reverse_USES_ATTRIBUTE";
  ADD DIRECTED EDGE USES_LOOKUP(FROM Condition, TO LookupTable) WITH REVERSE_EDGE="reverse_USES_LOOKUP";
  ADD DIRECTED EDGE HAS_ROW(FROM LookupTable, TO LookupRow) WITH REVERSE_EDGE="reverse_HAS_ROW";
  ADD DIRECTED EDGE APPLIES_TO_SCOPE(FROM DecisionModelVersion, TO PolicyScope) WITH REVERSE_EDGE="reverse_APPLIES_TO_SCOPE";
  ADD DIRECTED EDGE YIELDS(FROM DecisionNode, TO Outcome) WITH REVERSE_EDGE="reverse_YIELDS";
  ADD DIRECTED EDGE AUDITED_BY(FROM DecisionModelVersion, TO ExecutionAudit) WITH REVERSE_EDGE="reverse_AUDITED_BY";
}}

RUN SCHEMA_CHANGE JOB add_decision_engine_schema
DROP JOB add_decision_engine_schema

USE GRAPH {GRAPH_NAME}
"""


def build_loading_job_gsql() -> str:
    """CREATE+RUN loading job for data phase; $sys.data_root = import extract root."""
    defines = "\n".join(
        f'  DEFINE FILENAME {name} = "$sys.data_root/data/{name}.csv";'
        for name in _DATA_FILES
    )
    loads = f"""
  LOAD decision_models TO VERTEX DecisionModel VALUES ($0, $1, $2, $3, $4) USING SEPARATOR=",", HEADER="false", EOL="\\n", QUOTE="double";
  LOAD decision_model_versions TO VERTEX DecisionModelVersion VALUES ($0, $1, $2, $3, $4, $5, $6) USING SEPARATOR=",", HEADER="false", EOL="\\n", QUOTE="double";
  LOAD decision_nodes TO VERTEX DecisionNode VALUES ($0, $1, $2, $3, $4) USING SEPARATOR=",", HEADER="false", EOL="\\n", QUOTE="double";
  LOAD condition_groups TO VERTEX ConditionGroup VALUES ($0, $1, $2) USING SEPARATOR=",", HEADER="false", EOL="\\n", QUOTE="double";
  LOAD conditions TO VERTEX Condition VALUES ($0, $1, $2, $3, $4, $5, $6, $7, $8) USING SEPARATOR=",", HEADER="false", EOL="\\n", QUOTE="double";
  LOAD attribute_defs TO VERTEX AttributeDef VALUES ($0, $1, $2, $3, $4) USING SEPARATOR=",", HEADER="false", EOL="\\n", QUOTE="double";
  LOAD lookup_tables TO VERTEX LookupTable VALUES ($0, $1, $2, $3, $4) USING SEPARATOR=",", HEADER="false", EOL="\\n", QUOTE="double";
  LOAD lookup_rows TO VERTEX LookupRow VALUES ($0, $1, $2, $3, $4, $5) USING SEPARATOR=",", HEADER="false", EOL="\\n", QUOTE="double";
  LOAD policy_scopes TO VERTEX PolicyScope VALUES ($0, $1, $2, $3, $4) USING SEPARATOR=",", HEADER="false", EOL="\\n", QUOTE="double";
  LOAD outcomes TO VERTEX Outcome VALUES ($0, $1, $2, $3, $4) USING SEPARATOR=",", HEADER="false", EOL="\\n", QUOTE="double";
  LOAD execution_audits TO VERTEX ExecutionAudit VALUES ($0, $1, $2, $3, $4, $5) USING SEPARATOR=",", HEADER="false", EOL="\\n", QUOTE="double";
  LOAD has_versions TO EDGE HAS_VERSION VALUES ($0 DecisionModel, $1 DecisionModelVersion) USING SEPARATOR=",", HEADER="false", EOL="\\n", QUOTE="double";
  LOAD has_roots TO EDGE HAS_ROOT VALUES ($0 DecisionModelVersion, $1 DecisionNode) USING SEPARATOR=",", HEADER="false", EOL="\\n", QUOTE="double";
  LOAD has_branches TO EDGE HAS_BRANCH VALUES ($0 DecisionNode, $1 DecisionNode, $2, $3, $4, $5) USING SEPARATOR=",", HEADER="false", EOL="\\n", QUOTE="double";
  LOAD guarded_by TO EDGE GUARDED_BY VALUES ($0 DecisionNode, $1 ConditionGroup) USING SEPARATOR=",", HEADER="false", EOL="\\n", QUOTE="double";
  LOAD group_contains TO EDGE GROUP_CONTAINS VALUES ($0 ConditionGroup, $1 Condition) USING SEPARATOR=",", HEADER="false", EOL="\\n", QUOTE="double";
  LOAD uses_attributes TO EDGE USES_ATTRIBUTE VALUES ($0 Condition, $1 AttributeDef) USING SEPARATOR=",", HEADER="false", EOL="\\n", QUOTE="double";
  LOAD uses_lookups TO EDGE USES_LOOKUP VALUES ($0 Condition, $1 LookupTable) USING SEPARATOR=",", HEADER="false", EOL="\\n", QUOTE="double";
  LOAD has_rows TO EDGE HAS_ROW VALUES ($0 LookupTable, $1 LookupRow) USING SEPARATOR=",", HEADER="false", EOL="\\n", QUOTE="double";
  LOAD applies_to_scopes TO EDGE APPLIES_TO_SCOPE VALUES ($0 DecisionModelVersion, $1 PolicyScope) USING SEPARATOR=",", HEADER="false", EOL="\\n", QUOTE="double";
  LOAD yields TO EDGE YIELDS VALUES ($0 DecisionNode, $1 Outcome) USING SEPARATOR=",", HEADER="false", EOL="\\n", QUOTE="double";
  LOAD audited_by TO EDGE AUDITED_BY VALUES ($0 DecisionModelVersion, $1 ExecutionAudit) USING SEPARATOR=",", HEADER="false", EOL="\\n", QUOTE="double";
"""
    return f"""// run_loading_jobs.gsql — data phase only (CREATE+RUN loading job)
USE GRAPH {GRAPH_NAME}

CREATE LOADING JOB load_decision_engine_sample FOR GRAPH {GRAPH_NAME} {{
{defines}
{loads}
}}

RUN LOADING JOB load_decision_engine_sample
DROP JOB load_decision_engine_sample
"""


def read_query(name: str) -> str:
    text = (QUERIES_DIR / name).read_text(encoding="utf-8")
    # Safety: never ship discard assignment
    if "_ = SELECT" in text:
        raise SystemExit(f"{name} still contains '_ = SELECT' — replace with named set")
    return text


def build_db_import_export() -> str:
    queries = [
        "list_available_models.gsql",
        "trace_policy_graph.gsql",
        "validate_policy_structure.gsql",
        "evaluate_decision.gsql",
    ]
    parts = [SCHEMA_AND_QUERIES_HEADER.rstrip(), ""]
    for q in queries:
        parts.append(read_query(q).strip())
        parts.append("")
    return "\n".join(parts) + "\n"


def _csv_body_without_header(csv_path: Path) -> str:
    """Emit headerless CSV with stable column counts (pad short rows)."""
    import csv as _csv

    out = io.StringIO()
    writer = _csv.writer(out, lineterminator="\n", quoting=_csv.QUOTE_MINIMAL)
    with csv_path.open(newline="", encoding="utf-8") as f:
        reader = _csv.reader(f)
        header = next(reader, None)
        if header is None:
            return ""
        width = len(header)
        for row in reader:
            if not row or all(not c.strip() for c in row):
                continue
            padded = list(row) + [""] * max(0, width - len(row))
            writer.writerow(padded[:width])
    return out.getvalue()


def build_exported_graph_zip(buf: io.BytesIO) -> None:
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("global.gsql", GLOBAL_GSQL)
        zf.writestr("tuple.gsql", TUPLE_GSQL)
        zf.writestr(f"DBImportExport_{GRAPH_NAME}.gsql", build_db_import_export())
        zf.writestr("run_loading_jobs.gsql", build_loading_job_gsql())
        for stem in _DATA_FILES:
            csv_path = DATA_DIR / f"{stem}.csv"
            if csv_path.exists():
                zf.writestr(f"data/{stem}.csv", _csv_body_without_header(csv_path))


def build_package(out_tar: Path) -> Path:
    out_tar = out_tar.resolve()
    out_tar.parent.mkdir(parents=True, exist_ok=True)
    staging = out_tar.parent / "_gs_package_staging"
    if staging.exists():
        shutil.rmtree(staging)
    graph_dir = staging / "graph"
    gui_dir = staging / "gui"
    graph_dir.mkdir(parents=True)
    gui_dir.mkdir(parents=True)

    zip_buf = io.BytesIO()
    build_exported_graph_zip(zip_buf)
    (graph_dir / "ExportedGraph.zip").write_bytes(zip_buf.getvalue())

    for name in ("style.json", "schema.json", "icon.svg"):
        src = META_DIR / name
        if src.exists():
            shutil.copy2(src, gui_dir / name)
    # GraphStudio looks for gui/data.json during GUI import (optional layout store)
    (gui_dir / "data.json").write_text("{}", encoding="utf-8")

    (staging / "README_IMPORT.txt").write_text(
        "Decision Engine GraphStudio package\n"
        "- schema+queries in DBImportExport_*.gsql\n"
        "- data via run_loading_jobs.gsql + data/*.csv\n"
        "- edge paths use -(TYPE:e)-> not -[TYPE:e]->\n"
        "- no '_ = SELECT'\n",
        encoding="utf-8",
    )

    if out_tar.exists():
        out_tar.unlink()
    if not out_tar.name.lower().endswith((".tar.gz", ".tgz", ".gz")):
        out_tar = Path(str(out_tar) + ".tar.gz")

    with tarfile.open(out_tar, "w:gz") as tf:
        tf.add(graph_dir, arcname="graph")
        tf.add(gui_dir, arcname="gui")
        tf.add(staging / "README_IMPORT.txt", arcname="README_IMPORT.txt")
    shutil.rmtree(staging)
    return out_tar


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--out",
        type=Path,
        default=KIT_ROOT.parents[1] / "decision_engine_graphstudio.tar.gz",
    )
    args = parser.parse_args()
    path = build_package(args.out)
    print(f"Wrote {path} ({path.stat().st_size} bytes)")
    print("Fixes: named SELECT targets (no '_ = SELECT'); loading job in data phase")


if __name__ == "__main__":
    main()
