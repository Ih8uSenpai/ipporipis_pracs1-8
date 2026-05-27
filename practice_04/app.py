from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from flask import Flask, jsonify, request  # noqa: E402
from waitress import serve  # noqa: E402

from shared.email_tools import EmailConfig, SMTP_PRESETS, send_email  # noqa: E402

app = Flask(__name__)


FORM_HTML = """<!doctype html>
<html lang="ru">
<head><meta charset="utf-8"><title>Email service</title></head>
<body>
<h1>Веб-сервис отправки email</h1>
<form method="post">
  <p><input name="addr_from" placeholder="Email отправителя"></p>
  <p><input name="password" type="password" placeholder="Пароль приложения"></p>
  <p><input name="addr_to" placeholder="Email получателя" required></p>
  <p><input name="subject" placeholder="Тема"></p>
  <p><textarea name="text" placeholder="Сообщение" rows="8" cols="60"></textarea></p>
  <p><label><input type="checkbox" name="dry_run" checked> Проверочный режим</label></p>
  <p><button type="submit">Отправить</button></p>
</form>
</body>
</html>"""


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        return FORM_HTML

    data = request.get_json(silent=True) or request.form
    host, port, ssl = SMTP_PRESETS["Yandex"]
    config = EmailConfig(
        data.get("addr_from", "student@example.com"),
        data.get("password", ""),
        data.get("smtp_host", host),
        int(data.get("smtp_port", port)),
        ssl,
    )
    dry_run = str(data.get("dry_run", "true")).lower() in {"1", "true", "on", "yes"}
    result = send_email(
        config,
        [data.get("addr_to", "")],
        data.get("subject", ""),
        data.get("text", ""),
        dry_run=dry_run,
    )
    if request.is_json:
        return jsonify({"ok": result.ok, "message": result.message, "recipients": result.recipients})
    return f"<p>{result.message}</p><p><a href='/'>Назад</a></p>"


if __name__ == "__main__":
    serve(app, host="0.0.0.0", port=1516)
