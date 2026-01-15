# Bundesanzeiger Web Scraper

Automatisierter Web-Scraper für die Bundesanzeiger-Website mit Google Sheets Integration und n8n-Unterstützung.

## Überblick

Dieser Scraper erfasst täglich die neuesten 100 Einträge von [bundesanzeiger.de](https://www.bundesanzeiger.de/pub/de/to_nlp_start) und überträgt sie automatisch in ein Google Sheet. Perfekt für die Automatisierung mit n8n.

## Features

- ✅ Robuste Browser-Automation mit Playwright
- ✅ Automatischer Upload zu Google Sheets
- ✅ JSON-Backup der gescrapten Daten
- ✅ Flask API für HTTP-basierte Automatisierung
- ✅ Docker-Support für einfaches Deployment
- ✅ Detailliertes Logging und Fehlerbehandlung
- ✅ n8n-Integration ready

## Quick Start

```bash
# 1. Abhängigkeiten installieren
pip install -r requirements.txt
playwright install chromium

# 2. Umgebungsvariablen konfigurieren
cp .env.example .env
# Bearbeite .env mit deinen Werten

# 3. Google Credentials bereitstellen
# Kopiere credentials.json ins Verzeichnis

# 4. Scraper ausführen
python bundesanzeiger_scraper.py
```

## Dokumentation

- **[README_SCRAPER.md](README_SCRAPER.md)** - Ausführliche Installationsanleitung, Konfiguration und n8n-Integration
- **[flask_server.py](flask_server.py)** - API-Server für HTTP-basierte Automatisierung
- **[Dockerfile](Dockerfile)** - Container-Deployment
- **[docker-compose.yml](docker-compose.yml)** - Docker Compose Setup

## Verwendung

### Direkt ausführen

```bash
python bundesanzeiger_scraper.py
```

### Als API-Server

```bash
python flask_server.py
```

API Endpoints:
- `GET /health` - Health Check
- `POST /scrape` - Scraping auslösen
- `GET /latest-data` - Letzte gescrapte Daten abrufen

### Mit Docker

```bash
docker-compose up -d
```

### Mit n8n

Siehe [README_SCRAPER.md](README_SCRAPER.md) für detaillierte n8n-Integration.

## Projektstruktur

```
.
├── bundesanzeiger_scraper.py  # Haupt-Scraper
├── flask_server.py            # API-Server
├── requirements.txt           # Python-Abhängigkeiten
├── Dockerfile                 # Docker Image
├── docker-compose.yml         # Docker Compose Config
├── .env.example              # Umgebungsvariablen Vorlage
├── README.md                 # Dieses File
└── README_SCRAPER.md         # Ausführliche Dokumentation
```

## Konfiguration

Umgebungsvariablen in `.env`:

- `MAX_ENTRIES` - Anzahl der zu scrapenden Einträge (Standard: 100)
- `GOOGLE_CREDENTIALS_PATH` - Pfad zu Google Service Account Credentials
- `GOOGLE_SPREADSHEET_ID` - ID des Google Sheets
- `WORKSHEET_NAME` - Name des Worksheets (Standard: "Bundesanzeiger Data")

## Lizenz

MIT License
