#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 3 ]]; then
  echo "usage: $0 MAPCREATOR_DIR OSM_DIR OBF_DIR" >&2
  exit 2
fi

mapcreator_dir=$(realpath "$1")
osm_dir=$(realpath "$2")
obf_dir=$(mkdir -p "$3" && realpath "$3")

if [[ ! -x "$mapcreator_dir/utilities.sh" ]]; then
  echo "missing executable: $mapcreator_dir/utilities.sh" >&2
  exit 1
fi

shopt -s nullglob
inputs=("$osm_dir"/meshcore-repeaters-*.osm)
if [[ ${#inputs[@]} -ne 3 ]]; then
  echo "expected exactly three regional OSM files in $osm_dir" >&2
  exit 1
fi

for input in "${inputs[@]}"; do
  region=$(basename "$input" .osm)
  work_dir=$(mktemp -d)
  trap 'rm -rf "$work_dir"' EXIT
  if ! (
    cd "$work_dir"
    JAVA_OPTS="${JAVA_OPTS:--Xms256M -Xmx3G}" "$mapcreator_dir/utilities.sh" generate-poi "$input"
  ) 2>&1 | tee "$work_dir/mapcreator.log"; then
    echo "MapCreator returned a non-zero status for $input" >&2
    exit 1
  fi
  if grep -Eq '(^|[[:space:]])(Exception|SEVERE|ERROR)(:|[[:space:]])' "$work_dir/mapcreator.log"; then
    echo "MapCreator logged an exception or error for $input" >&2
    exit 1
  fi
  outputs=("$work_dir"/*.obf)
  if [[ ${#outputs[@]} -ne 1 || ! -s "${outputs[0]}" ]]; then
    echo "MapCreator did not produce one non-empty OBF for $input" >&2
    exit 1
  fi
  mv "${outputs[0]}" "$obf_dir/$region.obf"
  if ! "$mapcreator_dir/inspector.sh" "$obf_dir/$region.obf" 2>&1 | tee "$work_dir/inspector.log"; then
    echo "BinaryInspector could not open $region.obf" >&2
    exit 1
  fi
  if ! grep -q '1 POI data' "$work_dir/inspector.log"; then
    echo "$region.obf does not contain exactly one POI index" >&2
    exit 1
  fi
  rm -rf "$work_dir"
  trap - EXIT
done
