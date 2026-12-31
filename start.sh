#!/usr/bin/env bash
set -e

uvicorn triage.api:app --host 0.0.0.0 --port 8000 &
API_PID=$!

# Open the page only once the API accepts connections
until (exec 3<>/dev/tcp/127.0.0.1/8000) 2>/dev/null; do
  kill -0 "$API_PID"
  sleep 1
done

streamlit run app.py --server.port=8080 --server.address=0.0.0.0 --server.headless=true &

# If either process stops, exit so Cloud Run restarts the container
wait -n
exit 1
