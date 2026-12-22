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
        # Сначала создаём таблицу, затем загружаем список записей
        self.run_async(self.repository.init_db(), lambda _: self.refresh_list())

    # ---------- построение интерфейса ----------
    def build_ui(self):
        self.listbox = tk.Listbox(self.root, width=30)
        self.listbox.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        self.listbox.bind("<<ListboxSelect>>", self.on_select)

        right = tk.Frame(self.root)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.title_entry = tk.Entry(right, font=("Arial", 12))
        self.title_entry.pack(fill=tk.X, pady=(0, 5))

        self.text = tk.Text(right, wrap=tk.WORD)
        self.text.pack(fill=tk.BOTH, expand=True)

        buttons = tk.Frame(right)
        buttons.pack(fill=tk.X, pady=(5, 0))
        for label, command in (
            ("Новая", self.new_note),
            ("Сохранить", self.save_note),
            ("Удалить", self.delete_note),
        ):
            tk.Button(buttons, text=label, command=command).pack(side=tk.LEFT, padx=2)

    # ---------- связка с async-слоем ----------
    def run_async(self, coro, callback=None):
        """Запускает корутину в фоновом цикле; результат передаёт в главный поток."""
        future = self.worker.submit(coro)
        future.add_done_callback(lambda fut: self._on_done(fut, callback))

    def _on_done(self, future, callback):
        """Вызывается в фоновом потоке, когда корутина завершилась."""
        try:
            result = future.result()
        except Exception as err:  # ошибку БД показываем пользователю
            self.root.after(0, messagebox.showerror, "Ошибка", str(err))
            return
        if callback is not None:
            # root.after планирует вызов callback в главном потоке Tkinter
            self.root.after(0, callback, result)

    # ---------- список записей ----------
    def refresh_list(self, select_id=None):
        """Асинхронно перечитывает записи из БД и обновляет Listbox."""
        self.run_async(
            self.repository.list_notes(),
            lambda rows: self.fill_list(rows, select_id),
        )

    def fill_list(self, rows, select_id=None):
        self.notes = rows
        self.listbox.delete(0, tk.END)
        for note_id, title, _, created_at in rows:
            self.listbox.insert(tk.END, f"{title or 'Без названия'}  ({created_at})")
            if note_id == select_id:
                self.listbox.selection_set(tk.END)

    def on_select(self, _event):
        """Клик по записи в Listbox: загружает её в редактор справа."""
        selection = self.listbox.curselection()
        if not selection:
            return
        note_id, title, content, _ = self.notes[selection[0]]
        self.current_id = note_id
        self.set_editor(title, content)

    def set_editor(self, title, content):
        self.title_entry.delete(0, tk.END)
        self.title_entry.insert(0, title or "")
        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", content or "")

    # ---------- кнопки ----------
    def new_note(self):
        """Очищает редактор для новой записи."""
        self.current_id = None
        self.listbox.selection_clear(0, tk.END)
        self.set_editor("", "")

    def save_note(self):
        """Сохраняет новую запись или обновляет открытую."""
        title = self.title_entry.get().strip()
        content = self.text.get("1.0", tk.END).rstrip("\n")
        if self.current_id is None:
            self.run_async(self.repository.create_note(title, content), self.after_save)
        else:
            note_id = self.current_id
            self.run_async(
                self.repository.update_note(note_id, title, content),
                lambda _: self.refresh_list(note_id),
            )

    def after_save(self, new_id):
        self.current_id = new_id
        self.refresh_list(new_id)

    def delete_note(self):
        """Удаляет открытую запись."""
        if self.current_id is not None:
            self.run_async(self.repository.delete_note(self.current_id), self.after_delete)

    def after_delete(self, _):
        self.new_note()
        self.refresh_list()

    # ---------- закрытие окна ----------
    def on_close(self):
        """Корректно останавливает фоновый цикл событий и закрывает окно."""
        self.worker.stop()
        self.root.destroy()
