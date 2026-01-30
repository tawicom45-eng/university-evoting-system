#!/usr/bin/env bash
set -euo pipefail

# Simple helper to run the Django dev server using the local virtualenv
# Usage: ./run_dev.sh [host] [port]
# Defaults: host=0.0.0.0, port=8000

HOST=${1:-0.0.0.0}
PORT=${2:-8000}

# Activate venv
if [ -f .venv/bin/activate ]; then
  source .venv/bin/activate
fi

export DJANGO_SETTINGS_MODULE=evoting_system.settings
export DJANGO_DEBUG=True

python manage.py runserver "$HOST:$PORT"
