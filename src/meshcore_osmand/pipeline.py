from __future__ import annotations

import hashlib
import json
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from . import __version__
from .model import DataValidationError, Repeater
from .osm import write_osm
from .poly import load_poly


USER_AGENT = f"meshcore-osmand/{__version__} (+https://github.com/g3orgs/meshcore-osmand)"


def download(url: str, output: Path, *, minimum_bytes: int = 1) -> None:
    data: bytes | None = None
    last_error: Exception | None = None
    for attempt in range(3):
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
        try:
            with urllib.request.urlopen(request, timeout=120) as response:  # noqa: S310 - configured public URLs
                data = response.read()
            break
        except (OSError, TimeoutError) as exc:
            last_error = exc
            if attempt < 2:
                time.sleep(2**attempt)
    if data is None:
        raise DataValidationError(f"download from {url} failed after three attempts: {last_error}")
    if len(data) < minimum_bytes:
        raise DataValidationError(f"download from {url} is unexpectedly small ({len(data)} bytes)")
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(output.suffix + ".tmp")
    temporary.write_bytes(data)
    temporary.replace(output)


def load_repeaters(path: Path, *, minimum_count: int = 100) -> tuple[list[Repeater], dict[str, int]]:
    try:
        payload: Any = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise DataValidationError(f"cannot read MeshCore JSON: {exc}") from exc
    if not isinstance(payload, list):
        raise DataValidationError("MeshCore response must be a JSON array")

    repeaters: dict[str, Repeater] = {}
    rejected = 0
    for item in payload:
        if not isinstance(item, dict) or item.get("type") != 2:
            continue
        try:
            repeater = Repeater.from_api(item)
        except DataValidationError:
            rejected += 1
            continue
        previous = repeaters.get(repeater.public_key)
        if previous is None or previous.updated_at < repeater.updated_at:
            repeaters[repeater.public_key] = repeater

    result = sorted(repeaters.values(), key=lambda item: item.public_key)
    if len(result) < minimum_count:
        raise DataValidationError(f"only {len(result)} valid repeaters; expected at least {minimum_count}")
    if rejected > max(100, len(result) // 20):
        raise DataValidationError(f"rejected {rejected} malformed repeater records")
    return result, {"nodes_total": len(payload), "repeaters_valid": len(result), "repeaters_rejected": rejected}


def prepare(
    nodes_path: Path,
    europe_poly_path: Path,
    germany_poly_path: Path,
    output_dir: Path,
    manifest_path: Path,
    *,
    minimum_count: int = 100,
) -> dict[str, Any]:
    generated_at = datetime.now(timezone.utc)
    data_version = generated_at.strftime("%Y.%m.%d-%H%M%S-UTC")
    repeaters, stats = load_repeaters(nodes_path, minimum_count=minimum_count)
    europe = load_poly(europe_poly_path)
    germany = load_poly(germany_poly_path)
    regions = {
        "world": repeaters,
        "europe": [item for item in repeaters if europe.contains(item.lon, item.lat)],
        "germany": [item for item in repeaters if germany.contains(item.lon, item.lat)],
    }
    if minimum_count >= 100 and (not regions["europe"] or not regions["germany"]):
        raise DataValidationError("regional filters produced an empty production map")

    counts: dict[str, int] = {}
    for region, items in regions.items():
        filename = f"meshcore-repeaters-{region}.osm"
        counts[region] = write_osm(
            items,
            output_dir / filename,
            f"meshcore-osmand/{__version__}",
            data_version,
        )

    digest = hashlib.sha256(nodes_path.read_bytes()).hexdigest()
    manifest: dict[str, Any] = {
        "schema": 1,
        "generated_at": generated_at.isoformat().replace("+00:00", "Z"),
        "data_version": data_version,
        "source": "https://map.meshcore.io/api/v1/nodes",
        "source_sha256": digest,
        "counts": {**stats, **{f"region_{key}": value for key, value in counts.items()}},
        "boundaries": {
            "europe": europe_poly_path.name,
            "germany": germany_poly_path.name,
        },
    }
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest
