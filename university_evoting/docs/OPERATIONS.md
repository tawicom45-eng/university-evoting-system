## Operations notes

Running services locally (development)

1. Create and activate virtualenv

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Start Redis (for Celery) and Postgres (if using docker-compose):

```bash
docker-compose up -d redis db
```

3. Start Django dev server:

```bash
python manage.py migrate
python manage.py runserver
```

4. Start Celery worker (example systemd unit provided in `deploy/celery-worker.service`):

```bash
# run locally
CELERY_BROKER_URL=redis://localhost:6379/0 celery -A evoting_system worker -l info
```

Prometheus scraping

- Ensure `prometheus_client` is installed and allow the `/dashboard/metrics/prometheus/` endpoint to be scraped by your Prometheus server.

Testing

Run tests with:

```bash
python manage.py test
```
