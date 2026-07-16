<div align="center">

# 📡 MeshCore-RPT für OsmAnd

**MeshCore-Repeater als täglich aktualisierte Offline-POIs direkt in OsmAnd.**

Deutschland · Europa · Weltweit · Keine Begleit-App · Offline nutzbar

[**🌐 Downloadseite öffnen**](https://g3orgs.github.io/meshcore-osmand/) · [**⬇️ Plugin direkt laden**](https://github.com/g3orgs/meshcore-osmand/releases/download/daily/meshcore-repeaters.osf) · [**📦 Aktuelle Release**](https://github.com/g3orgs/meshcore-osmand/releases/tag/daily)

</div>

---

## Was macht das Plugin?

MeshCore-RPT übernimmt die Repeater der offiziellen [MeshCore Map](https://map.meshcore.io/) und erzeugt daraus kompakte Offline-Karten für OsmAnd.

Nach der Installation kannst du Repeater auf deiner normalen OsmAnd-Karte anzeigen, offline suchen und ihre Funkparameter einsehen. Die Straßen- und Navigationskarte kommt weiterhin von OsmAnd; MeshCore-RPT ergänzt sie um die Repeater-Punkte.

| Funktion | Beschreibung |
|---|---|
| 📶 Offline-Repeater | Nach dem Download ohne Mobilfunk oder WLAN sichtbar |
| 🌍 Drei Regionen | Deutschland, Europa oder weltweit |
| 🔎 Suche und POI-Overlay | Repeater suchen oder gesammelt auf der Karte anzeigen |
| 🗼 Bekanntes Symbol | OsmAnd-Funkturm-Icon mit eindeutigem Namen `MeshCore-RPT` |
| 🧭 Funkparameter | Frequenz, Bandbreite, SF und CR in den Details |
| 🕒 Aktualität | Inserted, Updated, Last advert und Datenversion |
| 🔄 Update-Erkennung | Neuere Karten erscheinen nach Plugin-Aktualisierung unter „Aktualisierungen“ |
| 📱 Keine Begleit-App | Installation erfolgt als OsmAnd-Custom-Plugin (`.osf`) |

## Schnellstart

### 1. Plugin installieren

1. Öffne die [Downloadseite](https://g3orgs.github.io/meshcore-osmand/) oder die [aktuelle Release](https://github.com/g3orgs/meshcore-osmand/releases/tag/daily).
2. Lade [`meshcore-repeaters.osf`](https://github.com/g3orgs/meshcore-osmand/releases/download/daily/meshcore-repeaters.osf) herunter.
3. Öffne die Datei mit OsmAnd und bestätige die Plugin-Installation.

> Für einen lokalen Testserver öffnest du stattdessen dessen Startseite und tippst auf **OsmAnd-Plugin installieren oder aktualisieren**.

### 2. Region herunterladen

Öffne in OsmAnd:

**Menü → Karten & Ressourcen → MeshCore-Offlinekarten → Repeater**

Wähle genau eine Region:

- 🇩🇪 Deutschland
- 🇪🇺 Europa
- 🌐 Weltweit

> Mehrere Regionen enthalten überlappende Repeater und können deshalb Dubletten erzeugen.

### 3. Repeater einblenden

Öffne in OsmAnd:

**Menü → Karte konfigurieren → POI-Overlay → MeshCore-RPT**

Zoome anschließend mindestens bis ungefähr Zoomstufe 9 hinein. Optional kannst du unter **Karte konfigurieren → POI- und Favoritennamen** auch die Namen einblenden.

Die Einstellung für das POI-Overlay gilt jeweils für das aktuell ausgewählte OsmAnd-Profil.

## Karte manuell aktualisieren

OsmAnd fragt Custom-Plugins nicht automatisch im Hintergrund ab. Das Update erfolgt daher in zwei kurzen Schritten:

1. Aktuelle `meshcore-repeaters.osf` erneut mit OsmAnd öffnen und die Plugin-Aktualisierung bestätigen.
2. **Karten & Ressourcen → Aktualisierungen** öffnen und die installierte Region aktualisieren.

Das neue Plugin enthält einen höheren Karten-Zeitstempel. OsmAnd vergleicht ihn mit der installierten OBF-Datei und zeigt die neue Datenversion unter **Aktualisierungen** an.

Falls dort kein Update erscheint:

1. **Karten & Ressourcen → Lokal** öffnen.
2. Die alte MeshCore-Region löschen.
3. Die gewünschte Region über das Plugin erneut herunterladen.
4. OsmAnd vollständig neu starten.

## Was steht in einem Repeater?

Ein Kartenpunkt heißt beispielsweise:

```text
MeshCore-RPT: DB0ABC-Repeater
```

Die Detailansicht enthält, soweit von MeshCore geliefert:

```text
Data version: 2026.07.16-184702-UTC
Public key: …
Inserted: …
Updated: …
Last advert: …
Radio: 869.618 MHz, 62.5 kHz, SF8, CR8
```

Der technische OsmAnd-POI-Typ bleibt `man_made=tower`. Dadurch bleibt das vertraute Funkturm-Icon erhalten. Der sichtbare Name beginnt zur eindeutigen Unterscheidung immer mit `MeshCore-RPT`.

## Versionen

Jeder Build besitzt zwei Kennungen:

- **Pluginversion:** Version des OsmAnd-Pakets und seines Downloadkatalogs.
- **Datenversion:** Zeitpunkt, zu dem die MeshCore-Daten validiert und in die OBF-Karten übernommen wurden.

Beide stehen auf der Downloadseite und in der Plugin-Beschreibung. Die Datenversion steht zusätzlich beim Kartendownload, in `version.json` und in jedem Repeater-Datensatz.

## Automatischer GitHub-Build

Die Workflow-Datei [.github/workflows/daily.yml](.github/workflows/daily.yml) läuft täglich um **02:17 UTC** und kann zusätzlich manuell gestartet werden.

```text
MeshCore JSON
     │
     ▼
Validierung und Deduplizierung
     │
     ├── Deutschland
     ├── Europa
     └── Weltweit
           │
           ▼
      OsmAnd OBF
           │
           ▼
Plugin + Versionen + Prüfsummen + GitHub Pages
```

Der Workflow:

1. lädt `https://map.meshcore.io/api/v1/nodes`,
2. übernimmt ausschließlich gültige Repeater mit `type = 2`,
3. dedupliziert nach Public Key,
4. filtert Deutschland und Europa mit Geofabrik-Polygonen,
5. erzeugt drei POI-OBFs mit einer per SHA-256 gepinnten OsmAndMapCreator-Version,
6. prüft jede OBF mit OsmAnd BinaryInspector,
7. erzeugt Plugin, Hilfeseite, Versionsdatei, Manifest und Prüfsummen,
8. aktualisiert die feste GitHub-Release `daily` und GitHub Pages.

Fehlerhafte, leere oder auffällig kleine Quelldaten stoppen den Build vor der Veröffentlichung. Die letzte erfolgreiche Release bleibt erhalten.

## Veröffentlichung auf GitHub

Jeder erfolgreiche Lauf aktualisiert automatisch:

- die feste [Release `daily`](https://github.com/g3orgs/meshcore-osmand/releases/tag/daily),
- das [OsmAnd-Plugin](https://github.com/g3orgs/meshcore-osmand/releases/download/daily/meshcore-repeaters.osf),
- die drei OBF-Karten als Release-Assets,
- die [GitHub-Pages-Downloadseite](https://g3orgs.github.io/meshcore-osmand/),
- Hilfe, `version.json`, Manifest und SHA-256-Prüfsummen.

Das Plugin enthält wenig statische Logik, wird aber trotzdem bei jedem Tagesbuild neu paketiert. Sein neuer Katalog-Zeitstempel ist notwendig, damit OsmAnd anschließend die neue Karte unter **Karten & Ressourcen → Aktualisierungen** erkennt.

## Lokaler Testserver

Der Docker-Server liefert ausschließlich fertige Dateien aus `dist/` aus. Er enthält keine Action- oder Buildlogik.

```bash
./scripts/package-local.sh http://192.168.1.50:8080
docker compose up -d
```

Danach auf dem Android-Gerät im gleichen Netzwerk öffnen:

```text
http://192.168.1.50:8080/
```

Server beenden:

```bash
docker compose down
```

`localhost` darf nicht als Plugin-Adresse verwendet werden, weil es auf dem Smartphone das Smartphone selbst bezeichnet. Einen anderen Port kannst du gleichzeitig in der Basis-URL und über `OSMAND_SERVER_PORT` setzen.

## Lokal bauen und testen

Voraussetzungen:

- Python 3.11+
- Java 21
- Docker mit Compose
- `curl` und `unzip`
- ungefähr 4 GB verfügbarer Arbeitsspeicher

```bash
export PYTHONPATH=src

python -m unittest discover -v
python -m meshcore_osmand fetch --output-dir build/source

python -m meshcore_osmand prepare \
  --nodes build/source/nodes.json \
  --europe-poly build/source/europe.poly \
  --germany-poly build/source/germany.poly \
  --output-dir build/osm \
  --manifest build/source-manifest.json

./scripts/install-mapcreator.sh tools/OsmAndMapCreator
./scripts/build-obf.sh tools/OsmAndMapCreator build/osm build/obf

python -m meshcore_osmand package \
  --obf-dir build/obf \
  --output-dir dist \
  --repository g3orgs/meshcore-osmand \
  --source-manifest build/source-manifest.json
```

## Projektstruktur

| Pfad | Aufgabe |
|---|---|
| `src/meshcore_osmand/` | Validierung, Regionsfilter, OSM- und Plugin-Erzeugung |
| `scripts/build-obf.sh` | OBF-Erzeugung und BinaryInspector-Prüfung |
| `scripts/package-local.sh` | Paketierung für einen lokalen Downloadserver |
| `docker/` | Statische Nginx-Konfiguration |
| `.github/workflows/daily.yml` | Täglicher GitHub-Build und Veröffentlichung |
| `tests/` | Unit- und Integrationstests |

## Datenquellen und Lizenz

- Repeater: offizieller MeshCore-Endpunkt `https://map.meshcore.io/api/v1/nodes`
- Regionsgrenzen: [Geofabrik Download Server](https://download.geofabrik.de/)
- Kartenwerkzeug: OsmAndMapCreator `2026-07-05`
- MapCreator SHA-256: `b8cf9fa25357b8d056df8182e947fd14cd3199884023119652b4752ad2cd1306`

Die Software dieses Projekts steht unter der [Apache License 2.0](LICENSE). Diese Lizenz macht keine Aussage über Rechte an den abgerufenen MeshCore-Daten oder den verwendeten Regionsgrenzen.

---

<div align="center">

**MeshCore-Repeater finden – auch wenn das Internet gerade nicht verfügbar ist.**

</div>
