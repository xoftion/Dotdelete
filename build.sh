#!/bin/bash

set -e

echo "Starting DotX build process..."

echo "Installing Python dependencies..."
pip install --no-cache-dir -r requirements.txt

echo "Creating required directories..."
mkdir -p logs
mkdir -p backups

echo "Setting permissions..."
chmod +x start.sh

echo "Build completed successfully!"
