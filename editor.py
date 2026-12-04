import os
import json
from flask import Flask, request, redirect, url_for, session, render_template_string, flash
from functools import wraps

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-me-in-production-please-32chars")

# Sehr einfaches Login – bitte später ändern
ADMIN_USER = os.environ.get("ADMIN_USER", "admin")
ADMIN_PASS = os.environ.get("ADMIN_PASS", "heatmap2026")

RISKS_DIR = os.path.join(os.path.dirname(__file__), "risks")
MANIFEST = os.path.join(RISKS_DIR, "manifest.json")

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("logged_in"):
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

def load_manifest():
    if not os.path.exists(MANIFEST):
        return []
    with open(MANIFEST, "r", encoding="utf-8") as f:
        return json.load(f)

def save_manifest(files):
    with open(MANIFEST, "w", encoding="utf-8") as f:
        json.dump(files, f, indent=2, ensure_ascii=False)

def load_risk(filename):
    path = os.path.join(RISKS_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_risk(filename, data):
    path = os.path.join(RISKS_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

LOGIN_HTML = """
<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="UTF-8">
  <title>Login – Heatmap Editor</title>
  <style>
    body { font-family: system-ui, sans-serif; background:#f5f5f5; display:flex; align-items:center; justify-content:center; height:100vh; margin:0; }
    .box { background:white; padding:2rem; border-radius:8px; box-shadow:0 2px 10px rgba(0,0,0,.1); width:320px; }
    input { width:100%; padding:0.6rem; margin:0.4rem 0 1rem; border:1px solid #ccc; border-radius:4px; box-sizing:border-box; }
    button { width:100%; padding:0.7rem; background:#222; color:white; border:none; border-radius:4px; cursor:pointer; }
    .error { color:#c00; font-size:0.9rem; }
  </style>
</head>
<body>
  <div class="box">
    <h2>Heatmap Editor</h2>
    {% if error %}<p class="error">{{ error }}</p>{% endif %}
    <form method="post">
      <input type="text" name="username" placeholder="Benutzername" required autofocus>
      <input type="password" name="password" placeholder="Passwort" required>
      <button type="submit">Anmelden</button>
    </form>
  </div>
</body>
</html>
"""

EDITOR_HTML = """
<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="UTF-8">
  <title>Risiken bearbeiten</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 900px; margin: 2rem auto; padding: 0 1rem; background:#f7f7f7; }
    h1 { border-bottom: 2px solid #333; }
    .risk { background:white; padding:1rem 1.2rem; margin:1rem 0; border-radius:8px; box-shadow:0 1px 3px rgba(0,0,0,.08); }
    label { display:block; margin-top:0.6rem; font-weight:500; font-size:0.9rem; }
    input[type=text], input[type=number], textarea, select { width:100%; padding:0.45rem; border:1px solid #ccc; border-radius:4px; box-sizing:border-box; font-family:inherit; }
    textarea { min-height:80px; }
    button, .btn { padding:0.5rem 1rem; background:#222; color:white; border:none; border-radius:4px; cursor:pointer; text-decoration:none; display:inline-block; }
    .logout { float:right; background:#666; }
    .ampel-gruen { background:#d4edda; }
    .ampel-gelb { background:#fff3cd; }
    .ampel-orange { background:#ffe5d0; }
    .ampel-rot { background:#f8d7da; }
  </style>
</head>
<body>
  <h1>Risiken bearbeiten <a href="{{ url_for('logout') }}" class="btn logout">Logout</a></h1>
  <p>EW = Eintrittswahrscheinlichkeit (0–1), AW = Auswirkung (0–1). Höhere Werte = weiter rechts / weiter oben in der Matrix.</p>

  {% for risk in risks %}
  <div class="risk">
    <form method="post" action="{{ url_for('save') }}">
      <input type="hidden" name="filename" value="{{ risk._filename }}">
      <label>Titel</label>
      <input type="text" name="titel" value="{{ risk.titel }}" required>

      <label>ID (intern)</label>
      <input type="text" name="id" value="{{ risk.id }}" required>

      <div style="display:flex; gap:1rem;">
        <div style="flex:1">
          <label>EW (0–1)</label>
          <input type="number" name="ew" min="0" max="1" step="0.01" value="{{ risk.ew }}" required>
        </div>
        <div style="flex:1">
          <label>AW (0–1)</label>
          <input type="number" name="aw" min="0" max="1" step="0.01" value="{{ risk.aw }}" required>
        </div>
        <div style="flex:1">
          <label>Ampel</label>
          <select name="ampel">
            <option value="gruen" {% if risk.ampel=='gruen' %}selected{% endif %}>Grün</option>
            <option value="gelb" {% if risk.ampel=='gelb' %}selected{% endif %}>Gelb</option>
            <option value="orange" {% if risk.ampel=='orange' %}selected{% endif %}>Orange</option>
            <option value="rot" {% if risk.ampel=='rot' %}selected{% endif %}>Rot</option>
          </select>
        </div>
      </div>

      <label>Einschätzung</label>
      <textarea name="einschaetzung">{{ risk.einschaetzung }}</textarea>

      <label>Relevanz für KMU</label>
      <textarea name="relevanz">{{ risk.relevanz }}</textarea>

      <button type="submit" style="margin-top:0.8rem;">Speichern</button>
    </form>
  </div>
  {% endfor %}

  <p style="margin-top:2rem; color:#666; font-size:0.9rem;">
    Neue Risiken: Lege eine neue JSON-Datei im Ordner <code>risks/</code> an und trage den Dateinamen in <code>manifest.json</code> ein.<br>
    Öffentliche Ansicht: <a href="/">heatmap.guardxpert.de</a> bzw. die Cloudflare-Seite.
  </p>
</body>
</html>
"""

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        if request.form.get("username") == ADMIN_USER and request.form.get("password") == ADMIN_PASS:
            session["logged_in"] = True
            return redirect(url_for("editor"))
        error = "Falsche Zugangsdaten"
    return render_template_string(LOGIN_HTML, error=error)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/")
@login_required
def editor():
    files = load_manifest()
    risks = []
    for fn in files:
        try:
            data = load_risk(fn)
            data["_filename"] = fn
            risks.append(data)
        except Exception:
            continue
    return render_template_string(EDITOR_HTML, risks=risks)

@app.route("/save", methods=["POST"])
@login_required
def save():
    filename = request.form.get("filename")
    if not filename or not filename.endswith(".json"):
        return "Ungültig", 400

    data = {
        "id": request.form.get("id", "").strip(),
        "titel": request.form.get("titel", "").strip(),
        "ew": float(request.form.get("ew", 0.5)),
        "aw": float(request.form.get("aw", 0.5)),
        "ampel": request.form.get("ampel", "gelb"),
        "einschaetzung": request.form.get("einschaetzung", "").strip(),
        "relevanz": request.form.get("relevanz", "").strip(),
    }
    save_risk(filename, data)
    return redirect(url_for("editor"))

if __name__ == "__main__":
    app.run(debug=True)
