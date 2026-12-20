# norfix-fastapi

FastAPI SDK/demo for the NORFIX licensing API (`/api/client/*`). This one is a
service pattern, not a desktop loader: your app keeps the `secret` server-side
and verifies end-user sessions through `/api/client/session-check` before
serving protected routes.

## Layout

- `norfix_client.py` — the SDK (`NorfixClient`, `NorfixError`, `remote_hwid`)
- `main.py` — FastAPI demo: HTML login UI + a gated `/api/feature` example
- `requirements.txt` — fastapi, uvicorn, python-multipart

## Run the demo

```bash
pip install -r requirements.txt
uvicorn main:app --port 8788
```

1. Edit `main.py`: set `BASE_URL`, `APP_NAME`, `OWNER_ID`, `SECRET`.
2. Open `http://127.0.0.1:8788`.
3. **Handshake**, then **License login** or **Register** + **User login**.
4. `GET /api/feature?license_key=NRFX-...` shows the gated-endpoint pattern.

## Use the SDK

```python
from norfix_client import NorfixClient, remote_hwid

client = NorfixClient("https://your-domain", "MyApp", "OWNER_ID", "SECRET", "1.0")
client.license_login("NRFX-XXXX-XXXX-XXXX", hwid=remote_hwid("stable-user-id"))
client.session_check(license_key="NRFX-XXXX-XXXX-XXXX", hwid=...)
```

Failures raise `NorfixError` with `.status` (HTTP code, 0 = connection problem)
and the server's `detail` as `.message`.
