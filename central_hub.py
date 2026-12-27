import socket
import threading
import json
import time
import requests


from models import WeatherReading, TelemetryStorage

HOST = "127.0.0.1"
PORT = 9008
TIMEOUT = 3.0

# Географічні координати Полтави
CITY_LAT = 49.5883
CITY_LON = 34.5514


storage = TelemetryStorage("telemetry_log.csv")

def fetch_open_meteo_weather(lat: float, lon: float) -> dict | None:
    """Отримує поточні погодні показники через Open-Meteo API."""

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": lat,
        "longitude": lon,
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "surface_pressure"
        ),
        "timezone": "Europe/Kyiv"
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=5
        )

        response.raise_for_status()
        data = response.json()

        current = data["current"]

        # Переведення hPa у мм рт. ст.
        pressure_hpa = float(current["surface_pressure"])
        pressure_mmhg = round(
            pressure_hpa * 0.750062,
            2
        )

        return {
            "temperature": current["temperature_2m"],
            "humidity": current["relative_humidity_2m"],
            "pressure": pressure_mmhg,
            "time": current["time"]
        }

    except (
        requests.RequestException,
        KeyError,
        ValueError,
        TypeError
    ) as error:
        print(f"[API ERROR] {error}")
        return None

def compare_pressure() -> None:
    """Порівнює локальний тиск із даними Open-Meteo."""

    api_data = fetch_open_meteo_weather(
        CITY_LAT,
        CITY_LON
    )

    if api_data is None:
        return

    readings = storage.get_latest_readings()

    if not readings:
        print("[INFO] Дані сенсорів ще не отримані.")
        return

    # Останнє вимірювання для кожного сенсора
    latest = {}

    for reading in readings:
        previous = latest.get(reading.sensor_id)

        if (
            previous is None
            or reading.timestamp > previous.timestamp
        ):
            latest[reading.sensor_id] = reading

    api_pressure = api_data["pressure"]

    print("\n" + "=" * 55)
    print("ПОРІВНЯННЯ АТМОСФЕРНОГО ТИСКУ")
    print(f"Місто: Полтава")
    print(f"Час Open-Meteo: {api_data['time']}")
    print(f"Open-Meteo: {api_pressure:.2f} мм рт. ст.")

    for sensor_id, reading in latest.items():
        difference = reading.pressure - api_pressure

        print(
            f"{sensor_id}: "
            f"{reading.pressure:.2f} мм рт. ст. | "
            f"Різниця: {difference:+.2f}"
        )

    print("=" * 55 + "\n")

def periodic_comparison_task() -> None:
    """Періодично порівнює дані сенсорів із Open-Meteo."""

    while True:
        time.sleep(15)
        compare_pressure()



def handle_client(
    client_socket: socket.socket,
    address: tuple
) -> None:
    """Обробляє підключення окремого сенсора."""

    print(f"[+] Нове підключення: {address}")

    buffer = b""

    with client_socket:
        client_socket.settimeout(TIMEOUT)

        while True:
            try:
                data = client_socket.recv(1024)

                if not data:
                    break

                buffer += data

                while b"\n" in buffer:
                    line, buffer = buffer.split(b"\n", 1)

                    if not line.strip():
                        continue

                    try:
                        raw_json = json.loads(
                            line.decode("utf-8")
                        )

                        reading = WeatherReading(**raw_json)

                        if storage.save_reading(reading):
                            print(
                                f"[OK] {reading.sensor_id}: "
                                f"T={reading.temperature} °C, "
                                f"H={reading.humidity} %, "
                                f"P={reading.pressure} мм рт. ст., "
                                f"Trend={reading.pressure_trend}"
                            )
                        else:
                            print(
                                f"[INVALID] Некоректні дані "
                                f"від {reading.sensor_id}"
                            )

                    except (ValueError, TypeError) as error:
                        print(f"[ERROR] Некоректне повідомлення: {error}")

            except socket.timeout:
                continue

            except OSError as error:
                print(f"[ERROR] Помилка з'єднання: {error}")
                break

    print(f"[-] Клієнт відключився: {address}")

def start_server() -> None:
    """Запускає центральний TCP-сервер."""

    api_thread = threading.Thread(
        target=periodic_comparison_task,
        daemon=True
    )

    api_thread.start()


    with socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    ) as server_socket:

        server_socket.setsockopt(
            socket.SOL_SOCKET,
            socket.SO_REUSEADDR,
            1
        )

        server_socket.bind((HOST, PORT))
        server_socket.listen(5)

        print("=" * 50)
        print("Центральний сервер погодних сенсорів")
        print(f"Сервер слухає {HOST}:{PORT}")
        print("Очікування підключень...")
        print("=" * 50)

        try:
            while True:
                client_socket, address = server_socket.accept()

                client_thread = threading.Thread(
                    target=handle_client,
                    args=(client_socket, address),
                    daemon=True
                )

                client_thread.start()

        except KeyboardInterrupt:
            print("\nСервер зупинено.")

if __name__ == "__main__":
    start_server()
