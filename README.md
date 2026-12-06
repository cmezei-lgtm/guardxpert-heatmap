# guardxpert Heatmap

Schlanke BCM Risk-Heatmap für KMU (DACH).

- Hosting: Cloudflare Pages
- Domain: heatmap.guardxpert.de
- Inhalte: JSON-Dateien im Ordner `risks/`
- Editor: Decap CMS unter `/admin`

## Editor nutzen

1. Gehe zu https://heatmap.guardxpert.de/admin
2. Beim ersten Mal mit GitHub autorisieren (OAuth App muss einmalig eingerichtet sein – siehe unten).
3. Risiken direkt im Formular bearbeiten oder neue anlegen.
4. Speichern → Commit ins Repo → Cloudflare baut die Seite neu.

### Einmalige OAuth-Einrichtung (nur beim ersten Mal)

Decap CMS braucht eine GitHub OAuth App:

1. GitHub → Settings → Developer settings → OAuth Apps → New OAuth App
2. Homepage URL: `https://heatmap.guardxpert.de`
3. Authorization callback URL: `https://heatmap.guardxpert.de/admin/`
4. Client ID in die `admin/config.yml` unter `backend` eintragen (oder über Umgebungsvariable).

Alternativ kann man den offenen Community-Proxy nutzen, ist aber weniger privat.

## Neues Risiko

- Im Editor anlegen **oder**
- JSON-Datei in `risks/` + Eintrag in `manifest.json`.

EW/AW steuern die Position in der Matrix.
