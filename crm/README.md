# CRM Celery Report Scheduler (Optional Task 4)

## Requirements
- Redis installed and running
- Python dependencies installed

## Setup

### 1) Install Redis
Ubuntu/Debian:
- sudo apt-get update
- sudo apt-get install redis-server
- sudo systemctl enable redis-server
- sudo systemctl start redis-server

Verify:
- redis-cli ping
Expected: PONG

### 2) Install Python dependencies
- pip install -r requirements.txt

### 3) Run migrations
- python manage.py migrate

### 4) Start Django
- python manage.py runserver

### 5) Start Celery worker
- celery -A crm worker -l info

### 6) Start Celery Beat
- celery -A crm beat -l info

## Verify
Check:
- /tmp/crm_report_log.txt

Expected log format:
YYYY-MM-DD HH:MM:SS - Report: X customers, Y orders, Z revenue
