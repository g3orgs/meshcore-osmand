from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


Point = tuple[float, float]


@dataclass(frozen=True, slots=True)
class Ring:
    points: tuple[Point, ...]
    hole: bool = False

    def contains(self, lon: float, lat: float) -> bool:
        inside = False
        previous = self.points[-1]
        for current in self.points:
            x1, y1 = previous
            x2, y2 = current
            if (y1 > lat) != (y2 > lat):
                crossing = (x2 - x1) * (lat - y1) / (y2 - y1) + x1
                if lon < crossing:
                    inside = not inside
            previous = current
        return inside


@dataclass(frozen=True, slots=True)
class PolygonSet:
    name: str
    rings: tuple[Ring, ...]

    def contains(self, lon: float, lat: float) -> bool:
        in_outer = any(not ring.hole and ring.contains(lon, lat) for ring in self.rings)
        in_hole = any(ring.hole and ring.contains(lon, lat) for ring in self.rings)
        return in_outer and not in_hole


def load_poly(path: Path) -> PolygonSet:
    """Parse an Osmosis/Geofabrik .poly file."""
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines:
        raise ValueError(f"empty polygon file: {path}")
    name = lines[0].strip()
    rings: list[Ring] = []
    index = 1
    while index < len(lines):
        label = lines[index].strip()
        index += 1
        if not label:
            continue
        if label == "END":
            break
        points: list[Point] = []
        while index < len(lines) and lines[index].strip() != "END":
            parts = lines[index].split()
            index += 1
            if len(parts) != 2:
                raise ValueError(f"invalid coordinate in {path}: {lines[index - 1]!r}")
            points.append((float(parts[0]), float(parts[1])))
        if index >= len(lines):
            raise ValueError(f"unterminated ring in {path}")
        index += 1
        if len(points) < 3:
            raise ValueError(f"ring {label!r} in {path} has fewer than three points")
        rings.append(Ring(tuple(points), hole=label.startswith("!")))
    if not any(not ring.hole for ring in rings):
        raise ValueError(f"no outer rings in {path}")
    return PolygonSet(name=name, rings=tuple(rings))
