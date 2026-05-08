#!/bin/bash
set -e

echo "==> Starting Job Recommender API..."
cd "$(dirname "$0")"

# Activate virtualenv if present
if [ -d "venv" ]; then
  source venv/bin/activate
fi

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
