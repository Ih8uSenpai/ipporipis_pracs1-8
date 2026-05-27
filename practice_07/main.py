from __future__ import annotations

import re
import sqlite3
import sys
from pathlib import Path

from PyQt5.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


IDENTIFIER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def quote_identifier(name: str) -> str:
    if not IDENTIFIER_RE.fullmatch(name):
        raise ValueError("Имя таблицы должно содержать латинские буквы, цифры и _, начинаться с буквы или _.")
    return f'"{name}"'


class DatabaseWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Практическая 7 - работа с БД")
        self.resize(1180, 760)

        self.db_path = Path(__file__).with_name("practice.db")
        self.connection = sqlite3.connect(self.db_path)

        self.path_edit = QLineEdit(str(self.db_path))
        self.table_combo = QComboBox()
        self.action_combo = QComboBox()
        self.action_combo.addItems(["Показать данные", "Показать структуру", "Добавить демо-запись", "Удалить таблицу"])
        self.result_table = QTableWidget()
        self.status_label = QLabel("Готово")

        self.table_name_input = QLineEdit("courses")
        self.columns_editor = QTextEdit(
            "id INTEGER PRIMARY KEY AUTOINCREMENT,\n"
            "title TEXT NOT NULL,\n"
            "hours INTEGER NOT NULL DEFAULT 72,\n"
            "created_at TEXT DEFAULT CURRENT_TIMESTAMP"
        )

        self.sql_editor = QTextEdit(
            "SELECT name, sql\n"
            "FROM sqlite_master\n"
            "WHERE type = 'table'\n"
            "ORDER BY name;"
        )
        self.sql_history = QTextEdit()
        self.sql_history.setReadOnly(True)

        self.setCentralWidget(self.build_ui())
        self.create_sample_table()

    def build_ui(self) -> QWidget:
        open_db = QPushButton("Открыть/создать БД")
        open_db.clicked.connect(self.open_database)
        refresh = QPushButton("Обновить таблицы")
        refresh.clicked.connect(self.refresh_tables)

        top = QHBoxLayout()
        top.addWidget(QLabel("База данных:"))
        top.addWidget(self.path_edit, 1)
        top.addWidget(open_db)
        top.addWidget(refresh)

        table_actions = QGroupBox("Таблицы")
        action_button = QPushButton("Выполнить")
        action_button.clicked.connect(self.execute_selected_action)
        sample_button = QPushButton("Создать демо-таблицу")
        sample_button.clicked.connect(self.create_sample_table)

        table_layout = QHBoxLayout()
        table_layout.addWidget(QLabel("Таблица:"))
        table_layout.addWidget(self.table_combo, 1)
        table_layout.addWidget(QLabel("Действие:"))
        table_layout.addWidget(self.action_combo)
        table_layout.addWidget(action_button)
        table_layout.addWidget(sample_button)
        table_actions.setLayout(table_layout)

        tabs = QTabWidget()
        tabs.addTab(self.build_schema_tab(), "Создание таблицы")
        tabs.addTab(self.build_sql_tab(), "SQL-команды")

        splitter = QSplitter()
        left = QWidget()
        left_layout = QVBoxLayout()
        left_layout.addWidget(table_actions)
        left_layout.addWidget(tabs, 1)
        left.setLayout(left_layout)
        splitter.addWidget(left)
        splitter.addWidget(self.result_table)
        splitter.setSizes([460, 720])

        layout = QVBoxLayout()
        layout.addLayout(top)
        layout.addWidget(splitter, 1)
        layout.addWidget(self.status_label)

        root = QWidget()
        root.setLayout(layout)
        return root

    def build_schema_tab(self) -> QWidget:
        create_button = QPushButton("Создать таблицу")
        create_button.clicked.connect(self.create_custom_table)
        template_button = QPushButton("Шаблон полей")
        template_button.clicked.connect(self.fill_columns_template)

        form = QFormLayout()
        form.addRow("Имя таблицы", self.table_name_input)
        form.addRow("Поля SQL", self.columns_editor)

        layout = QVBoxLayout()
        layout.addLayout(form)
        layout.addWidget(template_button)
        layout.addWidget(create_button)
        layout.addWidget(QLabel("Пример поля: name TEXT NOT NULL, score INTEGER DEFAULT 0"))

        tab = QWidget()
        tab.setLayout(layout)
        return tab

    def build_sql_tab(self) -> QWidget:
        run_button = QPushButton("Выполнить команду")
        run_button.clicked.connect(self.execute_sql)
        clear_button = QPushButton("Очистить")
        clear_button.clicked.connect(self.sql_editor.clear)

        templates = QComboBox()
        templates.addItems(
            [
                "Шаблон: SELECT",
                "Шаблон: INSERT students",
                "Шаблон: UPDATE students",
                "Шаблон: DELETE students",
                "Шаблон: CREATE TABLE",
            ]
        )
        templates.currentTextChanged.connect(self.apply_sql_template)

        buttons = QHBoxLayout()
        buttons.addWidget(templates)
        buttons.addWidget(run_button)
        buttons.addWidget(clear_button)

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Можно выполнять SELECT, INSERT, UPDATE, DELETE, CREATE, DROP и несколько команд через ;"))
        layout.addWidget(self.sql_editor, 2)
        layout.addLayout(buttons)
        layout.addWidget(QLabel("История выполнения"))
        layout.addWidget(self.sql_history, 1)

        tab = QWidget()
        tab.setLayout(layout)
        return tab

    def open_database(self) -> None:
        filename, _ = QFileDialog.getSaveFileName(self, "Открыть или создать SQLite БД", str(self.db_path), "SQLite (*.db)")
        if not filename:
            return
        self.connection.close()
        self.db_path = Path(filename)
        self.connection = sqlite3.connect(self.db_path)
        self.path_edit.setText(str(self.db_path))
        self.refresh_tables()
        self.status("База данных открыта.")

    def refresh_tables(self) -> None:
        rows = self.connection.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
        current = self.table_combo.currentText()
        self.table_combo.clear()
        self.table_combo.addItems([row[0] for row in rows])
        if current:
            index = self.table_combo.findText(current)
            if index >= 0:
                self.table_combo.setCurrentIndex(index)

    def create_sample_table(self) -> None:
        self.connection.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                group_name TEXT NOT NULL,
                score INTEGER NOT NULL CHECK(score BETWEEN 0 AND 100)
            )
            """
        )
        if self.connection.execute("SELECT COUNT(*) FROM students").fetchone()[0] == 0:
            self.connection.executemany(
                "INSERT INTO students(name, group_name, score) VALUES (?, ?, ?)",
                [("Иван Петров", "ИКБО-01", 95), ("Анна Соколова", "ИКБО-01", 100)],
            )
        self.connection.commit()
        self.refresh_tables()
        self.show_table("students")
        self.status("Демо-таблица students готова.")

    def create_custom_table(self) -> None:
        table_name = self.table_name_input.text().strip()
        columns_sql = self.columns_editor.toPlainText().strip().rstrip(";")
        if not columns_sql:
            QMessageBox.warning(self, "Нет полей", "Укажите список полей для CREATE TABLE.")
            return
        try:
            table_sql = quote_identifier(table_name)
            self.connection.execute(f"CREATE TABLE IF NOT EXISTS {table_sql} ({columns_sql})")
            self.connection.commit()
            self.refresh_tables()
            self.show_schema(table_name)
            self.status(f"Таблица {table_name} создана или уже существовала.")
        except (sqlite3.Error, ValueError) as exc:
            QMessageBox.critical(self, "Ошибка создания таблицы", str(exc))

    def fill_columns_template(self) -> None:
        self.columns_editor.setPlainText(
            "id INTEGER PRIMARY KEY AUTOINCREMENT,\n"
            "name TEXT NOT NULL,\n"
            "description TEXT,\n"
            "amount REAL DEFAULT 0,\n"
            "created_at TEXT DEFAULT CURRENT_TIMESTAMP"
        )

    def execute_selected_action(self) -> None:
        table = self.table_combo.currentText()
        if not table:
            QMessageBox.warning(self, "Нет таблицы", "Сначала обновите список таблиц.")
            return

        action = self.action_combo.currentText()
        try:
            if action == "Показать данные":
                self.show_table(table)
            elif action == "Показать структуру":
                self.show_schema(table)
            elif action == "Добавить демо-запись":
                self.add_demo_row(table)
            elif action == "Удалить таблицу":
                self.drop_table(table)
        except (sqlite3.Error, ValueError) as exc:
            QMessageBox.critical(self, "Ошибка БД", str(exc))

    def add_demo_row(self, table: str) -> None:
        if table != "students":
            QMessageBox.information(self, "Демо-запись", "Автоматическая демо-вставка доступна для таблицы students.")
            return
        self.connection.execute(
            "INSERT INTO students(name, group_name, score) VALUES (?, ?, ?)",
            ("Новый студент", "ИКБО-02", 88),
        )
        self.connection.commit()
        self.show_table(table)
        self.status("Демо-запись добавлена.")

    def drop_table(self, table: str) -> None:
        if QMessageBox.question(self, "Удалить", f"Удалить таблицу {table}?") != QMessageBox.Yes:
            return
        self.connection.execute(f"DROP TABLE {quote_identifier(table)}")
        self.connection.commit()
        self.refresh_tables()
        self.result_table.clear()
        self.result_table.setRowCount(0)
        self.result_table.setColumnCount(0)
        self.status(f"Таблица {table} удалена.")

    def execute_sql(self) -> None:
        sql = self.sql_editor.toPlainText().strip()
        if not sql:
            return

        try:
            statements = [item.strip() for item in sql.split(";") if item.strip()]
            if len(statements) == 1 and statements[0].lower().startswith(("select", "pragma", "with")):
                cursor = self.connection.execute(statements[0])
                self.render_rows(cursor.description, cursor.fetchall())
                self.log_sql(sql, f"получено строк: {self.result_table.rowCount()}")
            else:
                self.connection.executescript(sql)
                self.connection.commit()
                self.refresh_tables()
                self.log_sql(sql, "команда выполнена")
                self.status("SQL-команда выполнена.")
        except sqlite3.Error as exc:
            self.log_sql(sql, f"ошибка: {exc}")
            QMessageBox.critical(self, "SQL ошибка", str(exc))

    def apply_sql_template(self, value: str) -> None:
        templates = {
            "Шаблон: SELECT": "SELECT * FROM students;",
            "Шаблон: INSERT students": "INSERT INTO students(name, group_name, score)\nVALUES ('Тестовый студент', 'ИКБО-03', 91);",
            "Шаблон: UPDATE students": "UPDATE students\nSET score = 100\nWHERE name = 'Тестовый студент';",
            "Шаблон: DELETE students": "DELETE FROM students\nWHERE name = 'Тестовый студент';",
            "Шаблон: CREATE TABLE": (
                "CREATE TABLE IF NOT EXISTS books (\n"
                "    id INTEGER PRIMARY KEY AUTOINCREMENT,\n"
                "    title TEXT NOT NULL,\n"
                "    author TEXT,\n"
                "    year INTEGER\n"
                ");"
            ),
        }
        if value in templates:
            self.sql_editor.setPlainText(templates[value])

    def show_table(self, table: str) -> None:
        cursor = self.connection.execute(f"SELECT * FROM {quote_identifier(table)}")
        self.render_rows(cursor.description, cursor.fetchall())
        self.status(f"Показана таблица {table}.")

    def show_schema(self, table: str) -> None:
        cursor = self.connection.execute(f"PRAGMA table_info({quote_identifier(table)})")
        self.render_rows(cursor.description, cursor.fetchall())
        self.status(f"Показана структура таблицы {table}.")

    def render_rows(self, description, rows) -> None:
        headers = [col[0] for col in description]
        self.result_table.setColumnCount(len(headers))
        self.result_table.setRowCount(len(rows))
        self.result_table.setHorizontalHeaderLabels(headers)
        for row_index, row in enumerate(rows):
            for col_index, value in enumerate(row):
                self.result_table.setItem(row_index, col_index, QTableWidgetItem("" if value is None else str(value)))
        self.result_table.resizeColumnsToContents()

    def log_sql(self, sql: str, result: str) -> None:
        compact_sql = " ".join(sql.split())
        self.sql_history.append(f"> {compact_sql}\n{result}\n")

    def status(self, text: str) -> None:
        self.status_label.setText(text)


def main() -> None:
    app = QApplication(sys.argv)
    window = DatabaseWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
