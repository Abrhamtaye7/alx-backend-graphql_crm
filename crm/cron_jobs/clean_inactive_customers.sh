#!/bin/bash
# Deletes customers with no orders since 1 year ago and logs result.

# Move to the project root (where manage.py lives)
PROJECT_ROOT="$(cd "$(crm "$0")/../.." && pwd)"

# Activate venv if your project uses one (recommended).
# If you don't use a venv, you may remove these two lines.
if [ -f "$PROJECT_ROOT/venv/bin/activate" ]; then
  source "$PROJECT_ROOT/venv/bin/activate"
fi

LOG_FILE="/tmp/customer_cleanup_log.txt"
TIMESTAMP="$(date '+%Y-%m-%d %H:%M:%S')"

# Run Django shell with an inline Python script.
# Assumptions (typical CRM schema):
# - Customer model: crm.models.Customer
# - Order model: crm.models.Order
# - Order has fields: customer (FK), order_date (Date/DateTime)
# If your app labels/models differ, update the imports/field names accordingly.
DELETED_COUNT=$(
  cd "$PROJECT_ROOT" && python manage.py shell -c "
from datetime import timedelta
from django.utils import timezone
from django.db.models import Q

from crm.models import Customer, Order

cutoff = timezone.now() - timedelta(days=365)

inactive_customers = Customer.objects.exclude(
    id__in=Order.objects.filter(order_date__gte=cutoff).values_list('customer_id', flat=True)
)

count = inactive_customers.count()
inactive_customers.delete()
print(count)
" 2>/dev/null
)

# If python printed nothing for any reason, set 0 (safer than empty).
if [ -z "$DELETED_COUNT" ]; then
  DELETED_COUNT=0
fi

echo "$TIMESTAMP - Deleted inactive customers: $DELETED_COUNT" >> "$LOG_FILE"