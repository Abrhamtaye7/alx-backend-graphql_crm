#!/usr/bin/env python3
import sys
from datetime import datetime, timedelta, timezone

from gql import gql, Client
from gql.transport.requests import RequestsHTTPTransport


GRAPHQL_URL = "http://localhost:8000/graphql"
LOG_FILE = "/tmp/order_reminders_log.txt"


def main() -> int:
    # Compute ISO timestamps for last 7 days (UTC)
    now = datetime.now(timezone.utc)
    since = now - timedelta(days=7)

    # Transport
    transport = RequestsHTTPTransport(
        url=GRAPHQL_URL,
        verify=True,
        retries=3,
    )

    client = Client(transport=transport, fetch_schema_from_transport=False)

    # IMPORTANT:
    # This query depends on your GraphQL schema.
    # If your schema provides filters differently, adjust accordingly.
    #
    # Common patterns:
    # - orders(orderDate_Gte: "...", status: "PENDING")
    # - orders(filter: {orderDateGte: "...", status: "PENDING"})
    #
    # Start with this, then align to your schema’s actual query arguments/field names.
    query = gql(
        """
        query PendingOrders($since: DateTime!) {
          orders(orderDateGte: $since) {
            id
            customer {
              email
            }
            orderDate
          }
        }
        """
    )

    try:
        result = client.execute(query, variable_values={"since": since.isoformat()})
    except Exception as exc:
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"{ts} - ERROR querying GraphQL: {exc}\n")
        return 1

    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    orders = result.get("orders") or []

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        for o in orders:
            order_id = o.get("id")
            customer = o.get("customer") or {}
            email = customer.get("email")
            f.write(f"{ts} - Reminder: order_id={order_id}, customer_email={email}\n")

    print("Order reminders processed!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
