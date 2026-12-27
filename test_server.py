import json
import socket
from datetime import datetime

HOST = "127.0.0.1"
PORT = 9008

# Некоректна барометрична тенденція
invalid_reading = {
    "sensor_id": "Test-Invalid",
    "timestamp": datetime.now().isoformat(),
    "temperature": 22.0,
    "humidity": 60.0,
    "pressure": 750.0,
    "pressure_trend": 7.0
}

with socket.create_connection((HOST, PORT), timeout=3) as client:

    # Тест 1. Некоректне значення
    payload = json.dumps(invalid_reading) + "\n"
    client.sendall(payload.encode("utf-8"))

    print("ТЕСТ 1: Надіслано pressure_trend = 7.0")

    # Тест 2. Пошкоджений JSON
    broken_json = '{"sensor_id": "Test-Broken", "pressure":\n'
    client.sendall(broken_json.encode("utf-8"))

    print("ТЕСТ 2: Надіслано пошкоджений JSON")

print("Тестові повідомлення відправлено.")
