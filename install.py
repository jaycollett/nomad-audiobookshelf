#!/usr/bin/env python3
"""Install Audiobookshelf as a Project N.O.M.A.D. custom app, using NOMAD's own HTTP API.

    python3 install.py http://YOUR-NOMAD

Reads app.json from the same folder. Only creates the app: it never edits, deletes or
overwrites an existing one, and it never sends NOMAD's "install anyway" flag.
"""
import argparse
import json
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

DEFAULT_STORAGE = "/opt/project-nomad/storage"
SERVICE = "nomad_custom_audiobookshelf"  # NOMAD derives this from the display name
INSTALL_TIMEOUT = 900  # seconds; the image is a few hundred MB


def call(base, method, path, body=None):
    """Return (status, parsed JSON). HTTP errors are returned, not raised."""
    req = urllib.request.Request(
        base + path,
        method=method,
        data=None if body is None else json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            status, raw = resp.status, resp.read()
    except urllib.error.HTTPError as err:
        status, raw = err.code, err.read()
    except OSError as err:
        sys.exit(f"Cannot reach NOMAD at {base}: {err}")
    try:
        return status, json.loads(raw)
    except ValueError:
        sys.exit(f"{base}{path} did not return JSON (HTTP {status}). Is this a NOMAD address?")


def port_answers(base, port):
    """NOMAD's own port check only sees Docker containers, so also try to connect."""
    try:
        with socket.create_connection((urllib.parse.urlsplit(base).hostname, port), timeout=3):
            return True
    except OSError:
        return False


def differences(current, wanted):
    keys = ("image", "ports", "volumes", "memory_mb", "cpus")
    return [f"  {k}: installed {current.get(k)!r}, wanted {wanted[k]!r}"
            for k in keys if current.get(k) != wanted[k]]


def main():
    ap = argparse.ArgumentParser(description="Install Audiobookshelf as a NOMAD custom app.")
    ap.add_argument("nomad", help="NOMAD address, for example http://YOUR-NOMAD")
    ap.add_argument("--port", type=int, help="host port to use instead of the one in app.json")
    ap.add_argument("--storage", default=DEFAULT_STORAGE,
                    help=f"NOMAD storage folder on the NOMAD machine (default {DEFAULT_STORAGE})")
    ap.add_argument("--dry-run", action="store_true", help="run the checks, install nothing")
    args = ap.parse_args()

    base = args.nomad.rstrip("/")
    if not base.startswith(("http://", "https://")):
        base = "http://" + base

    app = json.loads((Path(__file__).resolve().parent / "app.json").read_text())
    for vol in app["volumes"]:
        vol["host_path"] = vol["host_path"].replace(DEFAULT_STORAGE, args.storage.rstrip("/"), 1)
    if args.port:
        app["ports"][0]["host"] = args.port
    port = app["ports"][0]["host"]

    status, existing = call(base, "GET", f"/api/system/services/custom/{SERVICE}")
    if status == 200:
        diff = differences(existing["app"], app)
        if diff:
            print("Audiobookshelf is already installed with different settings:")
            print("\n".join(diff))
            sys.exit("Nothing changed. Use Supply Depot > Manage > Edit to change settings.")
        print("Audiobookshelf is already installed with these settings. Nothing to do.")
        return
    if status != 404:
        sys.exit(f"Unexpected answer from NOMAD (HTTP {status}): {existing}")

    status, check = call(base, "POST", "/api/system/services/preflight-custom", {
        "image": app["image"],
        "ports": [port],
        "volumes": app["volumes"],
    })
    if status != 200:
        sys.exit(f"NOMAD's pre-flight check failed (HTTP {status}): {check}")
    problems = check.get("blocked", []) + [
        f"Port {c['port']} is already in use by {c['usedBy']}. Pick another with --port."
        for c in check.get("portConflicts", [])
    ]
    if not check.get("portConflicts") and port_answers(base, port):
        problems.append(f"Something outside Docker already answers on port {port}. "
                        "Pick another with --port.")
    warnings = check.get("resourceWarnings", [])
    for warning in warnings:
        print(f"Warning from NOMAD: {warning}")
    if problems:
        sys.exit("Not installed:\n  " + "\n  ".join(problems))
    if args.dry_run:
        print("Dry run, nothing installed. "
              + ("See the warnings above; NOMAD may refuse the install." if warnings
                 else "Checks passed."))
        return

    status, result = call(base, "POST", "/api/system/services/custom", app)
    if status != 200 or not result.get("success"):
        sys.exit(f"NOMAD refused the install (HTTP {status}): {result.get('message', result)}")

    print("NOMAD is pulling the image and starting the container...")
    deadline = time.time() + INSTALL_TIMEOUT
    while time.time() < deadline:
        time.sleep(3)
        _, services = call(base, "GET", "/api/system/services")
        svc = next((s for s in services if s["service_name"] == SERVICE), None)
        if svc is None:
            sys.exit("The install failed and NOMAD removed the app. See the Installation "
                     "Activity panel in the Supply Depot, and the NOMAD logs.")
        if svc["installed"] and svc["status"] == "running":
            print(f"Installed. Open the Supply Depot, or go to port {port} on your NOMAD.")
            return
    sys.exit("Timed out waiting. Check the Supply Depot before trying again.")


if __name__ == "__main__":
    main()
