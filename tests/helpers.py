from __future__ import annotations


def node(key: str = "01" * 32, *, lat: float = 51.0, lon: float = 10.0, name: str = "RPT 📡") -> dict:
    return {
        "public_key": key,
        "type": 2,
        "adv_name": name,
        "last_advert": "2026-07-15T12:00:00.000Z",
        "adv_lat": lat,
        "adv_lon": lon,
        "inserted_date": "2026-01-01T12:00:00.000Z",
        "updated_date": "2026-07-15T12:00:00.000Z",
        "params": {"freq": 869.618, "bw": 62.5, "sf": 8, "cr": 8},
        "link": "meshcore://example",
        "source": "uploader",
    }


def poly(name: str, minimum: float, maximum: float) -> str:
    return f"""{name}
1
  {minimum} {minimum}
  {maximum} {minimum}
  {maximum} {maximum}
  {minimum} {maximum}
  {minimum} {minimum}
END
END
"""
