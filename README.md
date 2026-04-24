# hwjung-starbucks

Sample program: list WhaTap projects (pcode, name, API token) via the WhaTap Open API.

## Setup

```bash
cp .env.example .env
# edit .env and set WHATAP_API_TOKEN (account token)
# WHATAP_API_URL is optional — defaults to https://api.whatap.io
```

## Run

```bash
uv run --env-file .env main.py
```

Or with shell env vars:

```bash
export WHATAP_API_TOKEN="<account-token>"
uv run main.py
```

## What it does

`GET {WHATAP_API_URL}/open-mcp/api/json/projects` with header
`x-whatap-token: <account-token>`, then prints each project's
`projectCode`, `projectName`, and `apiToken`.
