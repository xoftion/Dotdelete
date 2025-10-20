#!/bin/bash

set -e

echo "Starting DotX application..."

echo "Verifying directories..."
mkdir -p logs
mkdir -p backups

echo "Starting Flask with Gunicorn..."
exec gunicorn --bind 0.0.0.0:5000 --workers 2 --timeout 120 --access-logfile logs/access.log --error-logfile logs/error.log app:app
