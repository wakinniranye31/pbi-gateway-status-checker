"""Shared Power BI REST API authentication helper.

Acquires an access token for the Power BI REST API using an Azure AD
app registration (client-credentials flow via MSAL). Every script in
this toolkit that talks to the REST API imports this module instead of
duplicating auth logic.

Required environment variables (see ../.env.example):
    PBI_TENANT_ID      Azure AD tenant ID
    PBI_CLIENT_ID      App registration (client) ID
    PBI_CLIENT_SECRET  App registration client secret

The app registration needs the "Power BI Service" API permission(s)
relevant to the script you're running (e.g. Dataset.ReadWrite.All,
Report.Read.All, Workspace.ReadWrite.All), granted admin consent, and
either the Fabric/Power BI Admin API allowed for service principals or
the service principal added as a member of the target workspace(s).
"""
import os
import sys

import msal

AUTHORITY_TEMPLATE = "https://login.microsoftonline.com/{tenant_id}"
SCOPE = ["https://analysis.windows.net/powerbi/api/.default"]
API_ROOT = "https://api.powerbi.com/v1.0/myorg"


def _require_env() -> tuple[str, str, str]:
    tenant_id = os.environ.get("PBI_TENANT_ID")
    client_id = os.environ.get("PBI_CLIENT_ID")
    client_secret = os.environ.get("PBI_CLIENT_SECRET")

    missing = [
        name
        for name, value in (
            ("PBI_TENANT_ID", tenant_id),
            ("PBI_CLIENT_ID", client_id),
            ("PBI_CLIENT_SECRET", client_secret),
        )
        if not value
    ]
    if missing:
        sys.exit(
            "Missing required environment variable(s): "
            f"{', '.join(missing)}.\n"
            "Copy .env.example to .env, fill in your Azure AD app "
            "registration details, and load it before running any "
            "script (e.g. with python-dotenv, or `set -a; source .env; "
            "set +a` in bash / `Get-Content .env` in PowerShell)."
        )
    return tenant_id, client_id, client_secret


def get_access_token() -> str:
    """Return a bearer token for the Power BI REST API."""
    tenant_id, client_id, client_secret = _require_env()

    app = msal.ConfidentialClientApplication(
        client_id,
        authority=AUTHORITY_TEMPLATE.format(tenant_id=tenant_id),
        client_credential=client_secret,
    )
    result = app.acquire_token_for_client(scopes=SCOPE)
    if "access_token" not in result:
        sys.exit(
            "Failed to acquire access token: "
            f"{result.get('error')}: {result.get('error_description')}"
        )
    return result["access_token"]


def get_auth_header() -> dict:
    """Return a ready-to-use Authorization header dict."""
    return {"Authorization": f"Bearer {get_access_token()}"}
