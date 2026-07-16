from __future__ import annotations

import binascii
import hashlib
import json
import struct
import zlib
from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


PLUGIN_ID = "org.meshcore.repeaters"
REGIONS = {
    "world": {"name": "MeshCore Repeaters – Worldwide", "de": "MeshCore-Repeater – Weltweit"},
    "europe": {"name": "MeshCore Repeaters – Europe", "de": "MeshCore-Repeater – Europa"},
    "germany": {"name": "MeshCore Repeaters – Germany", "de": "MeshCore-Repeater – Deutschland"},
}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _png(width: int = 64, height: int = 64) -> bytes:
    """Create a small original blue radio-tower icon without external artwork."""
    rows = []
    for y in range(height):
        row = bytearray([0])
        for x in range(width):
            background = (25, 92, 160, 255)
            mast = abs(x - width // 2) <= 2 and 15 <= y <= 54
            arm = y in (25, 38) and abs(x - width // 2) <= (y - 13) // 2
            pixel = (255, 255, 255, 255) if mast or arm else background
            row.extend(pixel)
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)

    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


def build_packages(
    obf_dir: Path,
    output_dir: Path,
    source_manifest: Path,
    *,
    repository: str | None = None,
    base_url: str | None = None,
    built_at: datetime | None = None,
) -> dict:
    if (repository is None) == (base_url is None):
        raise ValueError("provide exactly one of repository or base_url")
    if repository is not None and (repository.count("/") != 1 or any(part in repository for part in ("..", " "))):
        raise ValueError("repository must have the form owner/name")
    if base_url is not None:
        if not base_url.startswith(("http://", "https://")) or any(character.isspace() for character in base_url):
            raise ValueError("base_url must be an HTTP(S) URL without whitespace")
        base_url = base_url.rstrip("/")
    output_dir.mkdir(parents=True, exist_ok=True)
    source = json.loads(source_manifest.read_text(encoding="utf-8"))
    built_at = (built_at or datetime.now(timezone.utc)).astimezone(timezone.utc)
    timestamp = int(built_at.timestamp())
    plugin_version = built_at.strftime("%Y.%m.%d-%H%M%S-UTC")
    data_version = source.get("data_version") or datetime.fromisoformat(
        source["generated_at"].replace("Z", "+00:00")
    ).astimezone(timezone.utc).strftime("%Y.%m.%d-%H%M%S-UTC")
    release_base = base_url or f"https://github.com/{repository}/releases/download/daily"
    help_url = f"{release_base}/help.html" if base_url else f"https://{repository.split('/')[0]}.github.io/{repository.split('/')[1]}/help.html"
    assets: dict[str, dict] = {}

    for region in REGIONS:
        candidates = [
            obf_dir / f"meshcore-repeaters-{region}.obf",
            obf_dir / f"Meshcore-repeaters-{region}.obf",
            obf_dir / f"MeshCore-repeaters-{region}.obf",
        ]
        obf = next((path for path in candidates if path.exists()), None)
        if obf is None or obf.stat().st_size < 100:
            raise FileNotFoundError(f"missing or empty OBF for {region} in {obf_dir}")
        archive = output_dir / f"meshcore-repeaters-{region}.obf.zip"
        with ZipFile(archive, "w", compression=ZIP_DEFLATED, compresslevel=9) as bundle:
            bundle.write(obf, arcname=f"meshcore-repeaters-{region}.obf")
        assets[region] = {
            "archive": archive.name,
            "data_version": data_version,
            "timestamp": timestamp,
            "container_size": archive.stat().st_size,
            "content_size": obf.stat().st_size,
            "sha256": _sha256(archive),
        }

    download_items = []
    for region, labels in REGIONS.items():
        asset = assets[region]
        download_items.append(
            {
                "name": {"": labels["name"], "de": labels["de"]},
                "filename": asset["archive"],
                "type": "map",
                "isHidden": "false",
                "timestamp": timestamp,
                "containerSize": asset["container_size"],
                "contentSize": asset["content_size"],
                "downloadurl": f"{release_base}/{asset['archive']}",
                "firstsubname": {"": "MeshCore", "de": "MeshCore"},
                "secondsubname": {
                    "": f"{labels['name']} · {data_version}",
                    "de": f"{labels['de']} · {data_version}",
                },
                "description": {
                    "text": {
                        "": (
                            f"Data version: {data_version}. Offline MeshCore repeater POIs. "
                            "Install only one region to avoid duplicates."
                        ),
                        "de": (
                            f"Datenversion: {data_version}. Offline-MeshCore-Repeater. "
                            "Nur eine Region installieren, um Dubletten zu vermeiden."
                        ),
                    }
                },
            }
        )

    items = {
        "version": 1,
        "items": [
            {
                "type": "PLUGIN",
                "pluginId": PLUGIN_ID,
                "version": timestamp,
                "icon": {"": "@meshcore-repeaters.png"},
                "name": {"": "MeshCore Repeaters", "de": "MeshCore-Repeater"},
                "description": {
                    "": (
                        f"Plugin version: {plugin_version}. Data version: {data_version}. "
                        "Daily offline repeater POIs. Download one region in Maps & Resources, then enable "
                        "Configure map → POI overlay → MeshCore-RPT. To update, import this plugin again and "
                        "open Maps & Resources → Updates."
                    ),
                    "de": (
                        f"Pluginversion: {plugin_version}. Datenversion: {data_version}. "
                        "Tägliche Offline-Repeater. Unter Karten & Ressourcen eine Region laden und danach "
                        "Karte konfigurieren → POI-Overlay → MeshCore-RPT aktivieren. Für Updates dieses Plugin "
                        "erneut importieren und Karten & Ressourcen → Aktualisierungen öffnen."
                    ),
                },
            },
            {"type": "RESOURCES", "pluginId": PLUGIN_ID, "file": "res"},
            {
                "type": "DOWNLOADS",
                "pluginId": PLUGIN_ID,
                "items": [
                    {
                        "path": "meshcore",
                        "name": {"": "MeshCore offline maps", "de": "MeshCore-Offlinekarten"},
                        "icon": {"": "ic_world_globe_dark"},
                        "header-color": "#195CA0",
                        "description": {
                            "text": {
                                "": (
                                    "1. Download exactly one region. 2. Open Configure map → POI overlay and "
                                    "select MeshCore-RPT. 3. For updates, import the current plugin again and "
                                    "open Maps & Resources → Updates."
                                ),
                                "de": (
                                    "1. Genau eine Region herunterladen. 2. Karte konfigurieren → POI-Overlay "
                                    "öffnen und MeshCore-RPT auswählen. 3. Für Updates das aktuelle Plugin erneut "
                                    "importieren und Karten & Ressourcen → Aktualisierungen öffnen."
                                ),
                            },
                            "button": [
                                {"": "Open help", "de": "Hilfe öffnen", "url": help_url}
                            ],
                        },
                    },
                    {
                        "scope-id": "meshcore-repeaters",
                        "path": "meshcore/repeaters",
                        "name": {"": "Repeaters", "de": "Repeater"},
                        "icon": {"": "ic_world_globe_dark"},
                        "header-color": "#195CA0",
                        "items": download_items,
                    },
                ],
            },
            {
                "type": "SUGGESTED_DOWNLOADS",
                "pluginId": PLUGIN_ID,
                "items": [{"scope-id": "meshcore-repeaters", "limit": 1, "names": ["Germany"]}],
            },
            {
                "type": "POI_UI_FILTERS",
                "pluginId": PLUGIN_ID,
                "items": [
                    {
                        "name": "MeshCore-RPT",
                        "filterId": "meshcore_repeaters",
                        "acceptedTypes": json.dumps({"man_made": ["tower"]}, separators=(",", ":")),
                    }
                ],
            },
        ],
    }

    plugin = output_dir / "meshcore-repeaters.osf"
    with ZipFile(plugin, "w", compression=ZIP_DEFLATED, compresslevel=9) as bundle:
        bundle.writestr("items.json", json.dumps(items, ensure_ascii=False, indent=2) + "\n")
        bundle.writestr("res/meshcore-repeaters.png", _png())

    manifest = {
        **source,
        "repository": repository,
        "download_base_url": release_base,
        "plugin_version": plugin_version,
        "plugin_version_epoch": timestamp,
        "plugin": {"filename": plugin.name, "sha256": _sha256(plugin), "size": plugin.stat().st_size},
        "assets": assets,
    }
    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    checksum_lines = [f"{manifest['plugin']['sha256']}  {plugin.name}"]
    checksum_lines.extend(f"{value['sha256']}  {value['archive']}" for value in assets.values())
    (output_dir / "SHA256SUMS").write_text("\n".join(checksum_lines) + "\n", encoding="utf-8")
    site = output_dir / "site"
    site.mkdir(exist_ok=True)
    links = "\n".join(
        f'<li><a href="{release_base}/{asset["archive"]}">{REGIONS[region]["de"]}</a></li>'
        for region, asset in assets.items()
    )
    footer = (
        f'<p><a href="https://github.com/{repository}">Quellcode und Anleitung</a></p>'
        if repository is not None
        else "<p>Lokaler OsmAnd-Testserver</p>"
    )
    (site / "index.html").write_text(
        "<!doctype html>\n"
        '<html lang="de"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
        "<title>MeshCore-Repeater für OsmAnd</title>"
        "<style>body{font:18px system-ui;max-width:48rem;margin:4rem auto;padding:0 1rem}li{margin:.8rem 0}</style>"
        "<main><h1>MeshCore-Repeater für OsmAnd</h1>"
        f"<p><strong>Pluginversion:</strong> {plugin_version}<br>"
        f"<strong>Datenversion:</strong> {data_version}</p>"
        f'<p><a href="{release_base}/{plugin.name}">OsmAnd-Plugin installieren oder aktualisieren</a></p>'
        "<p>Danach in OsmAnd unter Karten &amp; Ressourcen genau eine Region wählen.</p>"
        f"<ul>{links}</ul>"
        f"{footer}</main></html>\n",
        encoding="utf-8",
    )
    (site / "help.html").write_text(
        "<!doctype html>\n"
        '<html lang="de"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
        "<title>Hilfe – MeshCore-RPT für OsmAnd</title>"
        "<style>body{font:18px system-ui;line-height:1.5;max-width:48rem;margin:3rem auto;padding:0 1rem}"
        "li{margin:.6rem 0}code{background:#eee;padding:.1rem .3rem}</style>"
        "<main><h1>MeshCore-RPT in OsmAnd</h1>"
        "<h2>Karte installieren</h2><ol>"
        "<li>Das Plugin mit OsmAnd öffnen und bestätigen.</li>"
        "<li>In OsmAnd <strong>Karten &amp; Ressourcen → MeshCore-Offlinekarten → Repeater</strong> öffnen.</li>"
        "<li>Genau eine Region herunterladen: Deutschland, Europa oder Weltweit.</li></ol>"
        "<h2>Repeater anzeigen</h2><ol>"
        "<li><strong>Menü → Karte konfigurieren → POI-Overlay</strong> öffnen.</li>"
        "<li><strong>MeshCore-RPT</strong> auswählen.</li>"
        "<li>Mindestens bis Zoomstufe 9 hineinzoomen. Optional POI-Namen einschalten.</li></ol>"
        "<p>Die Einstellung gilt für das aktuell ausgewählte OsmAnd-Profil.</p>"
        "<h2>Karte manuell aktualisieren</h2><ol>"
        f"<li>Auf der Downloadseite die angezeigten Versionen prüfen. Aktuell: Plugin <code>{plugin_version}</code>, "
        f"Daten <code>{data_version}</code>.</li>"
        "<li>Das aktuelle Plugin erneut von dieser Seite mit OsmAnd öffnen und die Aktualisierung bestätigen. "
        "Dadurch erhält OsmAnd den neuen Karten-Zeitstempel.</li>"
        "<li><strong>Karten &amp; Ressourcen → Aktualisierungen</strong> öffnen und die installierte Region aktualisieren.</li>"
        "<li>Falls kein Update erscheint: alte MeshCore-Region unter <strong>Lokal</strong> löschen und neu laden.</li>"
        "<li>OsmAnd vollständig neu starten.</li></ol>"
        "<p>Es gibt kein automatisches Hintergrundupdate des Custom-Plugins. Nach dessen erneutem Import erkennt OsmAnd "
        "die neuere Datenversion unter Aktualisierungen. Mehrere Regionen gleichzeitig erzeugen überlappende Repeater.</p>"
        '<p><a href="./">Zurück zum Download</a></p></main></html>\n',
        encoding="utf-8",
    )
    (site / "version.json").write_text(
        json.dumps(
            {
                "plugin_version": plugin_version,
                "plugin_version_epoch": timestamp,
                "data_version": data_version,
                "generated_at": source["generated_at"],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return manifest
