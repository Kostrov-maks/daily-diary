"""Фоновый поток с asyncio event loop."""
import asyncio
import threading


class AsyncWorker:
    """Выполняет асинхронные корутины в отдельном потоке, не блокируя Tkinter.

    Tkinter работает в главном потоке в своём цикле mainloop(). Если выполнять
    там await, окно «зависнет». Поэтому event loop asyncio крутится в фоновом
    потоке, а задачи передаются в него из главного потока.
    """

    def __init__(self):
        self.loop = asyncio.new_event_loop()
        self.thread = threading.Thread(
            target=self._run_loop, name="AsyncWorker", daemon=True
        )
        self.thread.start()

    def _run_loop(self):
        """Точка входа фонового потока: крутит цикл событий до вызова stop()."""
        asyncio.set_event_loop(self.loop)
        self.loop.run_forever()

    def submit(self, coro):
        """Передаёт корутину в фоновый цикл и возвращает concurrent.futures.Future."""
        return asyncio.run_coroutine_threadsafe(coro, self.loop)

    def stop(self):
        """Корректно останавливает цикл событий и дожидается завершения потока."""
        if self.loop.is_closed():
            return
        self.loop.call_soon_threadsafe(self.loop.stop)
        self.thread.join()
        self.loop.close()
