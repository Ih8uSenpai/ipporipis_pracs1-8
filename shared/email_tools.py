from __future__ import annotations

import csv
import mimetypes
import os
import smtplib
from dataclasses import dataclass
from email import encoders
from email.header import Header
from email.mime.audio import MIMEAudio
from email.mime.base import MIMEBase
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from typing import Iterable


SMTP_PRESETS = {
    "Yandex": ("smtp.yandex.ru", 465, True),
    "Mail.ru": ("smtp.mail.ru", 465, True),
    "Gmail": ("smtp.gmail.com", 465, True),
    "Custom": ("", 465, True),
}


@dataclass(frozen=True)
class EmailConfig:
    addr_from: str
    password: str
    smtp_host: str
    smtp_port: int = 465
    use_ssl: bool = True


@dataclass(frozen=True)
class SendResult:
    ok: bool
    message: str
    recipients: tuple[str, ...]


def build_message(
    addr_from: str,
    recipients: Iterable[str],
    subject: str,
    body: str,
    attachments: Iterable[str | os.PathLike[str]] = (),
) -> MIMEMultipart:
    recipient_list = [item.strip() for item in recipients if item and item.strip()]
    if not recipient_list:
        raise ValueError("Не указан получатель письма.")

    msg = MIMEMultipart()
    msg["From"] = addr_from
    msg["To"] = ", ".join(recipient_list)
    msg["Subject"] = Header(subject, "utf-8")
    msg.attach(MIMEText(body, "plain", "utf-8"))
    process_attachments(msg, attachments)
    return msg


def process_attachments(msg: MIMEMultipart, paths: Iterable[str | os.PathLike[str]]) -> None:
    for raw_path in paths:
        if not raw_path:
            continue
        path = Path(raw_path)
        if path.is_file():
            attach_file(msg, path)
        elif path.is_dir():
            for child in sorted(path.iterdir()):
                if child.is_file():
                    attach_file(msg, child)


def attach_file(msg: MIMEMultipart, filepath: Path) -> None:
    filename = filepath.name
    ctype, encoding = mimetypes.guess_type(str(filepath))
    if ctype is None or encoding is not None:
        ctype = "application/octet-stream"
    maintype, subtype = ctype.split("/", 1)

    if maintype == "text":
        payload = filepath.read_text(encoding="utf-8", errors="replace")
        part = MIMEText(payload, _subtype=subtype, _charset="utf-8")
    elif maintype == "image":
        part = MIMEImage(filepath.read_bytes(), _subtype=subtype)
    elif maintype == "audio":
        part = MIMEAudio(filepath.read_bytes(), _subtype=subtype)
    else:
        part = MIMEBase(maintype, subtype)
        part.set_payload(filepath.read_bytes())
        encoders.encode_base64(part)

    part.add_header("Content-Disposition", "attachment", filename=filename)
    msg.attach(part)


def send_email(
    config: EmailConfig,
    recipients: Iterable[str],
    subject: str,
    body: str,
    attachments: Iterable[str | os.PathLike[str]] = (),
    dry_run: bool = False,
) -> SendResult:
    recipient_list = tuple(item.strip() for item in recipients if item and item.strip())
    msg = build_message(config.addr_from, recipient_list, subject, body, attachments)

    if dry_run:
        return SendResult(
            True,
            f"Dry-run: письмо сформировано, вложений: {max(len(msg.get_payload()) - 1, 0)}.",
            recipient_list,
        )

    if not config.addr_from or not config.password:
        raise ValueError("Для реальной отправки нужны email отправителя и пароль приложения.")
    if not config.smtp_host:
        raise ValueError("Не указан SMTP-сервер.")

    smtp_class = smtplib.SMTP_SSL if config.use_ssl else smtplib.SMTP
    with smtp_class(config.smtp_host, config.smtp_port, timeout=30) as server:
        if not config.use_ssl:
            server.starttls()
        server.login(config.addr_from, config.password)
        server.sendmail(config.addr_from, list(recipient_list), msg.as_string())

    return SendResult(True, "Письмо успешно отправлено.", recipient_list)


def read_bulk_csv(path: str | os.PathLike[str]) -> list[tuple[str, list[str]]]:
    rows: list[tuple[str, list[str]]] = []
    with open(path, "r", encoding="utf-8-sig", newline="") as fp:
        reader = csv.reader(fp, delimiter=";")
        for line_no, row in enumerate(reader, start=1):
            cleaned = [cell.strip() for cell in row if cell.strip()]
            if not cleaned:
                continue
            recipient, *files = cleaned
            if "@" not in recipient:
                raise ValueError(f"Строка {line_no}: первым значением должен быть email.")
            rows.append((recipient, files))
    return rows
