# Number Baseball

Version 7 of the Number Baseball game. It includes a command-line game and a Flask web app. Game rules are in `baseball.py`; the web interface uses `web_app.py` with the files in `templates/` and `static/`.

## Run the web app on Windows

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .\web_app.py
```

Open <http://127.0.0.1:5000> in a browser. The server is configured for local access only.

## Run the command-line game

```powershell
py .\baseball.py
```

Game records are stored in `baseball_records.json` beside the game source. The web app and command-line game use the same record file.

## Run the web app tests

```powershell
.\.venv\Scripts\python.exe -m unittest test_web_app.py
```

For a comparison of browser, Windows desktop, and phone app options, see [APP_FORMS_REPORT.md](./APP_FORMS_REPORT.md). For Windows packaging and WebView2 details, see [WINDOWS_APP_WEBVIEW2_REPORT.md](./WINDOWS_APP_WEBVIEW2_REPORT.md). For phone app size estimates, see [PHONE_APP_SIZE_REPORT.md](./PHONE_APP_SIZE_REPORT.md); for offline design, implementation, sizing, and distribution, see [PHONE_APP_DEVELOPMENT_REPORT.md](./PHONE_APP_DEVELOPMENT_REPORT.md).
