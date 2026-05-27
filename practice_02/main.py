from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from PyQt5.QtCore import Qt  # noqa: E402
from PyQt5.QtWidgets import (  # noqa: E402
    QApplication,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from shared.email_tools import EmailConfig, SMTP_PRESETS, send_email  # noqa: E402


class AttachmentEmailWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Практическая 2 - email с вложениями")
        self.resize(720, 560)

        self.sender = QLineEdit()
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.Password)
        self.recipient = QLineEdit()
        self.subject = QLineEdit()
        self.body = QTextEdit()
        self.provider = QComboBox()
        self.provider.addItems(SMTP_PRESETS.keys())
        self.files = QListWidget()
        self.dry_run = QCheckBox("Проверочный режим")
        self.dry_run.setChecked(True)

        add_file = QPushButton("Добавить файл")
        add_file.clicked.connect(self.add_file)
        remove_file = QPushButton("Удалить выбранный файл")
        remove_file.clicked.connect(lambda: self.files.takeItem(self.files.currentRow()))
        send_button = QPushButton("Отправить")
        send_button.clicked.connect(self.send_message)

        form = QFormLayout()
        form.addRow("Почтовый сервис", self.provider)
        form.addRow("Email отправителя", self.sender)
        form.addRow("Пароль приложения", self.password)
        form.addRow("Email получателя", self.recipient)
        form.addRow("Тема", self.subject)
        form.addRow("Текст письма", self.body)

        layout = QVBoxLayout()
        layout.addLayout(form)
        layout.addWidget(add_file)
        layout.addWidget(remove_file)
        layout.addWidget(self.files)
        layout.addWidget(self.dry_run)
        layout.addWidget(send_button)

        root = QWidget()
        root.setLayout(layout)
        self.setCentralWidget(root)

    def add_file(self) -> None:
        filenames, _ = QFileDialog.getOpenFileNames(self, "Выберите вложения")
        for filename in filenames:
            if filename and not self.files.findItems(filename, Qt.MatchExactly):
                self.files.addItem(filename)

    def send_message(self) -> None:
        try:
            host, port, ssl = SMTP_PRESETS[self.provider.currentText()]
            files = [self.files.item(i).text() for i in range(self.files.count())]
            config = EmailConfig(
                self.sender.text().strip() or "student@example.com",
                self.password.text().strip(),
                host,
                port,
                ssl,
            )
            result = send_email(
                config,
                [self.recipient.text()],
                self.subject.text(),
                self.body.toPlainText(),
                files,
                self.dry_run.isChecked(),
            )
            QMessageBox.information(self, "Готово", result.message)
        except Exception as exc:
            QMessageBox.critical(self, "Ошибка", str(exc))


def main() -> None:
    app = QApplication(sys.argv)
    window = AttachmentEmailWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
