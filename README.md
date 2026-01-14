# Question Heading Highlighter

Eine Chrome-Extension, die Überschriften erkennt, die mit deutschen Fragewörtern beginnen, und diese farblich hervorhebt sowie mit einem visuellen Chip/Pill markiert.

## Features

- ✅ Erkennt automatisch Überschriften (h1-h6), die mit Fragewörtern beginnen
- ✅ Hebt erkannte Überschriften farblich hervor
- ✅ Fügt einen visuellen "?" Pill/Chip hinzu
- ✅ Unterstützt über 30 deutsche Fragewörter (Wie, Was, Wo, Warum, Weshalb, etc.)
- ✅ Funktioniert mit dynamisch hinzugefügten Inhalten
- ✅ Responsive Design
- ✅ Dunkelmodus-Unterstützung

## Unterstützte Fragewörter

Die Extension erkennt folgende deutsche Fragewörter:

- Grundlegende: wer, wie, was, wo, wann, warum, weshalb, wieso
- Welche-Varianten: welche, welcher, welches, welchem, welchen
- Wo-Kombinationen: wohin, woher, woran, wodurch, womit, wofür, wogegen, wozu, wovor, worauf, worin, woraus, worüber, worunter, wobei, wovon
- Erweiterte: inwieweit, inwiefern, wieviel, wieviele, weswegen

## Installation

### Aus dem Quellcode installieren

1. Klonen oder laden Sie dieses Repository herunter
2. Öffnen Sie Chrome und navigieren Sie zu `chrome://extensions/`
3. Aktivieren Sie den "Entwicklermodus" (oben rechts)
4. Klicken Sie auf "Entpackte Erweiterung laden"
5. Wählen Sie den Ordner aus, der die Extension-Dateien enthält
6. Die Extension ist nun aktiv und funktioniert auf allen Webseiten

## Verwendung

Die Extension funktioniert automatisch auf allen Webseiten. Überschriften, die mit einem Fragewort beginnen, werden:

- Mit einem gelb-orangen Hintergrund hervorgehoben
- Mit einem orangenen "?" Pill/Chip am Anfang markiert
- Bei Hover-Effekten interaktiv angezeigt

### Testen

Öffnen Sie die mitgelieferte `test.html` Datei in Chrome, um die Funktionalität zu testen:

```bash
# Öffnen Sie die Test-Datei im Browser
open test.html  # macOS
xdg-open test.html  # Linux
start test.html  # Windows
```

## Dateien

- `manifest.json` - Extension-Konfiguration
- `content.js` - Hauptlogik zur Erkennung und Markierung von Überschriften
- `styles.css` - Styling für Hervorhebung und Pill/Chip
- `icon*.svg` - Extension-Icons
- `test.html` - Test-Seite zum Ausprobieren der Extension

## Anpassung

### Farben ändern

Bearbeiten Sie `styles.css`, um die Farben anzupassen:

```css
/* Hintergrundfarbe der Hervorhebung */
.question-heading-highlight {
  background: linear-gradient(120deg, #fef3c7 0%, #fde68a 100%) !important;
}

/* Pill-Farbe */
.question-heading-pill {
  background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%) !important;
}
```

### Weitere Fragewörter hinzufügen

Bearbeiten Sie `content.js` und fügen Sie Wörter zum `questionWords` Array hinzu:

```javascript
const questionWords = [
  'wer', 'wie', 'was', // ... weitere Wörter
  'ihrneueswort'
];
```

## Technische Details

- **Manifest Version**: 3 (neuester Chrome Extension Standard)
- **Permissions**: Keine speziellen Berechtigungen erforderlich
- **Content Script**: Läuft auf allen URLs
- **DOM Observer**: Erkennt dynamisch hinzugefügte Überschriften
- **Performance**: Minimale Auswirkung auf Seitengeschwindigkeit

## Kompatibilität

- ✅ Google Chrome (Version 88+)
- ✅ Microsoft Edge (Chromium-basiert)
- ✅ Brave Browser
- ✅ Opera (Chromium-basiert)
- ✅ Andere Chromium-basierte Browser

## Lizenz

MIT License

## Entwicklung

### Änderungen testen

1. Nehmen Sie Ihre Änderungen an den Dateien vor
2. Gehen Sie zu `chrome://extensions/`
3. Klicken Sie auf das Aktualisieren-Symbol bei Ihrer Extension
4. Laden Sie die Testseite neu, um die Änderungen zu sehen

### Debugging

1. Öffnen Sie die Chrome DevTools (F12)
2. Gehen Sie zum "Console" Tab
3. Fehler und Logs der Extension werden hier angezeigt
