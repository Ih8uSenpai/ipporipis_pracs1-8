from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from PyQt5.QtWidgets import (  # noqa: E402
    QApplication,
    QCheckBox,
    QFileDialog,
    QFormLayout,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from shared.email_tools import EmailConfig, SMTP_PRESETS, read_bulk_csv, send_email  # noqa: E402


class BulkEmailWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Практическая 3 - массовая рассылка")
        self.resize(740, 520)
        self.csv_path: Path | None = None

        host, port, ssl = SMTP_PRESETS["Yandex"]
        self.smtp_ssl = ssl
        self.sender = QLineEdit()
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.Password)
        self.smtp_host = QLineEdit(host)
        self.smtp_port = QLineEdit(str(port))
        self.subject = QLineEdit("Тема рассылки")
        self.body = QTextEdit()
        self.csv_label = QLineEdit()
        self.csv_label.setReadOnly(True)
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.dry_run = QCheckBox("Проверочный режим")
        self.dry_run.setChecked(True)

        choose_csv = QPushButton("Открыть CSV")
        choose_csv.clicked.connect(self.choose_csv)
        send_button = QPushButton("Запустить рассылку")
        send_button.clicked.connect(self.send_bulk)

        form = QFormLayout()
        form.addRow("Email отправителя", self.sender)
        form.addRow("Пароль приложения", self.password)
        form.addRow("SMTP сервер", self.smtp_host)
        form.addRow("SMTP порт", self.smtp_port)
        form.addRow("Тема", self.subject)
        form.addRow("Сообщение", self.body)
        form.addRow("CSV файл", self.csv_label)

        layout = QVBoxLayout()
        layout.addLayout(form)
        layout.addWidget(choose_csv)
        layout.addWidget(self.dry_run)
        layout.addWidget(send_button)
        layout.addWidget(self.log)

        root = QWidget()
        root.setLayout(layout)
        self.setCentralWidget(root)

    def choose_csv(self) -> None:
        filename, _ = QFileDialog.getOpenFileName(self, "Открыть CSV", "", "CSV (*.csv);;All files (*)")
        if filename:
            self.csv_path = Path(filename)
            self.csv_label.setText(filename)

    def send_bulk(self) -> None:
        if not self.csv_path:
            QMessageBox.warning(self, "CSV не выбран", "Выберите CSV-файл с адресатами.")
            return

        try:
            config = EmailConfig(
                self.sender.text().strip() or "student@example.com",
                self.password.text(),
                self.smtp_host.text().strip(),
                int(self.smtp_port.text()),
                self.smtp_ssl,
            )
            rows = read_bulk_csv(self.csv_path)
            log_path = Path(__file__).with_name("send.txt")
            with log_path.open("a", encoding="utf-8") as fp:
                for recipient, files in rows:
                    result = send_email(
                        config,
                        [recipient],
                        self.subject.text(),
                        self.body.toPlainText(),
                        files,
                        self.dry_run.isChecked(),
                    )
                    line = (
                        f"{datetime.now():%Y-%m-%d %H:%M:%S}; "
                        f"Email {recipient}; тема: {self.subject.text()}; "
                        f"файлов: {len(files)}; {result.message}"
                    )
                    fp.write(line + "\n")
                    self.log.append(line)
            QMessageBox.information(self, "Готово", f"Обработано адресатов: {len(rows)}")
        except Exception as exc:
            QMessageBox.critical(self, "Ошибка", str(exc))


def main() -> None:
    app = QApplication(sys.argv)
    window = BulkEmailWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
