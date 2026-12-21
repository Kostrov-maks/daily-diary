"""Главное окно ежедневника на Tkinter."""
import tkinter as tk
from tkinter import messagebox


class DiaryApp:
    """Окно ежедневника: список записей слева, редактор справа."""

    def __init__(self, root, repository, worker):
        self.root = root
        self.repository = repository
        self.worker = worker
        self.notes = []          # строки из БД в том же порядке, что и в Listbox
        self.current_id = None   # id открытой записи; None — новая, ещё не сохранённая

        root.title("Ежедневник")
        root.geometry("800x500")
        root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.build_ui()

    # ---------- построение интерфейса ----------
    def build_ui(self):
        self.listbox = tk.Listbox(self.root, width=30)
        self.listbox.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)

        right = tk.Frame(self.root)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.title_entry = tk.Entry(right, font=("Arial", 12))
        self.title_entry.pack(fill=tk.X, pady=(0, 5))

        self.text = tk.Text(right, wrap=tk.WORD)
        self.text.pack(fill=tk.BOTH, expand=True)

        buttons = tk.Frame(right)
        buttons.pack(fill=tk.X, pady=(5, 0))
        for label in ("Новая", "Сохранить", "Удалить"):
            tk.Button(buttons, text=label).pack(side=tk.LEFT, padx=2)

    # ---------- закрытие окна ----------
    def on_close(self):
        """Корректно останавливает фоновый цикл событий и закрывает окно."""
        self.worker.stop()
        self.root.destroy()
