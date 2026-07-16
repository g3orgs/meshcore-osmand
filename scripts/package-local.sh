#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
  echo "usage: $0 http://LAN-IP:PORT" >&2
  echo "example: $0 http://192.168.1.50:8080" >&2
  exit 2
fi

base_url=${1%/}
if [[ ! "$base_url" =~ ^https?://[^[:space:]]+$ ]]; then
  echo "base URL must start with http:// or https:// and contain no spaces" >&2
  exit 2
fi

if [[ ! -d build/obf || ! -f build/source-manifest.json ]]; then
  echo "missing build/obf or build/source-manifest.json; build the OBF files first" >&2
  exit 1
fi

PYTHONPATH=src python3 -m meshcore_osmand package \
  --obf-dir build/obf \
  --output-dir dist \
  --base-url "$base_url" \
  --source-manifest build/source-manifest.json

echo "Local plugin prepared for $base_url/meshcore-repeaters.osf"
echo "Start the server with: docker compose up -d"
