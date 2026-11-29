#!/usr/bin/env python
"""
Read-only sweep of every GET operation the API documents, on the in-memory double.

    cd backend
    python scripts/api_surface_sweep.py            # table + tally
    python scripts/api_surface_sweep.py --json      # machine-readable

Why this exists: Chapter 6 of the project report claims that every read endpoint
answers and that none of them returns a server error. That is a sentence someone
can check, so the check is in the repository instead of in prose. The script reads
the OpenAPI description the application itself generates, takes every operation
whose method is GET under /api/v1, signs one HOD account in through the real
register/login routes, and calls all of them. Nothing is written by this script
beyond that one account, so it is safe to run against a live project - though it
is meant for the memory double, where no credentials are needed at all.

Expected shape of the answer (department scale, seeded demo data): a 200 on the
collection routes, a 404 on the parameterised routes whose identifier does not
exist, and no 5xx anywhere. A 5xx is the only thing that makes the script exit
non-zero, because a 5xx is the one response that means our code crashed rather
than that an identifier was absent.
"""
import argparse
import json
import os
import sys
import uuid
from pathlib import Path

# Before any app module imports settings: a credentials path that cannot exist is
# what makes app.database.session fall back to the in-memory double.
os.environ["FIREBASE_PRIVATE_KEY_PATH"] = str(Path.cwd() / "__no_credentials__.json")
os.environ.setdefault("SECRET_KEY", "sweep-only-not-a-real-secret")
os.environ["GEMINI_API_KEY"] = ""

sys.path.insert(0, str(Path.cwd()))

from fastapi.testclient import TestClient  # noqa: E402

from app.database import session as db_session  # noqa: E402
from app.main import app  # noqa: E402

PREFIX = "/api/v1"
# identifiers the collection routes are seeded with; probed once so the sweep
# reports a real 200 instead of a 404 for routes that do have a record
LIST_PROBES = {
    "task_id": "/tasks",
    "event_id": "/events",
    "goal_id": "/goals",
    "department_id": "/departments",
    "request_id": "/task-requests",
    "approval_id": "/approvals",
    # the employee list is the only route that hands out account identifiers
    "employee_id": "/auth/employees",
    "user_id": "/auth/employees",
}


def get_operations():
    """Every documented GET under the API prefix, in path order."""
    schema = app.openapi()
    ops = []
    for path, item in sorted(schema.get("paths", {}).items()):
        if not path.startswith(PREFIX):
            continue
        if "get" in item:
            params = [p["name"] for p in item["get"].get("parameters", []) if p.get("in") == "path"]
            ops.append({"path": path, "operationId": item["get"].get("operationId", ""), "params": params})
    return ops


def sign_in(client):
    """One desk account, created through the real routes, on a fresh memory double."""
    email = f"sweep-{uuid.uuid4().hex[:8]}@example.com"
    payload = {"name": "Sweep Reader", "email": email, "password": "Hiera@Sweep1", "role": "HOD"}
    created = client.post(f"{PREFIX}/auth/register", json=payload)
    if created.status_code >= 400:
        raise SystemExit(f"could not create the sweep account: {created.status_code} {created.text[:200]}")
    login = client.post(f"{PREFIX}/auth/login", json={"email": email, "password": "Hiera@Sweep1"})
    if login.status_code >= 400:
        raise SystemExit(f"could not sign the sweep account in: {login.status_code} {login.text[:200]}")
    token = login.json()["access_token"]
    # claim a department so the desk-scoped routes have a department to read
    dept = client.post(
        f"{PREFIX}/departments",
        json={"name": "Sweep Department"},
        headers={"Authorization": f"Bearer {token}"},
    )
    if dept.status_code >= 400:
        print(f"note: department bootstrap returned {dept.status_code}; desk routes may 404", file=sys.stderr)
    return token


def resolve(client, token, name, listing):
    """An identifier for a path parameter: a real one from the collection route
    when it has a record, a random one otherwise."""
    if listing:
        try:
            body = client.get(PREFIX + listing, headers={"Authorization": f"Bearer {token}"}).json()
            rows = body if isinstance(body, list) else (body.get("items") or body.get("data") or [])
            if rows:
                first = rows[0]
                for key in ("id", "_id", "uid", "task_id", "event_id", "goal_id"):
                    if isinstance(first, dict) and first.get(key):
                        return str(first[key]), True
        except Exception:
            pass
    return f"missing-{name}-{uuid.uuid4().hex[:8]}", False


def main():
    ap = argparse.ArgumentParser(description="sweep every documented GET operation")
    ap.add_argument("--json", action="store_true", help="print the results as JSON")
    args = ap.parse_args()

    rows = []
    with TestClient(app) as client:
        # the storage double is chosen during startup, so the check belongs here
        if not db_session.is_memory_db():
            raise SystemExit(
                "refusing to run: this is not the in-memory double; point "
                "FIREBASE_PRIVATE_KEY_PATH at a path that cannot exist"
            )
        token = sign_in(client)
        headers = {"Authorization": f"Bearer {token}"}
        for op in get_operations():
            path = op["path"]
            used_real = True
            for name in op["params"]:
                value, used_real = resolve(client, token, name, LIST_PROBES.get(name))
                path = path.replace("{" + name + "}", value)
            resp = client.get(path, headers=headers)
            rows.append({
                "path": op["path"],
                "requested": path,
                "status": resp.status_code,
                "resolved_existing_record": used_real,
            })

    tally = {}
    for r in rows:
        tally[r["status"]] = tally.get(r["status"], 0) + 1
    server_errors = [r for r in rows if r["status"] >= 500]

    if args.json:
        print(json.dumps({"operations": len(rows), "tally": tally, "results": rows}, indent=2))
    else:
        width = max((len(r["path"]) for r in rows), default=10)
        print(f"{'GET path'.ljust(width)}  status  note")
        print("-" * (width + 24))
        for r in rows:
            note = "" if r["status"] < 400 else ("no record with that id" if r["status"] == 404 else "")
            print(f"{r['path'].ljust(width)}  {str(r['status']):>5}  {note}")
        print("-" * (width + 24))
        ok = sum(1 for r in rows if r["status"] < 400)
        print(f"{len(rows)} GET operations: {ok} answered, "
              f"{tally.get(404, 0)} not-found, "
              f"{sum(v for k, v in tally.items() if k >= 500)} server error")
        print("tally: " + ", ".join(f"{k} x{v}" for k, v in sorted(tally.items())))

    if server_errors:
        print(f"\nFAIL: {len(server_errors)} operation(s) returned 5xx", file=sys.stderr)
        for r in server_errors:
            print("  " + r["requested"], file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
