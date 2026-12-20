"""NORFIX demo service — FastAPI serving a license-login web UI.

Run:  pip install -r requirements.txt && uvicorn main:app --port 8788
Open: http://127.0.0.1:8788
"""

from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse

from norfix_client import NorfixClient, NorfixError, remote_hwid

# --- fill these in from your NORFIX dashboard (Apps -> your app) -------------
BASE_URL = "http://127.0.0.1:8090"
APP_NAME = "DemoApp"
OWNER_ID = "YOUR_OWNER_ID"
SECRET = "YOUR_APP_SECRET"
VERSION = "1.0"
# ----------------------------------------------------------------------------

app = FastAPI(title="NORFIX License Demo")
client = NorfixClient(BASE_URL, APP_NAME, OWNER_ID, SECRET, VERSION)

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>NORFIX - License Demo</title>
<style>
  body {{ font: 14px/1.5 system-ui, sans-serif; background: #0d1117; color: #e6edf3; max-width: 620px; margin: 40px auto; padding: 0 16px; }}
  label {{ display: block; margin: 10px 0 4px; color: #9da7b3; }}
  input {{ width: 100%; padding: 8px 10px; border: 1px solid #30363d; border-radius: 6px; background: #161b22; color: inherit; box-sizing: border-box; }}
  button {{ margin: 14px 6px 0 0; padding: 8px 14px; border: 1px solid #30363d; border-radius: 6px; background: #21262d; color: inherit; cursor: pointer; }}
  button:hover {{ background: #2d333b; }}
  pre {{ background: #161b22; border: 1px solid #30363d; border-radius: 6px; padding: 12px; white-space: pre-wrap; min-height: 80px; }}
</style></head><body>
<h1>NORFIX &mdash; License Demo</h1>
<form method="post" action="/action">
  <label>License key <input name="license_key" autocomplete="off"></label>
  <label>Username <input name="username" autocomplete="off"></label>
  <label>Password <input name="password" type="password"></label>
  <button name="action" value="handshake">Handshake</button>
  <button name="action" value="license">License login</button>
  <button name="action" value="login">User login</button>
  <button name="action" value="register">Register</button>
</form>
<h2>Result</h2><pre>{result}</pre>
<p style="color:#9da7b3">Session check is exercised per request — a real app would
keep username/license + hwid in its own session and call
<code>client.session_check(...)</code> on each heartbeat.</p>
</body></html>"""


def render(result: str = "") -> HTMLResponse:
    return HTMLResponse(PAGE.format(result=result))


@app.get("/", response_class=HTMLResponse)
def index():
    return render()


@app.post("/action", response_class=HTMLResponse)
def action(
    action: str = Form(...),
    license_key: str = Form(""),
    username: str = Form(""),
    password: str = Form(""),
):
    hwid = remote_hwid(username or license_key)
    try:
        if action == "handshake":
            data = client.handshake()
        elif action == "license":
            data = client.license_login(license_key, hwid)
        elif action == "login":
            data = client.login(username, password, hwid)
        elif action == "register":
            data = client.register(username, password, license_key, hwid)
        else:
            return render("Unknown action")
        return render(str(data.get("message") or data))
    except NorfixError as exc:
        status = f"HTTP {exc.status}" if exc.status else "error"
        return render(f"[{status}] {exc.message}")


# A protected endpoint a real app would gate behind a live session check.
@app.get("/api/feature")
def feature(username: str = "", license_key: str = ""):
    try:
        check = client.session_check(username=username, license_key=license_key,
                                     hwid=remote_hwid(username or license_key))
    except NorfixError as exc:
        return {"success": False, "error": exc.message, "status": exc.status}
    return {"success": True, "feature": "premium-content", "user": check.get("user")}
