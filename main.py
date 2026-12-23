"""Точка входа ежедневника: связывает базу данных, async-слой и интерфейс."""
import tkinter as tk

from async_layer import AsyncWorker
from db import NoteRepository
from ui import DiaryApp


def main():
    repository = NoteRepository()   # работа с SQLite через aiosqlite
    worker = AsyncWorker()          # фоновый поток с event loop asyncio
    root = tk.Tk()
    DiaryApp(root, repository, worker)
    root.mainloop()


if __name__ == "__main__":
    main()
