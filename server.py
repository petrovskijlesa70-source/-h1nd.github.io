import http.server
import socketserver
import json
import os
import time
from datetime import datetime

# Настройки сервера
PORT = 5000
DATA_FILE = 'emails.json'


class MyHandler(http.server.BaseHTTPRequestHandler):
    def _set_headers(self, status_code=200):
        """Установка заголовков ответа, включая CORS для работы с фронтендом"""
        self.send_response(status_code)
        self.send_header('Content-type', 'application/json')
        # Разрешаем запросы с любого источника (необходимо для локальной разработки)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def do_OPTIONS(self):
        """Обработка предварительных запросов браузера (CORS preflight)"""
        self._set_headers(200)

    def do_GET(self):
        """Обработка GET-запросов (получение списка почт)"""
        if self.path == '/api/get-emails':
            self._set_headers(200)
            emails = self.load_data()
            self.wfile.write(json.dumps(emails).encode('utf-8'))
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({"error": "Not Found"}).encode('utf-8'))

    def do_POST(self):
        """Обработка POST-запросов (сохранение новой почты)"""
        if self.path == '/api/save-email':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)

            try:
                data = json.loads(post_data.decode('utf-8'))
                email = data.get('email')

                if not email:
                    self._set_headers(400)
                    self.wfile.write(json.dumps({"error": "Email is required"}).encode('utf-8'))
                    return

                # Имитация задержки обработки (2 секунды)
                time.sleep(2)

                # Загружаем текущие данные, добавляем новую запись и сохраняем
                emails = self.load_data()
                new_entry = {
                    "email": email,
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                emails.append(new_entry)
                self.save_data(emails)

                # Ответ с поздравлением
                response_data = {
                    "status": "success",
                    "message": "Поздравляем с Рождеством и Новым Годом! Ваш подарок уже готовится к отправке! ✨"
                }

                self._set_headers(200)
                self.wfile.write(json.dumps(response_data, ensure_ascii=False).encode('utf-8'))
            except Exception as e:
                self._set_headers(500)
                self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))

    def load_data(self):
        """Загрузка данных из локального JSON-файла"""
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []

    def save_data(self, data):
        """Сохранение данных в локальный JSON-файл"""
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)


if __name__ == '__main__':
    # allow_reuse_address позволяет быстро перезапускать сервер без ожидания освобождения порта
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("", PORT), MyHandler) as httpd:
        print(f"Сервер запущен по адресу http://127.0.0.1:{PORT}")
        print("Данные сохраняются в emails.json. Чтобы очистить их, удалите этот файл вручную.")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nСервер остановлен.")