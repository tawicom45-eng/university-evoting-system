## Dashboard module

This document describes the `dashboard` app endpoints and how to enable additional metrics.

- Public dashboard (staff-only): `/dashboard/`
- Metrics JSON (staff-only): `/dashboard/metrics/timeseries/`
- CSV export: `/dashboard/metrics/export.csv`
- Prometheus endpoint: `/dashboard/metrics/prometheus/` (requires `prometheus_client`)

To enable Prometheus metrics, install the dependency:

```bash
pip install prometheus_client
```

Then configure your Prometheus server to scrape `http://<host>/dashboard/metrics/prometheus/`.

If your project's models use non-standard timestamp fields for counting (e.g. `created_on`), edit `evoting_system/settings.py` and add a mapping or contact the dev to update `dashboard.views.metrics_timeseries`.
