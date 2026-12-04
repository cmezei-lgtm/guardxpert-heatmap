import os
import json
from urllib.parse import parse_qs

ADMIN_USER = os.environ.get("ADMIN_USER", "admin")
ADMIN_PASS = os.environ.get("ADMIN_PASS", "heatmap2026")

RISKS_DIR = os.path.join(os.path.dirname(__file__), "risks")
MANIFEST = os.path.join(RISKS_DIR, "manifest.json")

def load_manifest():
    if not os.path.exists(MANIFEST):
        return []
    with open(MANIFEST, "r", encoding="utf-8") as f:
        return json.load(f)

def load_risk(filename):
    path = os.path.join(RISKS_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_risk(filename, data):
    path = os.path.join(RISKS_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def application(environ, start_response):
    path = environ.get("PATH_INFO", "/")
    method = environ.get("REQUEST_METHOD", "GET")

    # Simple cookie-based session
    cookies = {}
    if "HTTP_COOKIE" in environ:
        for c in environ["HTTP_COOKIE"].split(";"):
            if "=" in c:
                k, v = c.strip().split("=", 1)
                cookies[k] = v

    logged_in = cookies.get("heatmap_auth") == "ok"

    if path == "/login":
        if method == "POST":
            try:
                length = int(environ.get("CONTENT_LENGTH", 0))
            except ValueError:
                length = 0
            body = environ["wsgi.input"].read(length).decode("utf-8")
            form = parse_qs(body)
            user = form.get("username", [""])[0]
            pw = form.get("password", [""])[0]
            if user == ADMIN_USER and pw == ADMIN_PASS:
                start_response("302 Found", [
                    ("Location", "/"),
                    ("Set-Cookie", "heatmap_auth=ok; Path=/; HttpOnly")
                ])
                return [b""]
            else:
                html = LOGIN_HTML.replace("{{error}}", "Falsche Zugangsdaten")
        else:
            html = LOGIN_HTML.replace("{{error}}", "")
        start_response("200 OK", [("Content-Type", "text/html; charset=utf-8")])
        return [html.encode("utf-8")]

    if path == "/logout":
        start_response("302 Found", [
            ("Location", "/login"),
            ("Set-Cookie", "heatmap_auth=; Path=/; Max-Age=0")
        ])
        return [b""]

    if not logged_in:
        start_response("302 Found", [("Location", "/login")])
        return [b""]

    # Editor
    if path == "/" and method == "GET":
        files = load_manifest()
        risks_html = ""
        for fn in files:
            try:
                r = load_risk(fn)
                risks_html += render_risk_form(fn, r)
            except Exception:
                continue
        html = EDITOR_HTML.replace("{{risks}}", risks_html)
        start_response("200 OK", [("Content-Type", "text/html; charset=utf-8")])
        return [html.encode("utf-8")]

    if path == "/save" and method == "POST":
        try:
            length = int(environ.get("CONTENT_LENGTH", 0))
        except ValueError:
            length = 0
        body = environ["wsgi.input"].read(length).decode("utf-8")
        form = parse_qs(body)
        filename = form.get("filename", [""])[0]
        if filename.endswith(".json"):
            data = {
                "id": form.get("id", [""])[0].strip(),
                "titel": form.get("titel", [""])[0].strip(),
                "ew": float(form.get("ew", ["0.5"])[0]),
                "aw": float(form.get("aw", ["0.5"])[0]),
                "ampel": form.get("ampel", ["gelb"])[0],
                "einschaetzung": form.get("einschaetzung", [""])[0].strip(),
                "relevanz": form.get("relevanz", [""])[0].strip(),
            }
            save_risk(filename, data)
        start_response("302 Found", [("Location", "/")])
        return [b""]

    start_response("404 Not Found", [("Content-Type", "text/plain")])
    return [b"Not Found"]

def render_risk_form(filename, risk):
    ampel_options = ""
    for val, label in [("gruen","Gr\u00fcn"),("gelb","Gelb"),("orange","Orange"),("rot","Rot")]:
        sel = " selected" if risk.get("ampel") == val else ""
        ampel_options += f'<option value="{val}"{sel}>{label}</option>'
    return f"""
    <div class="risk">
      <form method="post" action="/save">
        <input type="hidden" name="filename" value="{filename}">
        <label>Titel</label>
        <input type="text" name="titel" value="{risk.get('titel','')}" required>
        <label>ID</label>
        <input type="text" name="id" value="{risk.get('id','')}" required>
        <div style="display:flex;gap:1rem;">
          <div style="flex:1"><label>EW (0-1)</label><input type="number" name="ew" min="0" max="1" step="0.01" value="{risk.get('ew',0.5)}" required></div>
          <div style="flex:1"><label>AW (0-1)</label><input type="number" name="aw" min="0" max="1" step="0.01" value="{risk.get('aw',0.5)}" required></div>
          <div style="flex:1"><label>Ampel</label><select name="ampel">{ampel_options}</select></div>
        </div>
        <label>Einschätzung</label>
        <textarea name="einschaetzung">{risk.get('einschaetzung','')}</textarea>
        <label>Relevanz für KMU</label>
        <textarea name="relevanz">{risk.get('relevanz','')}</textarea>
        <button type="submit">Speichern</button>
      </form>
    </div>
    """

LOGIN_HTML = """<!DOCTYPE html>
<html lang="de"><head><meta charset="UTF-8"><title>Login</title>
<style>body{font-family:system-ui,sans-serif;background:#f5f5f5;display:flex;align-items:center;justify-content:center;height:100vh;margin:0}
.box{background:white;padding:2rem;border-radius:8px;box-shadow:0 2px 10px rgba(0,0,0,.1);width:320px}
input{width:100%;padding:0.6rem;margin:0.4rem 0 1rem;border:1px solid #ccc;border-radius:4px;box-sizing:border-box}
button{width:100%;padding:0.7rem;background:#222;color:white;border:none;border-radius:4px;cursor:pointer}
.error{color:#c00;font-size:0.9rem}</style></head>
<body><div class="box"><h2>Heatmap Editor</h2><p class="error">{{error}}</p>
<form method="post"><input type="text" name="username" placeholder="Benutzername" required autofocus>
<input type="password" name="password" placeholder="Passwort" required>
<button type="submit">Anmelden</button></form></div></body></html>"""

EDITOR_HTML = """<!DOCTYPE html>
<html lang="de"><head><meta charset="UTF-8"><title>Risiken bearbeiten</title>
<style>body{font-family:system-ui,sans-serif;max-width:900px;margin:2rem auto;padding:0 1rem;background:#f7f7f7}
h1{border-bottom:2px solid #333}.risk{background:white;padding:1rem 1.2rem;margin:1rem 0;border-radius:8px;box-shadow:0 1px 3px rgba(0,0,0,.08)}
label{display:block;margin-top:0.6rem;font-weight:500;font-size:0.9rem}
input,textarea,select{width:100%;padding:0.45rem;border:1px solid #ccc;border-radius:4px;box-sizing:border-box;font-family:inherit}
textarea{min-height:80px}button{padding:0.5rem 1rem;background:#222;color:white;border:none;border-radius:4px;cursor:pointer;margin-top:0.8rem}
.logout{float:right;background:#666;color:white;padding:0.4rem 0.8rem;text-decoration:none;border-radius:4px}</style></head>
<body><h1>Risiken bearbeiten <a href="/logout" class="logout">Logout</a></h1>
<p>EW = Eintrittswahrscheinlichkeit (0–1), AW = Auswirkung (0–1).</p>
{{risks}}
<p style="margin-top:2rem;color:#666;font-size:0.9rem">Neue Risiken über neue JSON-Datei + Eintrag in manifest.json.</p>
</body></html>"""
