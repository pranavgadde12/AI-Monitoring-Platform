#!/bin/bash
set -e

# Extract host and port from DATABASE_URL
DATABASE_URL="${DATABASE_URL:-postgresql://user:password@postgres:5432/ai_ops_copilot}"

# Parse the URL to get host and port
# Format: postgresql://user:password@host:port/database
HOST=$(echo $DATABASE_URL | sed -n 's/.*@\([^:]*\).*/\1/p')
PORT=$(echo $DATABASE_URL | sed -n 's/.*:\([0-9]*\)\/.*/\1/p')

echo "Waiting for PostgreSQL at $HOST:$PORT..."

# Wait for PostgreSQL to be ready
while ! pg_isready -h "$HOST" -p "$PORT" -U user > /dev/null 2>&1; do
  echo "PostgreSQL is unavailable - sleeping for 5 seconds..."
  sleep 5
done

echo "PostgreSQL is ready!"

# Start the application
exec "$@"
