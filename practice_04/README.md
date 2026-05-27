# Практическая работа 4

Веб-сервис Flask/Waitress для отправки email-сообщений через POST-запрос.

## Запуск

```powershell
pip install -r ..\requirements.txt
python app.py
```

Откройте `http://127.0.0.1:1516/`.

## POST API

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:1516/ -ContentType "application/json" -Body '{"addr_to":"student@example.com","subject":"Test","text":"Hello","dry_run":true}'
```

Параметры: `addr_from`, `password`, `addr_to`, `subject`, `text`, `smtp_host`, `smtp_port`, `dry_run`.
