#!/usr/bin/env bash
set -euo pipefail

version="2026-07-05"
expected_sha256="b8cf9fa25357b8d056df8182e947fd14cd3199884023119652b4752ad2cd1306"
url="https://download.osmand.net/night-builds/OsmAndMapCreator-${version}.zip"
destination="${1:-tools/OsmAndMapCreator}"
archive="${RUNNER_TEMP:-/tmp}/OsmAndMapCreator-${version}.zip"

if [[ -x "$destination/utilities.sh" ]]; then
  exit 0
fi

curl --fail --location --retry 3 --retry-all-errors --output "$archive" "$url"
echo "$expected_sha256  $archive" | sha256sum --check --strict
mkdir -p "$destination"
unzip -q "$archive" -d "$destination"
chmod +x "$destination/utilities.sh" "$destination/inspector.sh"
