# WiWo Screenshot Scheduler - n8n Lösung

Automatische Screenshots von wiwo.de alle 3 Stunden mit morgendlichem E-Mail-Report.

## Übersicht

Diese Lösung besteht aus zwei n8n-Workflows:

1. **Screenshot Capture** - Macht alle 3 Stunden Screenshots (7:30, 10:30, 13:30, 16:30, 19:30, 22:30)
2. **Email Report** - Versendet morgens um 8:00 Uhr alle Screenshots des Vortages per E-Mail

## Voraussetzungen

### 1. Screenshot-API Account

Da n8n keine eingebaute Screenshot-Funktion hat, wird ein externer Dienst benötigt.

**Empfohlene Optionen:**

| Dienst | Kostenlos | Link |
|--------|-----------|------|
| APIFlash | 100/Monat | https://apiflash.com |
| ScreenshotOne | 100/Monat | https://screenshotone.com |
| Urlbox | 7 Tage Trial | https://urlbox.io |
| ScrapingBee | 1000 Credits | https://scrapingbee.com |

> **Hinweis:** Bei 6 Screenshots/Tag benötigst du ca. 180 Screenshots/Monat.
> APIFlash bietet einen günstigen Starter-Plan für $7/Monat mit 1000 Screenshots.

### 2. SMTP-Zugang für E-Mail-Versand

Du benötigst SMTP-Zugangsdaten für den E-Mail-Versand. Optionen:
- Dein E-Mail-Provider (Gmail, Outlook, etc.)
- Transaktions-E-Mail-Dienst (SendGrid, Mailgun, etc.)

### 3. n8n Dateisystem-Zugriff

Die Screenshots werden im n8n-Dateisystem gespeichert. Stelle sicher, dass der Ordner `/data/screenshots/` existiert und beschreibbar ist.

## Installation

### Schritt 1: Workflows importieren

1. Öffne n8n
2. Gehe zu **Workflows** → **Import from File**
3. Importiere `workflow-screenshot-capture.json`
4. Importiere `workflow-email-report.json`

### Schritt 2: Umgebungsvariablen setzen

Gehe in n8n zu **Settings** → **Environment Variables** und füge hinzu:

```
APIFLASH_KEY=dein_api_key_hier
EMAIL_RECIPIENT=deine.email@beispiel.de
```

### Schritt 3: SMTP-Credentials einrichten

1. Gehe zu **Credentials** → **Add Credential**
2. Wähle **SMTP**
3. Konfiguriere deine SMTP-Einstellungen:
   - Host (z.B. `smtp.gmail.com`)
   - Port (z.B. `587`)
   - User (deine E-Mail)
   - Password (App-Passwort bei Gmail)

### Schritt 4: Screenshot-Ordner erstellen

Im n8n-Container oder auf dem Server:

```bash
mkdir -p /data/screenshots
chmod 755 /data/screenshots
```

### Schritt 5: Workflows aktivieren

1. Öffne jeden Workflow
2. Klicke auf **Active** (oben rechts)
3. Beide Workflows sollten nun aktiv sein

## Anpassungen

### Screenshot-API ändern

Wenn du einen anderen Screenshot-Dienst nutzen möchtest, passe den **HTTP Request Node** im Screenshot-Capture-Workflow an:

**Für ScreenshotOne:**
```
URL: https://api.screenshotone.com/take
Parameter:
- access_key: DEIN_KEY
- url: https://www.wiwo.de
- viewport_width: 1200
- viewport_height: 1400
- format: png
- delay: 3
```

**Für ScrapingBee:**
```
URL: https://app.scrapingbee.com/api/v1
Parameter:
- api_key: DEIN_KEY
- url: https://www.wiwo.de
- screenshot: true
- screenshot_full_page: false
- window_width: 1200
- window_height: 1400
```

### Screenshot-Ausschnitt anpassen

Um nur einen bestimmten Bereich zu erfassen (wie im Beispielbild), nutze CSS-Selektoren:

**APIFlash:**
```
element: .main-content  (oder der entsprechende CSS-Selektor)
```

### Zeiten ändern

Im **Schedule Trigger** Node kannst du die Zeiten anpassen:

```json
"triggerAtHour": 7,
"triggerAtMinute": 30
```

### E-Mail-Empfänger ändern

Passe die Umgebungsvariable `EMAIL_RECIPIENT` an oder ändere den Wert direkt im **Send Email** Node.

## Fehlerbehebung

### Screenshots werden nicht erstellt

1. Prüfe die API-Key-Gültigkeit
2. Prüfe das API-Kontingent
3. Teste die API manuell im Browser
4. Prüfe die n8n Execution-Logs

### E-Mails werden nicht versendet

1. Prüfe die SMTP-Credentials
2. Teste die SMTP-Verbindung
3. Prüfe, ob Screenshots im Ordner vorhanden sind
4. Prüfe die n8n Execution-Logs

### Dateisystem-Fehler

1. Prüfe die Schreibrechte für `/data/screenshots/`
2. Bei Docker: Prüfe das Volume-Mapping
3. Stelle sicher, dass genug Speicherplatz vorhanden ist

## Alternative: Cloud-Speicher nutzen

Statt dem lokalen Dateisystem kannst du auch Cloud-Speicher verwenden:

### Google Drive

1. Ersetze den **Write Binary File** Node durch **Google Drive** → **Upload**
2. Ersetze den **Read Binary File** Node durch **Google Drive** → **Download**
3. Richte Google Drive Credentials ein

### Dropbox

1. Nutze den **Dropbox** Node zum Upload/Download
2. Richte Dropbox Credentials ein

## E-Mail-Beispiel

Die generierte E-Mail sieht ungefähr so aus:

```
Betreff: WiWo Tagesübersicht - Montag, 03. Februar 2026

-------------------------------------------
WirtschaftsWoche - Tagesübersicht
Datum: Montag, 03. Februar 2026

[07:30 Uhr]
[Screenshot-Bild]

[10:30 Uhr]
[Screenshot-Bild]

[13:30 Uhr]
[Screenshot-Bild]

... usw.
-------------------------------------------
```

## Support

Bei Fragen zu n8n: https://community.n8n.io
