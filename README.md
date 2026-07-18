# 09 — On-Premises Gateway Status Checker

Lists every on-premises data gateway the caller can see and tests each
of its configured data sources, so a dead gateway or an expired
database password shows up as a one-line `FAIL` in a script run
instead of a flood of failed-refresh emails.

## What it does

1. Lists gateways visible to the calling identity.
2. Lists each gateway's configured data sources.
3. Calls the data source status endpoint for each one and reports
   `OK` or the specific connection error.
4. With `--fail-on-error`, exits non-zero if anything is broken — drop
   it into a scheduled health check that pages someone on failure.

## Prerequisites

- Python 3.9+
- An Azure AD app registration with `Gateway.Read.All` (Power BI
  Service application permission), admin-consented. Gateway visibility
  is scoped to gateways the identity has been given access to (as a
  gateway admin), so the service principal (or the user account behind
  it, if using delegated auth) needs to be added as a gateway admin.
- Environment variables `PBI_TENANT_ID`, `PBI_CLIENT_ID`,
  `PBI_CLIENT_SECRET` set (see the repo-root [.env.example](.env.example)).

## Install

```bash
pip install -r requirements.txt
```

## Usage

```bash
python gateway_status.py
```

As a scheduled health check that fails loudly:

```bash
python gateway_status.py --fail-on-error
```

## Sample output

```
Gateway: OnPrem-SQL-Gateway (a1b2...) - type: Resource
  [OK] SQLPROD01;SalesDB
  [FAIL] SQLPROD02;ArchiveDB: ERROR: Login failed for user 'svc_pbi'
```
