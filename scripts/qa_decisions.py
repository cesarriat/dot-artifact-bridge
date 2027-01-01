"""Run the decision acceptance tests and maintain a matrix from their annotations."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "review-ui")]
FILES = (
    "tests/test_decision_flags.py",
    "tests/test_decision_history.py",
    "tests/test_record_status.py",
    "review-ui/tests/test_decision_view.py",
    "review-ui/tests/test_budget_demo.py",
)
HEADER = """# QA de decisiones de Bridge Projects

Generada por `python scripts/qa_decisions.py`. Los resultados de cada ejecución quedan en `qa/flags.json`.

| Función | Riesgo | Criterio | Pruebas |
|---|---|---|---|
"""


def run_file(path):
    source = ROOT / path
    meta = dict(re.findall(r"^# @(\w+) (.+)$", source.read_text(encoding="utf-8"), re.M))
    if any(not meta.get(k) for k in ("funcion", "criterio", "riesgo", "archivos")):
        raise ValueError("Missing test metadata")
    if not all((ROOT / f).is_file() for f in meta["archivos"].split()):
        raise FileNotFoundError("Missing implementation")
    spec = importlib.util.spec_from_file_location(source.stem, source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    suite = unittest.defaultTestLoader.loadTestsFromModule(module)
    count = suite.countTestCases()
    if not count:
        raise ValueError("Empty suite")
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    state = "ok" if result.wasSuccessful() and result.testsRun == count else "error"
    if result.skipped and state == "ok":
        state = "incomplete"
    row = (f"| {meta['funcion']} | {meta['riesgo']} | {meta['criterio']} | "
           f"[{count}]({path}) |\n")
    flag = dict(function=meta["funcion"], step=state, tests=count, skipped=len(result.skipped),
                failures=len(result.failures), errors=len(result.errors))
    return row, flag


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="check the matrix without overwriting it")
    parser.add_argument("--output", type=Path, default=ROOT / "qa")
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    os.environ["BRIDGE_QA_DIR"] = str(out)
    log = out / "recorrido.log"
    log.write_text("", encoding="utf-8")
    report = out / "flags.json"
    report.write_text('{"step":"running"}\n', encoding="utf-8")
    rows, flags = [HEADER], []
    for path in FILES:
        try:
            row, flag = run_file(path)
            rows.append(row)
        except Exception as exc:
            flag = dict(function=Path(path).stem, step="error", error=type(exc).__name__)
        flags.append(flag)
    matrix = ROOT / "MATRIZ.md"
    rendered = "".join(rows)
    if len(rows) == len(FILES) + 1:
        if args.check:
            if not matrix.exists() or matrix.read_text(encoding="utf-8") != rendered:
                flags.append(dict(function="matrix", step="error"))
        else:
            matrix.write_text(rendered, encoding="utf-8")
    if not log.stat().st_size:
        flags.append(dict(function="trace", step="error"))
    report.write_text(json.dumps(flags, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for flag in flags:
        print(flag["step"], flag["function"])
    return int(any(flag["step"] != "ok" for flag in flags))


if __name__ == "__main__":
    raise SystemExit(main())
