from __future__ import annotations

from celery import shared_task
from datetime import datetime
import requests

GRAPHQL_URL = "http://localhost:8000/graphql"
LOG_PATH = "/tmp/crm_report_log.txt"


@shared_task
def generate_crm_report() -> None:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # NOTE: You must align field names with your actual GraphQL schema.
    # Common patterns:
    # - customersCount / totalCustomers
    # - ordersCount / totalOrders
    # - totalRevenue
    query = """
    query {
      totalCustomers
      totalOrders
      totalRevenue
    }
    """

    try:
        resp = requests.post(GRAPHQL_URL, json={"query": query}, timeout=15)
        resp.raise_for_status()
        payload = resp.json()

        data = (payload or {}).get("data") or {}
        customers = data.get("totalCustomers")
        orders = data.get("totalOrders")
        revenue = data.get("totalRevenue")

        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(
                f"{timestamp} - Report: {customers} customers, {orders} orders, {revenue} revenue\n"
            )
    except Exception as exc:
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(f"{timestamp} - ERROR generating report: {exc}\n")
