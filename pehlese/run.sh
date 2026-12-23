#!/bin/bash
# ./run.sh        opens on this computer only
# ./run.sh --lan  also lets phones on the same Wi-Fi join by QR code
cd "$(dirname "$0")/backend"
PY=${PYTHON:-python3}; HOST=127.0.0.1; [ "$1" = "--lan" ] && HOST=0.0.0.0 && export PEHLESE_LAN=1
echo "PehleSe: http://localhost:${PORT:-8765}"
exec "$PY" -m uvicorn app:app --host "$HOST" --port "${PORT:-8765}" --log-level warning --timeout-graceful-shutdown 1
