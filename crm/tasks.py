from __future__ import annotations

from celery import shared_task
from datetime import datetime
import requests
from gql import gql, Client
from gql.transport.requests import RequestsHTTPTransport

GRAPHQL_URL = "http://localhost:8000/graphql"
LOG_PATH = "/tmp/crm_report_log.txt"



@shared_task
def generate_crm_report():
    log_path = "/tmp/crm_report_log.txt"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    transport = RequestsHTTPTransport(
        url="http://localhost:8000/graphql",
        verify=True,
        retries=3,
    )
    client = Client(transport=transport, fetch_schema_from_transport=False)

    # Adjust field names ONLY if your schema differs
    query = gql(
        """
        query {
          totalCustomers
          totalOrders
          totalRevenue
        }
        """
    )

    try:
        result = client.execute(query)
        customers = result.get("totalCustomers")
        orders = result.get("totalOrders")
        revenue = result.get("totalRevenue")

        with open(log_path, "a", encoding="utf-8") as f:
            f.write(
                f"{timestamp} - Report: {customers} customers, {orders} orders, {revenue} revenue\n"
            )
    except Exception as exc:
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(f"{timestamp} - ERROR generating report: {exc}\n")
