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

SELECT_ALL_NOTES = "SELECT id, title, content, created_at FROM notes ORDER BY id DESC"
INSERT_NOTE = "INSERT INTO notes (title, content, created_at) VALUES (?, ?, ?)"
UPDATE_NOTE = "UPDATE notes SET title = ?, content = ? WHERE id = ?"
DELETE_NOTE = "DELETE FROM notes WHERE id = ?"
