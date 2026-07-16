from __future__ import annotations

import xml.etree.ElementTree as ET
from datetime import timezone
from pathlib import Path
from typing import Iterable

from .model import Repeater


def _format_number(value: float | None, suffix: str = "") -> str | None:
    if value is None:
        return None
    return f"{value:g}{suffix}"


def _description(repeater: Repeater, data_version: str) -> str:
    fields = [
        f"MeshCore repeater ({repeater.freshness})",
        f"Data version: {data_version}",
        f"Public key: {repeater.public_key}",
        f"Inserted: {repeater.inserted_at.isoformat().replace('+00:00', 'Z')}",
        f"Updated: {repeater.updated_at.isoformat().replace('+00:00', 'Z')}",
        f"Last advert: {repeater.last_advert_at.isoformat().replace('+00:00', 'Z')}",
    ]
    radio = [
        _format_number(repeater.frequency, " MHz"),
        _format_number(repeater.bandwidth, " kHz"),
        None if repeater.spreading_factor is None else f"SF{repeater.spreading_factor}",
        None if repeater.coding_rate is None else f"CR{repeater.coding_rate}",
    ]
    present = [part for part in radio if part]
    if present:
        fields.append("Radio: " + ", ".join(present))
    if repeater.link:
        fields.append(f"Contact: {repeater.link}")
    return "\n".join(fields)


def write_osm(repeaters: Iterable[Repeater], output: Path, generator: str, data_version: str) -> int:
    root = ET.Element("osm", {"version": "0.6", "generator": generator})
    count = 0
    for count, repeater in enumerate(repeaters, start=1):
        node = ET.SubElement(
            root,
            "node",
            {
                "id": str(-count),
                "visible": "true",
                "lat": f"{repeater.lat:.7f}",
                "lon": f"{repeater.lon:.7f}",
                "timestamp": repeater.updated_at.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            },
        )
        tags = {
            "name": f"MeshCore-RPT: {repeater.name}",
            "man_made": "tower",
            "tower:type": "communication",
            "communication:radio": "yes",
            "ref": repeater.public_key,
            "description": _description(repeater, data_version),
            "check_date": repeater.updated_at.date().isoformat(),
            "source": "map.meshcore.io",
            "source:date": data_version,
        }
        if repeater.frequency is not None:
            tags["frequency"] = f"{repeater.frequency:g} MHz"
        for key, value in tags.items():
            ET.SubElement(node, "tag", {"k": key, "v": value})

    ET.indent(root, space="  ")
    output.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(output, encoding="utf-8", xml_declaration=True)
    return count
