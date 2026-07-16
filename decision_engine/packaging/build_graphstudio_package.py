#!/usr/bin/env python3
"""
Build a GraphStudio-compatible import package for the Decision Engine kit.

GraphStudio "Import an Existing Solution" expects a .tar with:

  graph/ExportedGraph.zip
  gui/...

NOT the solution_kits catalog layout (meta/, schema/, data/, ...).

See: https://docs.tigergraph.com/gui/current/graphstudio/export-and-import-solution

Usage (from repo or any cwd):
  python packaging/build_graphstudio_package.py
  python packaging/build_graphstudio_package.py --out ../../decision_engine_graphstudio.tar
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

GLOBAL_GSQL = r'''// global.gsql — global vertex and edge types for Decision Engine
CREATE VERTEX DecisionModel(
  PRIMARY_ID model_id STRING,
  name STRING,
  description STRING,
  domain STRING,
  owner STRING
) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true";

CREATE VERTEX DecisionModelVersion(
  PRIMARY_ID version_id STRING,
  model_id STRING,
  version_label STRING,
  status STRING,
  effective_from DATETIME,
  effective_to DATETIME,
  priority INT
) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true";

CREATE VERTEX DecisionNode(
  PRIMARY_ID node_id STRING,
  node_type STRING,
  label STRING,
  description STRING,
  sequence INT
) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true";

CREATE VERTEX ConditionGroup(
  PRIMARY_ID group_id STRING,
  group_type STRING,
  description STRING
) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true";

CREATE VERTEX Condition(
  PRIMARY_ID condition_id STRING,
  attribute_name STRING,
  operator STRING,
  expected_string STRING,
  min_int INT,
  max_int INT,
  expected_bool BOOL,
  lookup_key STRING,
  description STRING
) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true";

CREATE VERTEX AttributeDef(
  PRIMARY_ID attribute_id STRING,
  name STRING,
  data_type STRING,
  required BOOL,
  description STRING
) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true";

CREATE VERTEX LookupTable(
  PRIMARY_ID lookup_table_id STRING,
  name STRING,
  description STRING,
  valid_from DATETIME,
  valid_to DATETIME
) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true";

CREATE VERTEX LookupRow(
  PRIMARY_ID lookup_row_id STRING,
  lookup_key STRING,
  lookup_value STRING,
  allowed BOOL,
  score INT,
  description STRING
) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true";

CREATE VERTEX PolicyScope(
  PRIMARY_ID scope_id STRING,
  applies_to STRING,
  region STRING,
  criticality STRING,
  priority INT
) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true";

CREATE VERTEX Outcome(
  PRIMARY_ID outcome_id STRING,
  decision_code STRING,
  severity STRING,
  message STRING,
  next_action STRING
) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true";

CREATE VERTEX ExecutionAudit(
  PRIMARY_ID audit_id STRING,
  request_id STRING,
  decision_code STRING,
  terminal_node_id STRING,
  created_at DATETIME,
  trace STRING
) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true";

CREATE DIRECTED EDGE HAS_VERSION(FROM DecisionModel, TO DecisionModelVersion) WITH REVERSE_EDGE="reverse_HAS_VERSION";
CREATE DIRECTED EDGE HAS_ROOT(FROM DecisionModelVersion, TO DecisionNode) WITH REVERSE_EDGE="reverse_HAS_ROOT";
CREATE DIRECTED EDGE HAS_BRANCH(FROM DecisionNode, TO DecisionNode, branch_id STRING, branch_label STRING, priority INT, is_default BOOL) WITH REVERSE_EDGE="reverse_HAS_BRANCH";
CREATE DIRECTED EDGE GUARDED_BY(FROM DecisionNode, TO ConditionGroup) WITH REVERSE_EDGE="reverse_GUARDED_BY";
CREATE DIRECTED EDGE GROUP_CONTAINS(FROM ConditionGroup, TO Condition) WITH REVERSE_EDGE="reverse_GROUP_CONTAINS";
CREATE DIRECTED EDGE USES_ATTRIBUTE(FROM Condition, TO AttributeDef) WITH REVERSE_EDGE="reverse_USES_ATTRIBUTE";
CREATE DIRECTED EDGE USES_LOOKUP(FROM Condition, TO LookupTable) WITH REVERSE_EDGE="reverse_USES_LOOKUP";
CREATE DIRECTED EDGE HAS_ROW(FROM LookupTable, TO LookupRow) WITH REVERSE_EDGE="reverse_HAS_ROW";
CREATE DIRECTED EDGE APPLIES_TO_SCOPE(FROM DecisionModelVersion, TO PolicyScope) WITH REVERSE_EDGE="reverse_APPLIES_TO_SCOPE";
CREATE DIRECTED EDGE YIELDS(FROM DecisionNode, TO Outcome) WITH REVERSE_EDGE="reverse_YIELDS";
CREATE DIRECTED EDGE AUDITED_BY(FROM DecisionModelVersion, TO ExecutionAudit) WITH REVERSE_EDGE="reverse_AUDITED_BY";
'''

TUPLE_GSQL = "// tuple.gsql — no user-defined tuples for Decision Engine\n"

LOADING_JOB_BODY = r'''
CREATE LOADING JOB load_decision_engine_sample FOR GRAPH Decision_Engine {
  DEFINE FILENAME decision_models = "$sys.data_root/data/decision_models.csv";
  DEFINE FILENAME decision_model_versions = "$sys.data_root/data/decision_model_versions.csv";
  DEFINE FILENAME decision_nodes = "$sys.data_root/data/decision_nodes.csv";
  DEFINE FILENAME condition_groups = "$sys.data_root/data/condition_groups.csv";
  DEFINE FILENAME conditions = "$sys.data_root/data/conditions.csv";
  DEFINE FILENAME attribute_defs = "$sys.data_root/data/attribute_defs.csv";
  DEFINE FILENAME lookup_tables = "$sys.data_root/data/lookup_tables.csv";
  DEFINE FILENAME lookup_rows = "$sys.data_root/data/lookup_rows.csv";
  DEFINE FILENAME policy_scopes = "$sys.data_root/data/policy_scopes.csv";
  DEFINE FILENAME outcomes = "$sys.data_root/data/outcomes.csv";
  DEFINE FILENAME execution_audits = "$sys.data_root/data/execution_audits.csv";
  DEFINE FILENAME has_versions = "$sys.data_root/data/has_versions.csv";
  DEFINE FILENAME has_roots = "$sys.data_root/data/has_roots.csv";
  DEFINE FILENAME has_branches = "$sys.data_root/data/has_branches.csv";
  DEFINE FILENAME guarded_by = "$sys.data_root/data/guarded_by.csv";
  DEFINE FILENAME group_contains = "$sys.data_root/data/group_contains.csv";
  DEFINE FILENAME uses_attributes = "$sys.data_root/data/uses_attributes.csv";
  DEFINE FILENAME uses_lookups = "$sys.data_root/data/uses_lookups.csv";
  DEFINE FILENAME has_rows = "$sys.data_root/data/has_rows.csv";
  DEFINE FILENAME applies_to_scopes = "$sys.data_root/data/applies_to_scopes.csv";
  DEFINE FILENAME yields = "$sys.data_root/data/yields.csv";
  DEFINE FILENAME audited_by = "$sys.data_root/data/audited_by.csv";

  LOAD decision_models TO VERTEX DecisionModel VALUES ($"model_id", $"name", $"description", $"domain", $"owner") USING SEPARATOR=",", HEADER="true", EOL="\n", QUOTE="double";
  LOAD decision_model_versions TO VERTEX DecisionModelVersion VALUES ($"version_id", $"model_id", $"version_label", $"status", $"effective_from", $"effective_to", $"priority") USING SEPARATOR=",", HEADER="true", EOL="\n", QUOTE="double";
  LOAD decision_nodes TO VERTEX DecisionNode VALUES ($"node_id", $"node_type", $"label", $"description", $"sequence") USING SEPARATOR=",", HEADER="true", EOL="\n", QUOTE="double";
  LOAD condition_groups TO VERTEX ConditionGroup VALUES ($"group_id", $"group_type", $"description") USING SEPARATOR=",", HEADER="true", EOL="\n", QUOTE="double";
  LOAD conditions TO VERTEX Condition VALUES ($"condition_id", $"attribute_name", $"operator", $"expected_string", $"min_int", $"max_int", $"expected_bool", $"lookup_key", $"description") USING SEPARATOR=",", HEADER="true", EOL="\n", QUOTE="double";
  LOAD attribute_defs TO VERTEX AttributeDef VALUES ($"attribute_id", $"name", $"data_type", $"required", $"description") USING SEPARATOR=",", HEADER="true", EOL="\n", QUOTE="double";
  LOAD lookup_tables TO VERTEX LookupTable VALUES ($"lookup_table_id", $"name", $"description", $"valid_from", $"valid_to") USING SEPARATOR=",", HEADER="true", EOL="\n", QUOTE="double";
  LOAD lookup_rows TO VERTEX LookupRow VALUES ($"lookup_row_id", $"lookup_key", $"lookup_value", $"allowed", $"score", $"description") USING SEPARATOR=",", HEADER="true", EOL="\n", QUOTE="double";
  LOAD policy_scopes TO VERTEX PolicyScope VALUES ($"scope_id", $"applies_to", $"region", $"criticality", $"priority") USING SEPARATOR=",", HEADER="true", EOL="\n", QUOTE="double";
  LOAD outcomes TO VERTEX Outcome VALUES ($"outcome_id", $"decision_code", $"severity", $"message", $"next_action") USING SEPARATOR=",", HEADER="true", EOL="\n", QUOTE="double";
  LOAD execution_audits TO VERTEX ExecutionAudit VALUES ($"audit_id", $"request_id", $"decision_code", $"terminal_node_id", $"created_at", $"trace") USING SEPARATOR=",", HEADER="true", EOL="\n", QUOTE="double";
  LOAD has_versions TO EDGE HAS_VERSION VALUES ($"from_id" DecisionModel, $"to_id" DecisionModelVersion) USING SEPARATOR=",", HEADER="true", EOL="\n", QUOTE="double";
  LOAD has_roots TO EDGE HAS_ROOT VALUES ($"from_id" DecisionModelVersion, $"to_id" DecisionNode) USING SEPARATOR=",", HEADER="true", EOL="\n", QUOTE="double";
  LOAD has_branches TO EDGE HAS_BRANCH VALUES ($"from_id" DecisionNode, $"to_id" DecisionNode, $"branch_id", $"branch_label", $"priority", $"is_default") USING SEPARATOR=",", HEADER="true", EOL="\n", QUOTE="double";
  LOAD guarded_by TO EDGE GUARDED_BY VALUES ($"from_id" DecisionNode, $"to_id" ConditionGroup) USING SEPARATOR=",", HEADER="true", EOL="\n", QUOTE="double";
  LOAD group_contains TO EDGE GROUP_CONTAINS VALUES ($"from_id" ConditionGroup, $"to_id" Condition) USING SEPARATOR=",", HEADER="true", EOL="\n", QUOTE="double";
  LOAD uses_attributes TO EDGE USES_ATTRIBUTE VALUES ($"from_id" Condition, $"to_id" AttributeDef) USING SEPARATOR=",", HEADER="true", EOL="\n", QUOTE="double";
  LOAD uses_lookups TO EDGE USES_LOOKUP VALUES ($"from_id" Condition, $"to_id" LookupTable) USING SEPARATOR=",", HEADER="true", EOL="\n", QUOTE="double";
  LOAD has_rows TO EDGE HAS_ROW VALUES ($"from_id" LookupTable, $"to_id" LookupRow) USING SEPARATOR=",", HEADER="true", EOL="\n", QUOTE="double";
  LOAD applies_to_scopes TO EDGE APPLIES_TO_SCOPE VALUES ($"from_id" DecisionModelVersion, $"to_id" PolicyScope) USING SEPARATOR=",", HEADER="true", EOL="\n", QUOTE="double";
  LOAD yields TO EDGE YIELDS VALUES ($"from_id" DecisionNode, $"to_id" Outcome) USING SEPARATOR=",", HEADER="true", EOL="\n", QUOTE="double";
  LOAD audited_by TO EDGE AUDITED_BY VALUES ($"from_id" DecisionModelVersion, $"to_id" ExecutionAudit) USING SEPARATOR=",", HEADER="true", EOL="\n", QUOTE="double";
}
'''


def read_query(name: str) -> str:
    return (QUERIES_DIR / name).read_text(encoding="utf-8")


def build_db_import_export() -> str:
    queries = [
        "list_available_models.gsql",
        "trace_policy_graph.gsql",
        "validate_policy_structure.gsql",
        "evaluate_decision.gsql",
    ]
    parts = [
        f"// DBImportExport_{GRAPH_NAME}.gsql",
        f"CREATE GRAPH {GRAPH_NAME} ("
        "DecisionModel, DecisionModelVersion, DecisionNode, ConditionGroup, Condition, "
        "AttributeDef, LookupTable, LookupRow, PolicyScope, Outcome, ExecutionAudit, "
        "HAS_VERSION, HAS_ROOT, HAS_BRANCH, GUARDED_BY, GROUP_CONTAINS, "
        "USES_ATTRIBUTE, USES_LOOKUP, HAS_ROW, APPLIES_TO_SCOPE, YIELDS, AUDITED_BY"
        ")",
        f"USE GRAPH {GRAPH_NAME}",
        LOADING_JOB_BODY.strip(),
        "",
    ]
    for q in queries:
        parts.append(read_query(q).strip())
        parts.append("")
    return "\n".join(parts) + "\n"


def build_run_loading_jobs() -> str:
    return f"""// run_loading_jobs.gsql — load sample policy data after schema import
USE GRAPH {GRAPH_NAME}
RUN LOADING JOB load_decision_engine_sample
"""


def build_exported_graph_zip(buf: io.BytesIO) -> None:
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("global.gsql", GLOBAL_GSQL)
        zf.writestr("tuple.gsql", TUPLE_GSQL)
        zf.writestr(f"DBImportExport_{GRAPH_NAME}.gsql", build_db_import_export())
        zf.writestr("run_loading_jobs.gsql", build_run_loading_jobs())

        # Sample data under data/ so $sys.data_root/data/... resolves during import
        for csv_path in sorted(DATA_DIR.glob("*.csv")):
            zf.write(csv_path, arcname=f"data/{csv_path.name}")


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

    # GraphStudio layout metadata (best-effort from kit style.json)
    style_src = META_DIR / "style.json"
    if style_src.exists():
        shutil.copy2(style_src, gui_dir / "style.json")
    schema_src = META_DIR / "schema.json"
    if schema_src.exists():
        shutil.copy2(schema_src, gui_dir / "schema.json")
    icon_src = META_DIR / "icon.svg"
    if icon_src.exists():
        shutil.copy2(icon_src, gui_dir / "icon.svg")

    # README for humans who open the archive
    (staging / "README_IMPORT.txt").write_text(
        "GraphStudio import package for Decision Engine\n"
        "==============================================\n"
        "Use GraphStudio Home -> Import an Existing Solution\n"
        "and select this .tar file.\n\n"
        "Required layout (this package):\n"
        "  graph/ExportedGraph.zip\n"
        "  gui/\n",
        encoding="utf-8",
    )

    if out_tar.exists():
        out_tar.unlink()

    # GraphStudio docs refer to a .tar file (not necessarily gzipped)
    with tarfile.open(out_tar, "w") as tf:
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
        default=KIT_ROOT.parents[1] / "decision_engine_graphstudio.tar",
        help="Output .tar path for GraphStudio import",
    )
    args = parser.parse_args()
    path = build_package(args.out)
    size = path.stat().st_size
    print(f"Wrote GraphStudio package: {path} ({size} bytes)")
    print("Structure: graph/ExportedGraph.zip + gui/")
    print("Import via GraphStudio Home -> Import an Existing Solution")


if __name__ == "__main__":
    main()
