#!/usr/bin/env python
"""Measure everything the campus-format report shows as a figure or a table.

Run from the backend folder with an environment that has the app's imports:

    cd backend && /home/user/tools/backendenv/bin/python \
        /home/user/tools/thesis/measure_report_facts.py

Everything printed into the report from here is read off the running
application, the test files or the router source - no number is typed in by
hand, so a reviewer who runs this gets the same JSON.
"""
import json
import os
import re
import subprocess
import sys
import time
import uuid
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

os.environ["FIREBASE_PRIVATE_KEY_PATH"] = str(Path.cwd() / "__no_credentials__.json")
os.environ.setdefault("SECRET_KEY", "measure-only-not-a-real-secret")
os.environ["GEMINI_API_KEY"] = ""
sys.path.insert(0, str(Path.cwd()))

from fastapi.testclient import TestClient  # noqa: E402

from app.database import session as db_session  # noqa: E402
from app.main import app  # noqa: E402

PREFIX = "/api/v1"
OUT = Path("/home/user/tools/thesis/measurements.json")
REPO = Path("/home/user/Hiera_Sync")

LIST_PROBES = {
    "task_id": "/tasks",
    "event_id": "/events",
    "goal_id": "/goals",
    "department_id": "/departments",
    "request_id": "/task-requests",
    "approval_id": "/approvals",
    "employee_id": "/auth/employees",
    "user_id": "/auth/employees",
}


def operations():
    """Group the interface description the way /docs groups it: by tag, whole document."""
    spec = app.openapi()
    all_ops, api_ops, all_methods, api_methods = defaultdict(list), defaultdict(list), [], []
    for path, item in spec["paths"].items():
        for method in ("get", "post", "put", "patch", "delete"):
            if method not in item:
                continue
            tag = (item[method].get("tags") or ["-"])[0].lower()
            all_ops[tag].append((method, path))
            all_methods.append(method)
            if path.startswith(PREFIX):
                api_ops[tag].append((method, path))
                api_methods.append(method)
    return spec, all_ops, api_ops, Counter(all_methods), Counter(api_methods)


def sign_in(client):
    email = f"measure-{uuid.uuid4().hex[:8]}@example.com"
    client.post(f"{PREFIX}/auth/register",
                json={"name": "Measure Reader", "email": email, "password": "Hiera@Measure1", "role": "HOD"})
    tok = client.post(f"{PREFIX}/auth/login",
                      json={"email": email, "password": "Hiera@Measure1"}).json()["access_token"]
    client.post(f"{PREFIX}/departments", json={"name": "Measured Department"},
                headers={"Authorization": f"Bearer {tok}"})
    return tok


def resolve(client, token, name, cache):
    listing = LIST_PROBES.get(name)
    if listing:
        if listing not in cache:
            try:
                body = client.get(PREFIX + listing, headers={"Authorization": f"Bearer {token}"}).json()
                rows = body if isinstance(body, list) else (body.get("items") or body.get("data") or [])
                cache[listing] = str(rows[0].get("id")) if rows and isinstance(rows[0], dict) else None
            except Exception:
                cache[listing] = None
        if cache[listing]:
            return cache[listing]
    return f"missing-{name}-{uuid.uuid4().hex[:8]}"


def sweep(client, token):
    """Every documented GET, with wall-clock timings measured on the double."""
    spec = app.openapi()
    cache, rows = {}, []
    headers = {"Authorization": f"Bearer {token}"}
    for path in sorted(p for p in spec["paths"] if p.startswith(PREFIX) and "get" in spec["paths"][p]):
        filled = re.sub(r"\{(\w+)\}", lambda m: resolve(client, token, m.group(1), cache), path)
        t0 = time.perf_counter()
        resp = client.get(filled, headers=headers)
        ms = (time.perf_counter() - t0) * 1000.0
        rows.append({"path": path, "status": resp.status_code, "ms": round(ms, 2),
                     "bytes": len(resp.content)})
    return rows


def risk_model():
    """Scores the shipped function gives for the combinations the report quotes."""
    from app.api.v1.tasks import calculate_task_risk

    today = datetime.utcnow()

    def d(days):
        return (today + timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%S")

    cases = [
        ("overdue, low progress", {"deadline": d(-3), "progress": "20%", "priority": "Medium",
                                   "status": "In Progress"}, 2),
        ("2 days left, stalled", {"deadline": d(2), "progress": "30%", "priority": "Medium",
                                  "status": "In Progress"}, 2),
        ("2 days left, high priority", {"deadline": d(2), "progress": "30%", "priority": "High",
                                        "status": "In Progress"}, 5),
        ("5 days left, medium", {"deadline": d(5), "progress": "60%", "priority": "Medium",
                                 "status": "In Progress"}, 2),
        ("12 days left, on track", {"deadline": d(12), "progress": "70%", "priority": "Low",
                                    "status": "In Progress"}, 1),
        ("no deadline at all", {"deadline": "", "progress": "not a number", "priority": "Low",
                               "status": "In Progress"}, 1),
        ("completed", {"deadline": d(-3), "progress": "100%", "priority": "High",
                      "status": "Completed"}, 2),
    ]
    out = []
    for label, task, workload in cases:
        got = calculate_task_risk(dict(task), workload)
        out.append({"label": label, "score": got["risk_score"], "level": got["risk_level"],
                    "factors": got["risk_factors"]})
    return out


def suites():
    """Cases, assertions and runtime for the three suites, as they actually are."""
    rows = []
    for rel in ("backend/tests/test_api_surface.py", "backend/tests/test_workflows.py",
                "frontend/tests/calendar-utils.test.mjs"):
        text = (REPO / rel).read_text()
        asserts = (len(re.findall(r"^\s*assert[ (]", text, re.M))
                   if rel.endswith(".py") else len(re.findall(r"assert\.\w+\(", text)))
        cases = None
        if rel.endswith(".py"):
            arg = str(Path(rel).relative_to("backend"))
            proc = subprocess.run([sys.executable, "-m", "pytest", arg, "-q", "--collect-only"],
                                  capture_output=True, text=True, cwd=REPO / "backend")
            collected = len(re.findall(r"::test_[\w\[\]-]+", proc.stdout))
            m = re.search(r"(\d+) tests? collected", proc.stdout)
            cases = int(m.group(1)) if m else (collected or len(re.findall(r"^def test_", text, re.M)))
            t0 = time.perf_counter()
            run = subprocess.run([sys.executable, "-m", "pytest", arg, "-q", "-p", "no:warnings"],
                                 capture_output=True, text=True, cwd=REPO / "backend")
            secs = time.perf_counter() - t0
            passed = re.search(r"(\d+) passed", run.stdout)
            passed_n = int(passed.group(1)) if passed else 0
            rows.append({"asset": rel, "cases": passed_n or cases, "asserts": asserts,
                         "seconds": round(secs, 2), "passed": passed_n,
                         "functions": len(re.findall(r"^def test_", text, re.M))})
        else:
            t0 = time.perf_counter()
            run = subprocess.run(["node", "--test", Path(rel).name], capture_output=True, text=True,
                                 cwd=REPO / "frontend" / "tests")
            secs = time.perf_counter() - t0
            m2 = re.search(r"# pass (\d+)", run.stdout)
            cases = int(m2.group(1)) if m2 else len(re.findall(r"^test\(", text, re.M))
            rows.append({"asset": rel, "cases": cases, "asserts": asserts,
                         "seconds": round(secs, 2), "passed": cases, "functions": cases})
    return rows


def surface():
    """Files per layer, read from the tree rather than remembered."""
    fe = REPO / "frontend/src"
    api = len(list((fe / "api").glob("*.ts")))
    pages = len(list((fe / "pages").rglob("*.tsx")))
    routes = len(re.findall(r"<Route\s+path=", (fe / "App.tsx").read_text()))
    mods = [p.name for p in (REPO / "backend/app/api/v1").glob("*.py") if p.name != "__init__.py"]
    collections = sorted(set(re.findall(r"\.collection\([\"']([a-z_]+)[\"']\)",
                                         "\n".join((REPO / "backend/app").joinpath("api/v1").joinpath(m)
                                                   .read_text() for m in mods))))
    return {"api_modules": api, "page_components": pages, "routed_screens": routes,
            "route_modules": len(mods), "collections": collections,
            "store_collections": [c for c in collections if c != "test"]}


def case_names():
    """The names the runners print, so the report can list the cases it claims to have."""
    out = {}
    QUOTES = "['\"]"
    py_pat = r"^def (test_[A-Za-z0-9_]+)"
    js_pat = "test\\((" + QUOTES + ")(.*?)\\1"
    for rel in ("tests/test_api_surface.py", "tests/test_workflows.py",
                "tests/calendar-utils.test.mjs"):
        base = REPO / "backend" if rel.endswith(".py") else REPO / "frontend"
        txt = (base / rel).read_text()
        if rel.endswith(".py"):
            names = re.findall(py_pat, txt, re.M)
            names = [n[len("test_"):].replace("_", " ") for n in names]
        else:
            names = re.findall(js_pat, txt)
            names = [n[1] for n in names]
        out[rel] = names
    return out


def main():
    with TestClient(app) as client:
        assert db_session.is_memory_db(), "measurements must run on the in-memory double"
        token = sign_in(client)
        spec, per_tag, per_api, meth_all, meth_api = operations()
        rows = sweep(client, token)
    tally = Counter(r["status"] for r in rows)
    slow = sorted(rows, key=lambda r: -r["ms"])[:12]
    data = {
        "measured_at": date.today().isoformat(),
        "all_operations": sum(len(v) for v in per_tag.values()),
        "all_paths": len([p for p in spec["paths"]
                          if any(m in spec["paths"][p] for m in ("get", "post", "put", "patch", "delete"))]),
        "methods_all": dict(meth_all),
        "total_operations": sum(len(v) for v in per_api.values()),
        "documented_paths": len([p for p in spec["paths"] if p.startswith(PREFIX)]),
        "operations_per_module": {k: len(v) for k, v in sorted(per_api.items(), key=lambda kv: -len(kv[1]))},
        "operations_per_tag": {k: len(v) for k, v in sorted(per_tag.items(), key=lambda kv: -len(kv[1]))},
        "module_paths": {k: [f"{m.upper()} {p}" for m, p in v] for k, v in sorted(per_api.items())},
        "methods": dict(meth_api),
        "sweep": {"count": len(rows), "tally": {str(k): v for k, v in sorted(tally.items())},
                  "rows": rows,
                  "median_ms": round(sorted(r["ms"] for r in rows)[len(rows) // 2], 2),
                  "max_ms": max(r["ms"] for r in rows),
                  "total_bytes": sum(r["bytes"] for r in rows)},
        "slowest": slow,
        "risk": risk_model(),
        "suites": suites(),
        "surface": surface(),
        "case_names": case_names(),
    }
    OUT.write_text(json.dumps(data, indent=2))
    print(f"wrote {OUT}")
    print(f"  operations: {data['total_operations']} over {data['documented_paths']} paths; "
          f"collections: {len(data['surface']['collections'])}")
    print(f"  sweep: {data['sweep']['count']} GETs, tally {data['sweep']['tally']}, "
          f"median {data['sweep']['median_ms']} ms")
    for r in data["suites"]:
        print(f"  {r['asset']}: {r['cases']} cases, {r['asserts']} asserts, {r['seconds']} s")


if __name__ == "__main__":
    main()
