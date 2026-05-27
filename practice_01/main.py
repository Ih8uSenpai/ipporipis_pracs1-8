from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from PyQt5.QtWidgets import (  # noqa: E402
    QApplication,
    QCheckBox,
    QFormLayout,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from shared.email_tools import EmailConfig, SMTP_PRESETS, send_email  # noqa: E402


class EmailWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Практическая 1 - отправка email")
        self.resize(620, 480)

        host, port, ssl = SMTP_PRESETS["Yandex"]
        self.sender = QLineEdit()
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.Password)
        self.recipient = QLineEdit()
        self.subject = QLineEdit()
        self.smtp_host = QLineEdit(host)
        self.smtp_port = QLineEdit(str(port))
        self.body = QTextEdit()
        self.dry_run = QCheckBox("Проверочный режим без реальной отправки")
        self.dry_run.setChecked(True)

        send_button = QPushButton("Отправить")
        send_button.clicked.connect(self.send_message)

        form = QFormLayout()
        form.addRow("Email отправителя", self.sender)
        form.addRow("Пароль приложения", self.password)
        form.addRow("Email получателя", self.recipient)
        form.addRow("Тема", self.subject)
        form.addRow("SMTP сервер", self.smtp_host)
        form.addRow("SMTP порт", self.smtp_port)
        form.addRow("Текст письма", self.body)

        layout = QVBoxLayout()
        layout.addLayout(form)
        layout.addWidget(self.dry_run)
        layout.addWidget(send_button)

        root = QWidget()
        root.setLayout(layout)
        self.setCentralWidget(root)
        self._smtp_ssl = ssl

    def send_message(self) -> None:
        try:
            config = EmailConfig(
                self.sender.text().strip() or "student@example.com",
                self.password.text(),
                self.smtp_host.text().strip(),
                int(self.smtp_port.text()),
                self._smtp_ssl,
            )
            result = send_email(
                config,
                [self.recipient.text()],
                self.subject.text(),
                self.body.toPlainText(),
                dry_run=self.dry_run.isChecked(),
            )
            QMessageBox.information(self, "Готово", result.message)
        except Exception as exc:
            QMessageBox.critical(self, "Ошибка", str(exc))


def main() -> None:
    app = QApplication(sys.argv)
    window = EmailWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
