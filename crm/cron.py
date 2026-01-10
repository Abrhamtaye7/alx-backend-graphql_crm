from __future__ import annotations

from datetime import datetime
import os
import requests


LOG_PATH = "/tmp/crm_heartbeat_log.txt"
GRAPHQL_URL = "http://localhost:8000/graphql"
LOW_STOCK_LOG = "/tmp/low_stock_updates_log.txt"



def update_low_stock() -> None:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    mutation = """
    mutation {
      updateLowStockProducts {
        success
        message
        updatedProducts {
          name
          stock
        }
      }
    }
    """

    try:
        resp = requests.post(GRAPHQL_URL, json={"query": mutation}, timeout=10)
        resp.raise_for_status()
        payload = resp.json()

        data = (payload or {}).get("data", {}) or {}
        result = data.get("updateLowStockProducts") or {}

        updated_products = result.get("updatedProducts") or []
        message = result.get("message") or "No message"

        with open(LOW_STOCK_LOG, "a", encoding="utf-8") as f:
            f.write(f"{timestamp} - {message}\n")
            for p in updated_products:
                name = p.get("name")
                stock = p.get("stock")
                f.write(f"{timestamp} - Updated product: {name}, new_stock={stock}\n")

    except Exception as exc:
        with open(LOW_STOCK_LOG, "a", encoding="utf-8") as f:
            f.write(f"{timestamp} - ERROR running low stock update: {exc}\n")


def log_crm_heartbeat() -> None:
    """
    Logs a heartbeat line every time it's run.
    Optionally pings the GraphQL 'hello' field to verify responsiveness.
    """
    timestamp = datetime.now().strftime("%d/%m/%Y-%H:%M:%S")

    # Optional GraphQL health check
    gql_status = "GQL=SKIPPED"
    try:
        payload = {"query": "query { hello }"}
        resp = requests.post(GRAPHQL_URL, json=payload, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            # If the endpoint responds with data.hello, we mark OK
            if isinstance(data, dict) and data.get("data", {}).get("hello") is not None:
                gql_status = "GQL=OK"
            else:
                gql_status = "GQL=BAD_RESPONSE"
        else:
            gql_status = f"GQL=HTTP_{resp.status_code}"
    except Exception:
        gql_status = "GQL=ERROR"

    line = f"{timestamp} CRM is alive {gql_status}\n"

    # Ensure append mode
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(line)
