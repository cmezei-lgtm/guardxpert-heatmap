# guardxpert Heatmap

Schlanke BCM Risk-Heatmap für KMU (DACH).

- Hosting: Cloudflare Pages
- Domain: heatmap.guardxpert.de
- Inhalte: einzelne JSON-Dateien im Ordner `risks/`

## Neues Risiko hinzufügen

1. Neue Datei im Ordner `risks/` anlegen, z. B. `neues-risiko.json`:
```json
{
  "id": "eindeutige-id",
  "titel": "Titel des Risikos",
  "ew": 0.65,
  "aw": 0.70,
  "ampel": "gelb",
  "einschaetzung": "Deine Einschätzung hier...",
  "relevanz": "Warum das für KMU relevant ist..."
}
```
- `ew`: Eintrittswahrscheinlichkeit 0.0–1.0 (höher = weiter rechts)
- `aw`: Auswirkung 0.0–1.0 (höher = weiter oben)
- `ampel`: `gruen`, `gelb`, `orange` oder `rot`

2. Dateinamen in `risks/manifest.json` ergänzen.

3. Committen – die Matrix und die Liste bauen sich automatisch neu auf.

Einschätzungen und Koordinaten (ew/aw) vergibt ihr, die Textdateien können von Tobi oder anderen vorbereitet werden.
