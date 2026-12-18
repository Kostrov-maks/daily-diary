"""Константы и SQL-схема базы данных ежедневника."""

# Имя файла базы данных (создаётся автоматически при первом запуске)
DB_NAME = "diary.db"

# Точная схема таблицы notes
CREATE_NOTES_TABLE = """
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY,
    title TEXT,
    content TEXT,
    created_at TEXT
)
"""
