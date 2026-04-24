"""List WhaTap projects (pcode, name, project API token) via the Open API.

Usage:
    export WHATAP_API_TOKEN="<account-token>"
    # WHATAP_API_URL is optional (defaults to https://api.whatap.io)
    uv run main.py

Or with a .env file:
    uv run --env-file .env main.py
"""

from __future__ import annotations

import os
import sys
from typing import Any

import httpx

DEFAULT_API_URL = "https://api.whatap.io"
PROJECTS_PATH = "/open-mcp/api/json/projects"
REQUEST_TIMEOUT = 30.0


def fetch_projects(base_url: str, account_token: str) -> list[dict[str, Any]]:
    url = f"{base_url.rstrip('/')}{PROJECTS_PATH}"
    headers = {"x-whatap-token": account_token}

    with httpx.Client(timeout=REQUEST_TIMEOUT) as client:
        res = client.get(url, headers=headers)
        res.raise_for_status()
        body = res.json()

    # Endpoint returns either {"data": [...]} or a bare list — match the TS client.
    if isinstance(body, dict) and "data" in body:
        return body["data"]
    if isinstance(body, list):
        return body
    raise RuntimeError(f"Unexpected response shape: {type(body).__name__}")


def render_table(projects: list[dict[str, Any]]) -> str:
    headers = ("PCODE", "PROJECT NAME", "API TOKEN")
    rows = [
        (
            str(p.get("projectCode", "")),
            str(p.get("projectName", "")),
            str(p.get("apiToken", "")),
        )
        for p in projects
    ]

    widths = [
        max(len(headers[i]), *(len(r[i]) for r in rows)) if rows else len(headers[i])
        for i in range(3)
    ]

    def fmt(row: tuple[str, str, str]) -> str:
        return "  ".join(cell.ljust(widths[i]) for i, cell in enumerate(row))

    sep = "  ".join("-" * w for w in widths)
    return "\n".join([fmt(headers), sep, *(fmt(r) for r in rows)])


def main() -> int:
    base_url = os.environ.get("WHATAP_API_URL") or DEFAULT_API_URL
    account_token = os.environ.get("WHATAP_API_TOKEN")

    if not account_token:
        print(
            "ERROR: set WHATAP_API_TOKEN environment variable.",
            file=sys.stderr,
        )
        return 2

    try:
        projects = fetch_projects(base_url, account_token)
    except httpx.HTTPStatusError as e:
        print(
            f"ERROR: WhaTap API returned {e.response.status_code}: {e.response.text}",
            file=sys.stderr,
        )
        return 1
    except httpx.HTTPError as e:
        print(f"ERROR: HTTP request failed: {e}", file=sys.stderr)
        return 1

    if not projects:
        print("(no projects found)")
        return 0

    print(render_table(projects))
    print(f"\nTotal: {len(projects)} project(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
