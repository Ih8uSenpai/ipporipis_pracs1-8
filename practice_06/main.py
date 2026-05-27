from __future__ import annotations

import sys
from pathlib import Path

from PyQt5.QtGui import QColor, QFont
from PyQt5.QtWidgets import (
    QAction,
    QApplication,
    QColorDialog,
    QFileDialog,
    QFontComboBox,
    QMainWindow,
    QMessageBox,
    QSpinBox,
    QTextEdit,
    QToolBar,
)


class TextEditor(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Практическая 6 - текстовый редактор")
        self.resize(820, 600)
        self.current_path: Path | None = None
        self.editor = QTextEdit()
        self.setCentralWidget(self.editor)
        self._build_toolbar()

    def _build_toolbar(self) -> None:
        toolbar = QToolBar("Панель редактора")
        self.addToolBar(toolbar)

        open_action = QAction("Открыть", self)
        open_action.triggered.connect(self.open_file)
        save_action = QAction("Сохранить", self)
        save_action.triggered.connect(self.save_file)
        bold_action = QAction("Ж", self)
        bold_action.setCheckable(True)
        bold_action.triggered.connect(lambda checked: self.editor.setFontWeight(QFont.Bold if checked else QFont.Normal))
        italic_action = QAction("К", self)
        italic_action.setCheckable(True)
        italic_action.triggered.connect(self.editor.setFontItalic)
        underline_action = QAction("Ч", self)
        underline_action.setCheckable(True)
        underline_action.triggered.connect(self.editor.setFontUnderline)
        color_action = QAction("Цвет", self)
        color_action.triggered.connect(self.pick_color)

        font_box = QFontComboBox()
        font_box.currentFontChanged.connect(self.editor.setCurrentFont)
        size_box = QSpinBox()
        size_box.setRange(8, 72)
        size_box.setValue(12)
        size_box.valueChanged.connect(lambda size: self.editor.setFontPointSize(float(size)))

        for action in (open_action, save_action, bold_action, italic_action, underline_action, color_action):
            toolbar.addAction(action)
        toolbar.addWidget(font_box)
        toolbar.addWidget(size_box)

    def open_file(self) -> None:
        filename, _ = QFileDialog.getOpenFileName(self, "Открыть файл", "", "Text/HTML (*.txt *.html);;All files (*)")
        if not filename:
            return
        self.current_path = Path(filename)
        text = self.current_path.read_text(encoding="utf-8", errors="replace")
        if self.current_path.suffix.lower() in {".html", ".htm"}:
            self.editor.setHtml(text)
        else:
            self.editor.setPlainText(text)

    def save_file(self) -> None:
        filename, _ = QFileDialog.getSaveFileName(self, "Сохранить файл", "", "HTML (*.html);;Text (*.txt)")
        if not filename:
            return
        self.current_path = Path(filename)
        if self.current_path.suffix.lower() in {".html", ".htm"}:
            self.current_path.write_text(self.editor.toHtml(), encoding="utf-8")
        else:
            self.current_path.write_text(self.editor.toPlainText(), encoding="utf-8")
        QMessageBox.information(self, "Сохранено", str(self.current_path))

    def pick_color(self) -> None:
        color = QColorDialog.getColor(QColor("black"), self, "Цвет текста")
        if color.isValid():
            self.editor.setTextColor(color)


def main() -> None:
    app = QApplication(sys.argv)
    window = TextEditor()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
