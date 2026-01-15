# Bundesanzeiger Web Scraper

Ein automatisierter Web-Scraper für die Bundesanzeiger-Website, der täglich die neuesten 100 Einträge erfasst und in ein Google Sheet überträgt. Entwickelt für die Automatisierung mit n8n.

## Features

- ✅ Scrapet die letzten 100 Einträge von bundesanzeiger.de
- ✅ Automatischer Upload zu Google Sheets
- ✅ Robuste Browser-Automation mit Playwright
- ✅ Umgeht Bot-Protection
- ✅ JSON-Backup der gescrapten Daten
- ✅ Detailliertes Logging
- ✅ Einfache Integration mit n8n
- ✅ Konfigurierbar über Umgebungsvariablen

## Voraussetzungen

- Python 3.8 oder höher
- Google Cloud Service Account mit Google Sheets API Zugriff
- n8n (optional, für Automatisierung)

## Installation

### 1. Repository klonen

```bash
git clone <repository-url>
cd claude-test
```

### 2. Python Virtual Environment erstellen

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# oder
venv\Scripts\activate  # Windows
```

### 3. Abhängigkeiten installieren

```bash
pip install -r requirements.txt
```

### 4. Playwright Browser installieren

```bash
playwright install chromium
```

## Google Sheets Setup

### 1. Google Cloud Service Account erstellen

1. Gehe zu [Google Cloud Console](https://console.cloud.google.com/)
2. Erstelle ein neues Projekt oder wähle ein bestehendes aus
3. Aktiviere die Google Sheets API:
   - Navigation → APIs & Services → Library
   - Suche nach "Google Sheets API"
   - Klicke auf "Enable"
4. Erstelle Service Account Credentials:
   - Navigation → APIs & Services → Credentials
   - Klicke auf "Create Credentials" → "Service Account"
   - Gib einen Namen ein (z.B. "bundesanzeiger-scraper")
   - Klicke auf "Create and Continue"
   - Überspringe die optionalen Schritte
   - Klicke auf "Done"
5. Erstelle einen JSON-Key:
   - Klicke auf den erstellten Service Account
   - Gehe zu "Keys" Tab
   - "Add Key" → "Create new key" → "JSON"
   - Speichere die heruntergeladene Datei als `credentials.json` im Projekt-Verzeichnis

### 2. Google Sheet erstellen und teilen

1. Erstelle ein neues Google Sheet oder öffne ein bestehendes
2. Kopiere die Spreadsheet ID aus der URL:
   ```
   https://docs.google.com/spreadsheets/d/SPREADSHEET_ID_HERE/edit
   ```
3. Teile das Sheet mit der Service Account E-Mail (aus credentials.json):
   - Öffne das Google Sheet
   - Klicke auf "Teilen"
   - Füge die Service Account E-Mail hinzu (z.B. `bundesanzeiger-scraper@project-id.iam.gserviceaccount.com`)
   - Gib "Editor" Rechte

## Konfiguration

### 1. Umgebungsvariablen einrichten

Kopiere die Beispiel-Datei und passe sie an:

```bash
cp .env.example .env
```

Bearbeite `.env` und fülle die Werte aus:

```env
MAX_ENTRIES=100
GOOGLE_CREDENTIALS_PATH=credentials.json
GOOGLE_SPREADSHEET_ID=deine_spreadsheet_id_hier
WORKSHEET_NAME=Bundesanzeiger Data
```

### 2. Credentials-Datei platzieren

Stelle sicher, dass `credentials.json` im Projekt-Verzeichnis liegt.

## Verwendung

### Manuell ausführen

```bash
# Mit .env Datei
python bundesanzeiger_scraper.py

# Oder mit direkten Umgebungsvariablen
GOOGLE_SPREADSHEET_ID=your_id python bundesanzeiger_scraper.py
```

### Mit n8n automatisieren

#### Option 1: Execute Command Node

1. Erstelle einen neuen Workflow in n8n
2. Füge einen **Schedule Trigger** hinzu:
   - Mode: "Run Once at a Specific Time"
   - Oder: "Run Every Day at..."
   - Zeit: z.B. 09:00 Uhr

3. Füge einen **Execute Command** Node hinzu:
   - Command: `/pfad/zum/venv/bin/python`
   - Arguments (als JSON Array):
     ```json
     ["/pfad/zum/bundesanzeiger_scraper.py"]
     ```
   - Environment Variables (als JSON Objekt):
     ```json
     {
       "MAX_ENTRIES": "100",
       "GOOGLE_CREDENTIALS_PATH": "/pfad/zum/credentials.json",
       "GOOGLE_SPREADSHEET_ID": "deine_spreadsheet_id",
       "WORKSHEET_NAME": "Bundesanzeiger Data"
     }
     ```

4. Optional: Füge einen **Filter** Node hinzu (nach Google Sheets):
   - Filtere Dubletten heraus (basierend auf Datum oder anderen eindeutigen Feldern)

5. Optional: Füge einen **Email** oder **Slack** Node für Benachrichtigungen hinzu

#### Option 2: HTTP Request + Python Server

Falls dein n8n auf einem anderen Server läuft, kannst du den Scraper als API bereitstellen:

```python
# Erstelle einen einfachen Flask-Server (flask_server.py)
from flask import Flask, jsonify
import subprocess

app = Flask(__name__)

@app.route('/scrape', methods=['POST'])
def scrape():
    try:
        result = subprocess.run(
            ['python', 'bundesanzeiger_scraper.py'],
            capture_output=True,
            text=True
        )
        return jsonify({
            'success': result.returncode == 0,
            'output': result.stdout,
            'error': result.stderr
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
```

Dann in n8n einen **HTTP Request** Node verwenden:
- Method: POST
- URL: `http://your-server:5000/scrape`

#### Option 3: Google Cloud Functions (Serverless)

Deploye den Scraper als Google Cloud Function für vollständig serverless Betrieb:

1. Erstelle `main.py`:
```python
from bundesanzeiger_scraper import main as scraper_main

def bundesanzeiger_scraper(request):
    try:
        scraper_main()
        return {'success': True, 'message': 'Scraping completed'}, 200
    except Exception as e:
        return {'success': False, 'error': str(e)}, 500
```

2. Deploye zu Google Cloud:
```bash
gcloud functions deploy bundesanzeiger-scraper \
  --runtime python39 \
  --trigger-http \
  --allow-unauthenticated \
  --set-env-vars GOOGLE_SPREADSHEET_ID=your_id
```

3. Rufe die Function von n8n mit HTTP Request auf

## n8n Workflow Beispiel

Hier ist ein kompletter n8n Workflow:

```
[Schedule Trigger] → [Execute Command] → [Google Sheets (Read)] → [Filter (Remove Duplicates)] → [Email Notification]
```

### Dubletten-Filter in n8n

Um Einträge zu filtern, die bereits am Vortag erfasst wurden:

1. **Google Sheets Read** Node:
   - Lese die letzten 200 Einträge aus dem Sheet

2. **Filter** Node:
   - Bedingung: `{{ $json.scraped_at }}` ist größer als "gestern 00:00"
   - Oder vergleiche spezifische Felder (z.B. Publikations-ID)

3. **Code** Node (JavaScript):
   ```javascript
   const today = new Date();
   const yesterday = new Date(today);
   yesterday.setDate(yesterday.getDate() - 1);

   const newItems = items.filter(item => {
     const scrapedDate = new Date(item.json.scraped_at);
     return scrapedDate > yesterday;
   });

   return newItems;
   ```

## Ausgabe

### Google Sheets

Die Daten werden in folgendem Format in Google Sheets gespeichert:

| scraped_at | row_number | column_1 | column_2 | column_3 | ... |
|------------|------------|----------|----------|----------|-----|
| 2026-01-15T10:30:00 | 1 | Wert 1 | Wert 2 | Wert 3 | ... |

- `scraped_at`: Zeitstempel des Scrapings (ISO 8601 Format)
- `row_number`: Laufende Nummer
- `column_1`, `column_2`, etc.: Die Spalten aus der Bundesanzeiger-Tabelle

### JSON Backup

Zusätzlich wird jeder Scraping-Durchlauf als JSON-Datei gespeichert:

```
bundesanzeiger_data_20260115_103000.json
```

Format:
```json
[
  {
    "scraped_at": "2026-01-15T10:30:00.000000",
    "row_number": 1,
    "column_1": "Wert 1",
    "column_2": "Wert 2",
    "column_3": "Wert 3"
  }
]
```

## Fehlerbehandlung

Der Scraper enthält umfassendes Error-Handling:

- **Timeout-Fehler**: Falls die Seite nicht lädt (60 Sekunden Timeout)
- **Keine Daten gefunden**: Warnung, aber kein Fehler
- **Google Sheets Fehler**: Detaillierte Fehlermeldungen
- **Fehlende Credentials**: Validierung beim Start

### Exit Codes

- `0`: Erfolgreich
- `1`: Fehler aufgetreten (siehe Logs)

### Logging

Alle Aktivitäten werden geloggt:

```
2026-01-15 10:30:00 - INFO - Starting scraper for https://www.bundesanzeiger.de/pub/de/to_nlp_start
2026-01-15 10:30:05 - INFO - Loading page...
2026-01-15 10:30:08 - INFO - Waiting for table to load...
2026-01-15 10:30:10 - INFO - Extracting table data...
2026-01-15 10:30:12 - INFO - Found 150 rows
2026-01-15 10:30:15 - INFO - Successfully scraped 100 entries
2026-01-15 10:30:20 - INFO - Connecting to Google Sheets...
2026-01-15 10:30:25 - INFO - Uploading 100 rows to Google Sheets...
2026-01-15 10:30:30 - INFO - Successfully uploaded data to Google Sheets
2026-01-15 10:30:30 - INFO - Process completed successfully
```

## Troubleshooting

### Problem: 403 Forbidden Error

Die Website blockiert den Zugriff. Der Scraper verwendet bereits Browser-Automation mit User-Agent. Falls es weiterhin nicht funktioniert:

- Erhöhe die Wartezeiten im Code
- Verwende einen Proxy
- Führe den Scraper von verschiedenen IPs aus

### Problem: Keine Tabelle gefunden

Die Seitenstruktur hat sich geändert. Passe die Selektoren in `bundesanzeiger_scraper.py` an:

```python
# Zeile ~70-80
rows = page.query_selector_all('table tbody tr')
```

### Problem: Google Sheets Upload schlägt fehl

- Überprüfe, ob die Service Account E-Mail Zugriff auf das Sheet hat
- Stelle sicher, dass die Spreadsheet ID korrekt ist
- Überprüfe, ob die Google Sheets API aktiviert ist

### Problem: Playwright Browser nicht gefunden

Installiere die Browser manuell:

```bash
playwright install chromium
```

## Anpassungen

### Andere Anzahl an Einträgen

Ändere die `MAX_ENTRIES` Umgebungsvariable:

```bash
MAX_ENTRIES=200 python bundesanzeiger_scraper.py
```

### Andere Worksheet-Name

```bash
WORKSHEET_NAME="Meine Daten" python bundesanzeiger_scraper.py
```

### Erweiterte Datenextraktion

Falls du spezifische Spalten extrahieren möchtest, passe die `scrape()` Methode an:

```python
# In bundesanzeiger_scraper.py, Zeile ~80-90
entry = {
    'scraped_at': datetime.now().isoformat(),
    'publikation': cells[0].inner_text().strip(),
    'firma': cells[1].inner_text().strip(),
    'datum': cells[2].inner_text().strip(),
    # ... weitere Felder
}
```

## Sicherheit

⚠️ **Wichtig**:

- Committe NIE die `credentials.json` Datei
- Committe NIE die `.env` Datei mit echten Daten
- Verwende Secret Management für produktive Umgebungen (z.B. n8n Credentials)
- Rotiere regelmäßig die Service Account Keys

## Lizenz

MIT License

## Support

Bei Fragen oder Problemen:

1. Überprüfe die Logs
2. Stelle sicher, dass alle Voraussetzungen erfüllt sind
3. Teste den Scraper manuell vor der n8n-Integration
4. Überprüfe die n8n-Logs für Workflow-spezifische Fehler

## Weitere Entwicklung

Mögliche Erweiterungen:

- [ ] Datenbank-Integration (PostgreSQL, MongoDB)
- [ ] Webhook-Benachrichtigungen bei neuen Einträgen
- [ ] Dashboard für historische Daten
- [ ] Filterung nach spezifischen Publikationstypen
- [ ] Export zu CSV/Excel
- [ ] Vergleich mit vorherigen Daten (Änderungserkennung)
- [ ] Multi-Threaded Scraping für bessere Performance
