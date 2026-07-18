#!/usr/bin/env python3
"""Check the health of on-premises data gateways and their data sources.

Lists every gateway visible to the caller, its status, and the status
of each configured data source, so a gateway going offline shows up as
a quick script run instead of "why did every refresh fail this
morning?" panic.
"""
import argparse
import sys
from pathlib import Path

import requests

from pbi_auth import API_ROOT, get_auth_header


def get_gateways() -> list[dict]:
    url = f"{API_ROOT}/gateways"
    resp = requests.get(url, headers=get_auth_header(), timeout=30)
    resp.raise_for_status()
    return resp.json().get("value", [])


def get_datasources(gateway_id: str) -> list[dict]:
    url = f"{API_ROOT}/gateways/{gateway_id}/datasources"
    resp = requests.get(url, headers=get_auth_header(), timeout=30)
    if resp.status_code != 200:
        return []
    return resp.json().get("value", [])


def check_datasource_status(gateway_id: str, datasource_id: str) -> str:
    url = f"{API_ROOT}/gateways/{gateway_id}/datasources/{datasource_id}/status"
    resp = requests.get(url, headers=get_auth_header(), timeout=30)
    if resp.status_code == 200:
        return "OK"
    try:
        detail = resp.json().get("error", {}).get("message", resp.text)
    except ValueError:
        detail = resp.text
    return f"ERROR: {detail}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fail-on-error", action="store_true", help="Exit non-zero if any data source check fails")
    args = parser.parse_args()

    print("Fetching gateways...")
    gateways = get_gateways()
    if not gateways:
        print("No gateways visible to this app/service principal.")
        return

    any_failure = False
    for gw in gateways:
        print(f"\nGateway: {gw.get('name')} ({gw.get('id')}) - type: {gw.get('type', 'n/a')}")
        datasources = get_datasources(gw["id"])
        if not datasources:
            print("  (no data sources configured, or not visible)")
            continue
        for ds in datasources:
            status = check_datasource_status(gw["id"], ds["id"])
            marker = "OK" if status == "OK" else "FAIL"
            if status != "OK":
                any_failure = True
            print(f"  [{marker}] {ds.get('datasourceName', ds.get('connectionDetails', 'unknown'))}: {status}")

    if args.fail_on_error and any_failure:
        sys.exit(1)


if __name__ == "__main__":
    main()
