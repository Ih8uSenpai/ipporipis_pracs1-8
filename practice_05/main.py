from __future__ import annotations

import sys

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication, QGridLayout, QLineEdit, QMainWindow, QPushButton, QVBoxLayout, QWidget

from calculator_engine import calculate


class CalculatorWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Практическая 5 - калькулятор")
        self.setFixedSize(360, 430)

        self.display = QLineEdit()
        self.display.setAlignment(Qt.AlignRight)
        self.display.setPlaceholderText("Введите выражение")

        grid = QGridLayout()
        buttons = [
            ("7", 0, 0), ("8", 0, 1), ("9", 0, 2), ("/", 0, 3),
            ("4", 1, 0), ("5", 1, 1), ("6", 1, 2), ("*", 1, 3),
            ("1", 2, 0), ("2", 2, 1), ("3", 2, 2), ("-", 2, 3),
            ("0", 3, 0), (".", 3, 1), ("(", 3, 2), (")", 3, 3),
            ("//", 4, 0), ("%", 4, 1), ("**", 4, 2), ("+", 4, 3),
        ]
        for text, row, col in buttons:
            button = QPushButton(text)
            button.clicked.connect(lambda _, value=text: self.display.insert(value))
            grid.addWidget(button, row, col)

        clear = QPushButton("C")
        clear.clicked.connect(self.display.clear)
        equals = QPushButton("=")
        equals.clicked.connect(self.evaluate)
        grid.addWidget(clear, 5, 0, 1, 2)
        grid.addWidget(equals, 5, 2, 1, 2)

        layout = QVBoxLayout()
        layout.addWidget(self.display)
        layout.addLayout(grid)
        root = QWidget()
        root.setLayout(layout)
        self.setCentralWidget(root)

    def evaluate(self) -> None:
        try:
            self.display.setText(str(calculate(self.display.text())))
        except Exception as exc:
            self.display.setText(f"Ошибка: {exc}")


def main() -> None:
    app = QApplication(sys.argv)
    window = CalculatorWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
