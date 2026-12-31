# guardXpert Risiko-Heatmap

Monatlich aktualisierte Einschätzung aktueller Risiken für kleine und mittlere Unternehmen im DACH-Raum.

- Öffentliche Seite: https://heatmap.guardxpert.de (Cloudflare Worker `guardxpert-heatmap`, statische Auslieferung)
- Editor: https://heat.guardxpert.de (Cloudflare Worker `heatmap-editor`, geschützt durch Cloudflare Access)

## Inhalte

- `meta.json`: Ausgabemonat im Format `JJJJ-MM`
- `risks/manifest.json`: Liste der angezeigten Dateien
- `risks/*.json`: ein Risiko pro Datei mit `id`, `titel`, `ew` (Eintrittswahrscheinlichkeit 0–1), `aw` (Auswirkung 0–1), `ampel` (`gruen`, `gelb`, `orange`, `rot`), `einschaetzung`, `relevanz`, optional `quellen` (Liste aus `titel` und `url`)
