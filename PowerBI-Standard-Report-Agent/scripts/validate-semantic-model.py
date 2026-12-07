#!/usr/bin/env python3
"""Validate a TMDL semantic model against the enterprise semantic model standards.

Usage:
  python scripts/validate-semantic-model.py <.SemanticModel folder | definition folder> [options]

Exit codes: 0 = no FAIL, 1 = at least one FAIL, 2 = usage or input error.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import (  # noqa: E402
    FAIL, NOT_APPLICABLE, NOT_VERIFIED, PASS, WARNING, Config, Exceptions, ResultSet, compute_score,
    results_to_markdown, write_outputs,
)

DECL = re.compile(r"^(table|column|measure|hierarchy|level|partition|relationship|role|culture|perspective|expression|"
                  r"calculationGroup|calculationItem|annotation|function|model|database|dataSource|tablePermission|"
                  r"columnPermission|extendedProperty|queryGroup|calendar)\s+(.+)$")
NAME_PART = re.compile(r"^(?:'((?:[^']|'')+)'|\"((?:[^\"]|\"\")+)\"|([^\s=]+))\s*(?:=\s*(.*))?$", re.S)
PROP = re.compile(r"^([A-Za-z][A-Za-z0-9_]*)\s*:\s*(.*)$")
FLAGS = {"isHidden", "isKey", "isNullable", "isDefaultLabel", "isDefaultImage", "isAvailableInMdx", "isPrivate"}
FENCE = "```"


class Obj:
    def __init__(self, kind, name, depth, line_no, file, doc, expr_first):
        self.kind, self.name, self.depth, self.line, self.file = kind, name, depth, line_no, file
        self.doc = doc
        self.props: dict[str, str] = {}
        self.expr_lines = [expr_first] if expr_first not in (None, "") else []
        self.has_expr = expr_first is not None
        self.children: list[Obj] = []
        self.parent: Obj | None = None
        self.fence_open = False

    @property
    def expression(self) -> str:
        return "\n".join(self.expr_lines).strip()

    @property
    def description(self) -> str:
        text = " ".join(self.doc).strip()
        return text or self.props.get("description", "").strip().strip("'\"")

    def flag(self, key) -> bool:
        value = self.props.get(key)
        return value is not None and value.lower() != "false"


def depth_of(line: str) -> int:
    prefix = re.match(r"^[ \t]*", line).group(0)
    return prefix.count("\t") + len(prefix.replace("\t", "")) // 4


def unquote_name(match) -> str:
    if match.group(1) is not None:
        return match.group(1).replace("''", "'")
    if match.group(2) is not None:
        return match.group(2).replace('""', '"')
    return match.group(3)


def parse_tmdl(path: Path) -> list[Obj]:
    """Parse one TMDL file into a flat list of objects with parent links."""
    objects: list[Obj] = []
    stack: list[Obj] = []
    pending_doc: list[str] = []
    fence_owner: Obj | None = None
    fence_key: str | None = None
    for line_no, raw in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        stripped = raw.strip()
        if fence_owner is not None:
            if stripped.startswith(FENCE):
                fence_owner, fence_key = None, None
            elif fence_key is None:
                fence_owner.expr_lines.append(stripped)
            else:
                fence_owner.props[fence_key] = (fence_owner.props[fence_key] + " " + stripped).strip()
            continue
        if not stripped:
            continue
        if stripped.startswith("///"):
            pending_doc.append(stripped[3:].strip())
            continue
        if stripped.startswith("//"):
            continue
        depth = depth_of(raw)
        current = stack[-1] if stack else None
        in_expression = current is not None and current.has_expr and depth >= current.depth + 2
        decl = None if in_expression else DECL.match(stripped)
        if decl:
            while stack and stack[-1].depth >= depth:
                stack.pop()
            name_match = NAME_PART.match(decl.group(2).strip())
            if not name_match:
                pending_doc = []
                continue
            first = name_match.group(4)
            fenced = first is not None and first.strip() == FENCE
            obj = Obj(decl.group(1), unquote_name(name_match), depth, line_no, path, pending_doc,
                      None if first is None else ("" if fenced else first.strip()))
            pending_doc = []
            obj.parent = stack[-1] if stack else None
            if obj.parent:
                obj.parent.children.append(obj)
            stack.append(obj)
            objects.append(obj)
            if fenced:
                fence_owner, fence_key = obj, None
            continue
        pending_doc = []
        while stack and stack[-1].depth >= depth:
            stack.pop()
        if not stack:
            continue
        owner = stack[-1]
        if in_expression:
            owner.expr_lines.append(stripped)
            continue
        prop = PROP.match(stripped)
        source = re.match(r"^(source|expression)\s*=\s*(.*)$", stripped)
        if depth == owner.depth + 1 and prop:
            key, value = prop.group(1), prop.group(2).strip()
            owner.props[key] = "" if value.startswith(FENCE) else value
            if value.startswith(FENCE):
                fence_owner, fence_key = owner, key
        elif depth == owner.depth + 1 and source:
            owner.has_expr = True
            rest = source.group(2).strip()
            if rest == FENCE:
                fence_owner, fence_key = owner, None
            elif rest:
                owner.expr_lines.append(rest)
        elif depth == owner.depth + 1 and stripped in FLAGS:
            owner.props[stripped] = "true"
        elif owner.has_expr:
            owner.expr_lines.append(stripped)
    return objects


class Model:
    def __init__(self, definition: Path):
        self.definition = definition
        self.tables: dict[str, Obj] = {}
        self.relationships: list[Obj] = []
        self.roles: list[Obj] = []
        files = sorted(definition.rglob("*.tmdl"))
        if not files:
            raise ValueError(f"No .tmdl files found under {definition}.")
        for file in files:
            for obj in parse_tmdl(file):
                if obj.kind == "table" and obj.parent is None:
                    self.tables[obj.name] = obj
                elif obj.kind == "relationship":
                    self.relationships.append(obj)
                elif obj.kind == "role":
                    self.roles.append(obj)
        self.measures = [(t, m) for t in self.tables.values() for m in t.children if m.kind == "measure"]
        self.columns = [(t, c) for t in self.tables.values() for c in t.children if c.kind == "column"]

    @staticmethod
    def locate(path: Path) -> Path:
        path = Path(path)
        if (path / "definition").is_dir():
            return path / "definition"
        if path.is_dir() and (path / "model.tmdl").exists() or (path.is_dir() and (path / "tables").is_dir()):
            return path
        if path.is_dir() and list(path.rglob("*.tmdl")):
            return path
        if path.is_dir() and (path / "model.bim").exists():
            raise ValueError("model.bim (TMSL) is not supported. Save the project with TMDL format.")
        raise ValueError(f"Cannot find a TMDL definition folder at {path}.")

    def is_calculated_table(self, table: Obj) -> bool:
        for part in table.children:
            if part.kind == "partition" and part.has_expr and part.expression.lower().startswith("calculated"):
                return True
            if part.kind == "partition" and part.props.get("source", "").lower() == "calculated":
                return True
        return any(p.kind == "partition" and "= calculated" in p.name.lower() for p in table.children)

    def column_names(self, table: Obj) -> set[str]:
        return {c.name for c in table.children if c.kind == "column"}

    def measure_names(self) -> set[str]:
        return {m.name for _, m in self.measures}


def strip_dax(expr: str) -> str:
    expr = re.sub(r"/\*.*?\*/", " ", expr, flags=re.S)
    expr = re.sub(r"--.*|//.*", " ", expr)
    return re.sub(r'"(?:[^"]|"")*"', '""', expr)


def split_ref(text: str):
    match = re.fullmatch(r"(?:'((?:[^']|'')+)'|([^\s.]+))\.(?:'((?:[^']|'')+)'|(.+))", text.strip())
    if not match:
        return None, None
    table = (match.group(1) or match.group(2)).replace("''", "'")
    column = (match.group(3) or match.group(4)).replace("''", "'")
    return table, column


def where(obj: Obj) -> str:
    return f"{obj.file}:{obj.line}"


def run_checks(model: Model, cfg: Config, rs: ResultSet):
    sm = cfg.formats["semanticModel"]
    name_re = re.compile(sm["naming"]["measureNameRegex"])
    folder_re = re.compile(sm["displayFolders"]["regex"])
    min_desc = sm["descriptions"]["minimumLength"]
    hidden_patterns = [re.compile(p) for p in sm["hiddenTechnicalColumns"]["namePatterns"]]
    id_summ = [re.compile(p) for p in sm["summarization"]["keyAndIdNamePatterns"]]
    id_types = [re.compile(p) for p in sm["dataTypes"]["identifierNamePatterns"]]
    pct_patterns = [re.compile(p) for p in cfg.formats["percentageMeasureNamePatterns"]]
    discouraged = [(re.compile(d["pattern"]), d["reason"]) for d in sm["dax"]["discouragedFunctions"]]
    division = re.compile(sm["dax"]["divisionPattern"])
    numeric_types = {"int64", "double", "decimal"}
    text_folder = re.compile(r"(?i)dynamic title|conditional formatting|helper")
    date_formats = {cfg.formats["formats"][k]["formatString"] for k in ("date", "month", "dateTime", "year")}
    measure_names = model.measure_names()
    measure_names_lower = {m.lower() for m in measure_names}

    for table, measure in model.measures:
        obj = f"{table.name}[{measure.name}]"
        common = dict(page=table.name, obj=obj, file=where(measure))
        problems = []
        if not name_re.match(measure.name):
            problems.append("does not match the naming pattern")
        problems += [f"forbidden prefix '{p}'" for p in sm["naming"]["forbiddenMeasurePrefixes"] if measure.name.startswith(p)]
        problems += [f"contains '{c}'" for c in sm["naming"]["forbiddenNameCharacters"] if c in measure.name]
        problems += [f"contains '{s}'" for s in sm["naming"]["forbiddenNameSubstrings"] if s in measure.name]
        rs.add("SM-001", FAIL if problems else PASS, "major", prop="name", expected="business-friendly name",
               actual=problems or measure.name, correction="Rename the measure only with approval; renaming can break report bindings.", **common)

        desc = measure.description
        status = PASS if len(desc) >= min_desc else (WARNING if desc else FAIL)
        rs.add("SM-002", status, "major", prop="description", expected=f"description with >= {min_desc} characters",
               actual=desc or "missing", correction="Describe purpose, logic, filters, unit and assumptions using /// lines above the measure. Do not invent business definitions.", **common)

        folder = measure.props.get("displayFolder", "").strip("'\"")
        if not folder:
            rs.add("SM-005", FAIL, "major", prop="displayFolder", expected="business display folder", actual="missing",
                   correction="Assign a meaningful display folder.", **common)
        else:
            rs.add("SM-005", PASS if folder_re.match(folder.replace("\\\\", "\\")) else FAIL, "major", prop="displayFolder",
                   expected="folder matching the display folder pattern", actual=folder,
                   correction="Use names like '02 - Financial\\Budget'.", **common)

        expr = strip_dax(measure.expression)
        fmt = measure.props.get("formatString", "").strip()
        text_measure = bool(text_folder.search(folder)) or expr.startswith('""') or re.search(r"\bFORMAT\s*\(", expr) or "&" in expr
        pct_name = any(p.search(measure.name) for p in pct_patterns)
        if fmt:
            if pct_name and "%" not in fmt:
                rs.add("SM-006", FAIL, "major", prop="formatString", expected="percent format such as 0.0%", actual=fmt,
                       correction="Use the standard percentage format 0.0%.", **common)
            else:
                rs.add("SM-006", PASS, "major", prop="formatString", expected="format string present", actual=fmt, **common)
        elif text_measure:
            rs.add("SM-006", NOT_APPLICABLE, "major", prop="formatString", expected="", actual="text or helper measure", **common)
        else:
            rs.add("SM-006", FAIL, "major", prop="formatString", expected="explicit format string", actual="missing",
                   correction="Set formatString (see standards/05-data-formatting.md).", **common)

        raw = measure.expression
        if re.search(r"\bFORMAT\s*\(", expr) and not text_folder.search(folder):
            rs.add("SM-010", WARNING, "minor", prop="expression", expected="numeric measures avoid FORMAT()",
                   actual="FORMAT() used", correction="Use formatString or a dynamic format string unless the measure intentionally returns text.", **common)
        for pattern, reason in discouraged[1:]:
            if pattern.search(expr):
                rs.add("SM-011", WARNING, "major", prop="expression", expected="reviewed filter-removal function",
                       actual=pattern.pattern, correction=reason, **common)
        if division.search(expr):
            rs.add("SM-012", WARNING, "minor", prop="expression", expected="DIVIDE() for division", actual="/ operator used",
                   correction="Use DIVIDE(numerator, denominator) for safe division unless the denominator is a constant.", **common)
        check_references(model, rs, table, measure, raw, measure_names, measure_names_lower, common, is_column=False)

    for table, column in model.columns:
        obj = f"{table.name}[{column.name}]"
        common = dict(page=table.name, obj=obj, file=where(column))
        calculated = column.has_expr and column.expression != ""
        if calculated:
            desc = column.description
            status = PASS if len(desc) >= min_desc else (WARNING if desc else FAIL)
            rs.add("SM-003", status, "major", prop="description", expected=f"description with >= {min_desc} characters",
                   actual=desc or "missing", correction="Add a /// description above the calculated column.", **common)
            check_references(model, rs, table, column, column.expression, measure_names, measure_names_lower, common, is_column=True)
        dtype = column.props.get("dataType", "").lower()
        if dtype:
            ok = dtype in {t.lower() for t in sm["dataTypes"]["allowed"]}
            rs.add("SM-007", PASS if ok else FAIL, "minor", prop="dataType", expected=sm["dataTypes"]["allowed"], actual=dtype, **common)
            if dtype in numeric_types and any(p.search(column.name) for p in id_types):
                rs.add("SM-007", WARNING, "minor", prop="dataType", expected="string for business identifiers",
                       actual=dtype, correction="Confirm whether the identifier has leading zeros; store identifiers as text.", **common)
            if dtype == "datetime" and not column.flag("isHidden"):
                fmt = column.props.get("formatString", "").strip("'\"")
                rs.add("SM-006", PASS if fmt in date_formats else WARNING, "minor", prop="formatString",
                       expected=sorted(date_formats), actual=fmt or "missing",
                       correction="Apply the standard date format (dd MMM yyyy).", **common)
            if dtype in numeric_types and any(p.search(column.name) for p in id_summ):
                summ = column.props.get("summarizeBy", "").lower()
                rs.add("SM-013", PASS if summ == "none" else WARNING, "minor", prop="summarizeBy", expected="none",
                       actual=summ or "default", correction="Set summarizeBy: none for keys and identifiers.", **common)

    hidden_check(model, rs, hidden_patterns)

    for table in model.tables.values():
        if model.is_calculated_table(table):
            desc = table.description
            status = PASS if len(desc) >= min_desc else (WARNING if desc else FAIL)
            rs.add("SM-004", status, "major", page=table.name, obj=table.name, prop="description",
                   expected=f"description with >= {min_desc} characters", actual=desc or "missing",
                   file=where(table), correction="Add a /// description above the calculated table.")

    has_dates = any(c.props.get("dataType", "").lower() == "datetime" for _, c in model.columns)
    marked = [t for t in model.tables.values() if t.props.get("dataCategory", "").lower() == "time"]
    if not has_dates:
        rs.add("SM-014", NOT_APPLICABLE, "minor", obj="model", prop="date table", expected="", actual="no date columns", file=model.definition)
    else:
        rs.add("SM-014", PASS if marked else WARNING, "minor", obj="model", prop="dataCategory",
               expected="a table with dataCategory: Time", actual=[t.name for t in marked] or "none", file=model.definition,
               correction="Mark the date dimension as a date table.")

    for rel in model.relationships:
        common = dict(obj=rel.name, file=where(rel), page="(relationships)")
        direction = rel.props.get("crossFilteringBehavior", "oneDirection")
        many_many = rel.props.get("fromCardinality", "many") == "many" and rel.props.get("toCardinality", "one") == "many"
        issues = []
        if direction.lower() == "bothdirections":
            issues.append("bidirectional cross-filter")
        if many_many:
            issues.append("many-to-many cardinality")
        rs.add("SM-015", WARNING if issues else PASS, "minor", prop="crossFilteringBehavior / cardinality",
               expected="single direction, one-to-many", actual=issues or "single direction", 
               correction="Bidirectional and many-to-many relationships need documented approval.", **common)

    if not model.tables:
        rs.add("SM-000", NOT_VERIFIED, "critical", obj="model", prop="tables", expected="tables", actual="none found", file=model.definition)
    rs.add("SM-016", NOT_VERIFIED, "info", obj="model", prop="roles / security", expected="unchanged and approved",
           actual=f"{len(model.roles)} role object(s) found", file=model.definition,
           correction="Compare roles with the approved baseline in version control; this script does not evaluate security.")
    rs.add("SM-017", NOT_VERIFIED, "info", obj="model", prop="business logic", expected="unchanged",
           actual="not automatable", file=model.definition, correction="Review the diff and reconcile results with an approved source.")


def hidden_check(model: Model, rs: ResultSet, patterns):
    referenced = set()
    for rel in model.relationships:
        for key in ("fromColumn", "toColumn"):
            table, column = split_ref(rel.props.get(key, ""))
            if table:
                referenced.add((table, column))
    sort_targets = set()
    for table, column in model.columns:
        target = column.props.get("sortByColumn", "").strip("'\"")
        if target:
            sort_targets.add((table.name, target))
    for table, column in model.columns:
        key = (table.name, column.name)
        reasons = []
        if key in referenced:
            reasons.append("relationship key")
        if key in sort_targets:
            reasons.append("sort-by column")
        technical = any(p.search(column.name) for p in patterns)
        if not reasons and not technical:
            continue
        hidden = column.flag("isHidden")
        rs.add("SM-009", PASS if hidden else WARNING, "minor", page=table.name, obj=f"{table.name}[{column.name}]",
               prop="isHidden", expected="hidden technical column", actual="hidden" if hidden else "visible",
               file=where(column), note=", ".join(reasons) or "name looks technical",
               correction="Hide technical columns after confirming users do not need them (business identifiers must stay visible).")


def check_references(model, rs, table, obj, expression, measure_names, measure_names_lower, common, is_column):
    expr = strip_dax(expression)
    variables = set(re.findall(r"\bVAR\s+([A-Za-z_][A-Za-z0-9_]*)", expr, flags=re.I))
    problems_fail, problems_warn = [], []
    qualified = re.finditer(r"(?:'((?:[^']|'')+)'|\b([A-Za-z_][A-Za-z0-9_]*))\[([^\]]+)\]", expr)
    spans = []
    for match in qualified:
        spans.append(match.span())
        tname = (match.group(1) or match.group(2)).replace("''", "'")
        cname = match.group(3)
        if tname in variables:
            continue
        target = model.tables.get(tname)
        if target is None:
            problems_warn.append(f"table '{tname}' not found")
        elif cname not in model.column_names(target) and cname not in {m.name for m in target.children if m.kind == "measure"}:
            problems_fail.append(f"{tname}[{cname}] not found")
    for match in re.finditer(r"\[([^\]]+)\]", expr):
        if any(s <= match.start() < e for s, e in spans):
            continue
        name = match.group(1)
        if name in measure_names or (is_column and name in model.column_names(table)) or name in model.column_names(table):
            continue
        problems_warn.append(f"[{name}] not found as a measure or column in this table")
    if problems_fail:
        status, actual = FAIL, problems_fail
    elif problems_warn:
        status, actual = WARNING, problems_warn
    else:
        status, actual = PASS, "all references resolve"
    rs.add("SM-008", status, "major", prop="expression references", expected="references resolve to model objects",
           actual=actual, correction="Check for renamed or removed objects. Unresolved bare [Name] references can also be columns created inside the expression.", **common)


def run(args) -> int:
    try:
        cfg = Config(args.config_dir)
        model = Model(Model.locate(Path(args.path)))
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    exceptions = Exceptions(args.exceptions)
    rs = ResultSet(exceptions)
    run_checks(model, cfg, rs)
    summary = compute_score(rs.results, cfg.tokens)
    payload = {"tool": "validate-semantic-model", "target": str(model.definition), "summary": summary, "results": rs.results}
    markdown = results_to_markdown("Semantic model validation results", str(model.definition), rs.results, summary, exceptions.problems)
    write_outputs(args.output_json, args.output_md, payload, markdown)
    counts = summary["counts"]
    print(f"Semantic model validation: score={summary['complianceScorePercent']}% coverage={summary['validationCoveragePercent']}% "
          + " ".join(f"{k}={v}" for k, v in counts.items()))
    for r in rs.results:
        if r["status"] == FAIL:
            print(f"  FAIL {r['checkId']} {r['object']} {r['property']}: expected {r['expected']}, actual {r['actual']}")
    return 1 if counts[FAIL] else 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Validate a TMDL semantic model against the enterprise standards.")
    parser.add_argument("path", help=".SemanticModel folder or its definition folder")
    parser.add_argument("--config-dir", default=None)
    parser.add_argument("--exceptions", default=str(Path(__file__).resolve().parents[1] / "config" / "approved-exceptions.json"))
    parser.add_argument("--output-json", default=None)
    parser.add_argument("--output-md", default=None)
    return run(parser.parse_args(argv))


if __name__ == "__main__":
    sys.exit(main())
