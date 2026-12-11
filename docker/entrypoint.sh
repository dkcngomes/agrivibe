#!/usr/bin/env bash
set -Eeuo pipefail

children=()
public_port="${PORT:-7860}"

stop_children() {
  local pid
  for pid in "${children[@]}"; do
    kill "$pid" 2>/dev/null || true
  done
  for pid in "${children[@]}"; do
    wait "$pid" 2>/dev/null || true
  done
}
trap stop_children EXIT INT TERM

wait_for_http() {
  local service="$1" url="$2" expected="$3" attempts=90
  echo "Waiting for ${service} at ${url}..."
  for ((attempt = 1; attempt <= attempts; attempt++)); do
    if /usr/local/bin/python - "$url" "$expected" <<'PY'
import sys
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

url, expected = sys.argv[1:]
try:
    with urlopen(url, timeout=2) as response:
        status = response.status
except HTTPError as error:
    status = error.code
except (URLError, TimeoutError, OSError):
    raise SystemExit(1)

if expected == "any-http":
    # Streamable HTTP endpoints may answer a plain GET with 405 or 406. A 404
    # means the configured endpoint itself was not found.
    raise SystemExit(0 if 200 <= status < 400 or status in (405, 406) else 1)
raise SystemExit(0 if status == int(expected) else 1)
PY
    then
      echo "${service} is ready."
      return 0
    fi
    sleep 2
  done

  echo "${service} did not become ready at ${url}." >&2
  return 1
}

# Open the public Render port before the internal services. Render forwards a
# web service to the first detected HTTP listener, so Gradio must bind first.
cd /app/frontend
export GRADIO_SERVER_NAME="0.0.0.0"
export GRADIO_SERVER_PORT="$public_port"
/opt/frontend-venv/bin/python app.py &
children+=("$!")
wait_for_http "agrivibe-gradio-frontend" "http://127.0.0.1:${public_port}/" 200

cd /app/mcp
/opt/mcp-venv/bin/fieldsat --transport http --host 0.0.0.0 --port 8001 &
children+=("$!")
wait_for_http "agrivibe-mcp-server" "http://127.0.0.1:8001/mcp" any-http

cd /app/backend
/opt/backend-venv/bin/uvicorn agrivibe.main:app --host 0.0.0.0 --port 8000 &
children+=("$!")
wait_for_http "agrivibe-backend-server" "http://127.0.0.1:8000/health" 200

echo "All AgriVibe services are ready."
wait -n "${children[@]}"
echo "An AgriVibe service exited; stopping the container." >&2
exit 1
