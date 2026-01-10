from __future__ import annotations

from datetime import datetime
import os
from gql import gql, Client
from gql.transport.requests import RequestsHTTPTransport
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


def log_crm_heartbeat():
    """
    Logs a heartbeat message every time it's run.
    Optionally queries the GraphQL hello field to verify responsiveness.
    """
    log_path = "/tmp/crm_heartbeat_log.txt"
    timestamp = datetime.now().strftime("%d/%m/%Y-%H:%M:%S")

    status = "GQL=SKIPPED"
    try:
        transport = RequestsHTTPTransport(url="http://localhost:8000/graphql", verify=True, retries=3)
        client = Client(transport=transport, fetch_schema_from_transport=False)

        query = gql("query { hello }")
        result = client.execute(query)

        if isinstance(result, dict) and result.get("hello") is not None:
            status = "GQL=OK"
        else:
            status = "GQL=BAD_RESPONSE"
    except Exception:
        status = "GQL=ERROR"

    with open(log_path, "a", encoding="utf-8") as f:
        f.write(f"{timestamp} CRM is alive {status}\n")