#!/bin/bash
set -e

# echo "Creating superuser..."
# python -m app.cli

echo "Starting server..."
exec uvicorn app.server:app --host=${HOST} --port=${PORT_API} --reload
