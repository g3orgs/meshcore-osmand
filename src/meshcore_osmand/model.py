from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any


class DataValidationError(ValueError):
    """Raised when the upstream data cannot safely be published."""


def _clean_text(value: str) -> str:
    """Remove characters forbidden by XML 1.0 and unsafe for MapCreator's tag store."""
    cleaned = "".join(
        character
        for character in value
        if ord(character) in (9, 10, 13)
        or 32 <= ord(character) <= 0xD7FF
        or 0xE000 <= ord(character) <= 0xFFFD
        or 0x10000 <= ord(character) <= 0x10FFFF
    )
    return " ".join(cleaned.split())


def _timestamp(value: Any, field: str) -> datetime:
    if not isinstance(value, str) or not value:
        raise DataValidationError(f"{field} must be a non-empty timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise DataValidationError(f"invalid {field}: {value!r}") from exc
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _number(value: Any, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise DataValidationError(f"{field} must be numeric")
    return float(value)


@dataclass(frozen=True, slots=True)
class Repeater:
    public_key: str
    name: str
    lat: float
    lon: float
    inserted_at: datetime
    updated_at: datetime
    last_advert_at: datetime
    source: str
    link: str
    frequency: float | None
    bandwidth: float | None
    spreading_factor: int | None
    coding_rate: int | None

    @classmethod
    def from_api(cls, value: Any) -> "Repeater":
        if not isinstance(value, dict):
            raise DataValidationError("node must be an object")
        if value.get("type") != 2:
            raise DataValidationError("node is not a repeater")

        public_key = value.get("public_key")
        if not isinstance(public_key, str) or len(public_key) != 64:
            raise DataValidationError("public_key must contain 64 hexadecimal characters")
        try:
            int(public_key, 16)
        except ValueError as exc:
            raise DataValidationError("public_key is not hexadecimal") from exc

        name = value.get("adv_name")
        if not isinstance(name, str) or not _clean_text(name):
            raise DataValidationError("adv_name must be a non-empty string")

        lat = _number(value.get("adv_lat"), "adv_lat")
        lon = _number(value.get("adv_lon"), "adv_lon")
        if not -90 <= lat <= 90 or not -180 <= lon <= 180:
            raise DataValidationError("coordinates are outside WGS84 bounds")

        params = value.get("params") or {}
        if not isinstance(params, dict):
            raise DataValidationError("params must be an object")

        def optional_number(key: str) -> float | None:
            raw = params.get(key)
            return None if raw is None else _number(raw, f"params.{key}")

        sf = optional_number("sf")
        cr = optional_number("cr")
        source = value.get("source")
        link = value.get("link")
        return cls(
            public_key=public_key.lower(),
            name=_clean_text(name),
            lat=lat,
            lon=lon,
            inserted_at=_timestamp(value.get("inserted_date"), "inserted_date"),
            updated_at=_timestamp(value.get("updated_date"), "updated_date"),
            last_advert_at=_timestamp(value.get("last_advert"), "last_advert"),
            source=_clean_text(source) if isinstance(source, str) else "unknown",
            link=_clean_text(link) if isinstance(link, str) else "",
            frequency=optional_number("freq"),
            bandwidth=optional_number("bw"),
            spreading_factor=None if sf is None else int(sf),
            coding_rate=None if cr is None else int(cr),
        )

    @property
    def freshness(self) -> str:
        age_days = (datetime.now(timezone.utc) - self.updated_at).total_seconds() / 86400
        if not self.source.startswith("u"):
            return "manual"
        if age_days <= 5:
            return "recent"
        if age_days <= 10:
            return "stale"
        if age_days <= 20:
            return "old"
        return "extinct"
