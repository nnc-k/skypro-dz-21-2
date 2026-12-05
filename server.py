import http.server
import socketserver
import urllib.parse
from typing import Any

PORT = 8000


class MyRequestHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        """Обрабатывает GET-запросы. Возвращает страницу контактов."""
        try:
            # Чтение файла происходит с помощью контекстного менеджера
            with open("templates/contacts.html", "r", encoding="utf-8") as file:
                content = file.read()

            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(content.encode("utf-8"))
        except FileNotFoundError:
            # Отдаем 404 страницу, если файла нет
            with open("templates/404.html", "r", encoding="utf-8") as file:
                content = file.read()
            self.send_response(404)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(content.encode("utf-8"))

    def do_POST(self) -> None:
        """Принимает POST-запрос и выводит данные в консоль."""
        content_length = int(self.headers.get("Content-Length", 0))
        post_data = self.rfile.read(content_length).decode("utf-8")

        # Печатаем сырые данные в консоль
        print("\n--- Получены POST-данные ---")
        print(post_data)

        # Распарсим данные для красивого вывода (необязательно, но полезно)
        parsed_data: dict[str, list[str]] = urllib.parse.parse_qs(post_data)
        print("Разобранные данные:")
        for key, value in parsed_data.items():
            print(f"{key}: {value[0]}")
        print("----------------------------\n")

        # Отправляем ответ клиенту, чтобы страница не зависала
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        response = "<h1>Данные успешно отправлены!</h1><a href='/'>Вернуться назад</a>"
        self.wfile.write(response.encode("utf-8"))

    def log_message(self, format: str, *args: Any) -> None:
        # Отключаем стандартное логирование каждого запроса, чтобы не засорять консоль
        pass


if __name__ == "__main__":
    # Разрешаем переиспользование адреса, чтобы не было ошибки при перезапуске
    socketserver.TCPServer.allow_reuse_address = True

    with socketserver.TCPServer(("", PORT), MyRequestHandler) as httpd:
        print(f"Сервер запущен на порту {PORT}...")
        print(f"Открой в браузере: http://localhost:{PORT}")
        print("Для остановки нажми Ctrl+C")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nСервер остановлен.")
