"""Асинхронный репозиторий заметок: CRUD-операции над таблицей notes."""
from datetime import datetime

import aiosqlite

from db import schema


class NoteRepository:
    """Все обращения к SQLite выполняются асинхронно через aiosqlite."""

    def __init__(self, db_path=schema.DB_NAME):
        self.db_path = db_path

    async def init_db(self):
        """Создаёт таблицу notes, если её ещё нет."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(schema.CREATE_NOTES_TABLE)
            await db.commit()

    async def list_notes(self):
        """Возвращает все записи: список кортежей (id, title, content, created_at)."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(schema.SELECT_ALL_NOTES)
            return await cursor.fetchall()
