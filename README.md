# ynab-mcp

HTTP wrapper to deploy [ynab-mcp-server](https://github.com/Jtewen/ynab-mcp) on Render as a private service. Exposes the YNAB MCP tools over Streamable HTTP so they can be called by an n8n AI Agent node over Render's internal network.

## Architecture

```
n8n (Render)  ──internal network──▶  ynab-mcp (Render private service)  ──outbound HTTPS──▶  api.ynab.com
```

- **Private service** (`pserv`): no public URL, only reachable by other Render services in the same region
- **Outbound access**: private services can make outbound HTTP calls freely, so YNAB API calls work without restriction
- **Stateless**: no session state between requests — each MCP call is self-contained

## Prerequisites

- A [YNAB Personal Access Token](https://app.ynab.com/settings/developer)
- A GitHub account connected to Render
- An n8n instance on Render (same region as this service)

## Setup

### 1. Push to GitHub

```sh
gh repo create ynab-mcp --private --source . --push
```

### 2. Deploy on Render

1. Go to the [Render Dashboard](https://dashboard.render.com/) and click **New > Blueprint**
2. Connect the `ynab-mcp` GitHub repo
3. Render reads `render.yaml` and creates the private service
4. When prompted, paste your `YNAB_PAT` value (this is the only secret)

### 3. Configure n8n

In your n8n workflow, add an **AI Agent** node with an MCP tool connection:

- **URL**: `http://ynab-mcp:10000/mcp`
- **Transport**: Streamable HTTP

The service name `ynab-mcp` resolves via Render's internal DNS.

## Environment variables

| Variable | Required | Description |
|---|---|---|
| `YNAB_PAT` | Yes | YNAB Personal Access Token |
| `YNAB_DEFAULT_BUDGET_ID` | No | Lock to a single budget (skips budget selection) |
| `YNAB_READ_ONLY` | No | Set to `true` to disable write operations |
| `PORT` | No | Server port (default `10000`, set by Render) |

## Available MCP tools

These come from [ynab-mcp-server v0.2.1](https://pypi.org/project/ynab-mcp-server/0.2.1/):

- `list-budgets` — list all YNAB budgets
- `list-accounts` — list accounts for a budget
- `list-transactions` — list transactions by account or month
- `list-categories` — list categories with budgeting details
- `list-payees` — list all payees
- `list-scheduled-transactions` — list upcoming recurring transactions
- `manage-financial-overview` — get/update/refresh a high-level financial overview
- `get-month-info` — monthly budget details (age of money, totals)
- `lookup-entity-by-id` — look up account/category/payee by ID
- `lookup-payee-locations` — geographic payee data
- `manage-budgeted-amount` — assign or move money between categories
- `bulk-manage-transactions` — create/update/delete multiple transactions
- `manage-scheduled-transaction` — create/update/delete recurring transactions
- `manage-payees` — merge payee names

## Pinned versions

Dependencies are pinned in `pyproject.toml` to prevent unexpected behavior changes:

- `ynab-mcp-server==0.2.1`
- `mcp==1.9.4`
- `uvicorn==0.32.1`

To upgrade, update the version in `pyproject.toml` and redeploy.

## Local development

```sh
cp .env.example .env
# Edit .env and add your YNAB_PAT

pip install .
python app.py
# Server starts on http://localhost:10000/mcp
```
