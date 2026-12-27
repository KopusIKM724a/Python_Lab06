import argparse
import json
import random
import socket
import time

from datetime import datetime

def run_sensor(
    sensor_id: str,
    host: str,
    port: int,
    interval: float
) -> None:
    """Генерує погодні показники та передає їх TCP-серверу."""

    previous_pressure = None

    print(f"Сенсор {sensor_id} запущено.")
    print(f"Підключення до {host}:{port}")

    while True:
        try:
            with socket.socket(
                socket.AF_INET,
                socket.SOCK_STREAM
            ) as client_socket:

                # Таймаут підключення — 3 секунди
                client_socket.settimeout(3.0)
                client_socket.connect((host, port))

                print("Підключено до центрального сервера.")

                while True:
                    temperature = round(
                        random.uniform(15.0, 26.0), 2
                    )

                    humidity = round(
                        random.uniform(40.0, 85.0), 1
                    )

                    # Генерація атмосферного тиску
                    if previous_pressure is None:
                        pressure = round(
                            random.uniform(745.0, 755.0), 2
                        )
                        pressure_trend = 0.0
                    else:
                        pressure_trend = round(
                            random.uniform(-4.0, 4.0), 2
                        )

                        
                        pressure = round(
                            previous_pressure
                            + pressure_trend * interval / 3600,
                            6
                        )


                    previous_pressure = pressure

                    reading = {
                        "sensor_id": sensor_id,
                        "timestamp": datetime.now().isoformat(),
                        "temperature": temperature,
                        "humidity": humidity,
                        "pressure": pressure,
                        "pressure_trend": pressure_trend
                    }

                    # Перетворення словника на JSON
                    payload = json.dumps(
                        reading,
                        ensure_ascii=False
                    ) + "\n"

                    client_socket.sendall(
                        payload.encode("utf-8")
                    )

                    print(f"[{sensor_id}] Надіслано: {reading}")

                    time.sleep(interval)

        except (
            ConnectionRefusedError,
            ConnectionResetError,
            BrokenPipeError,
            socket.timeout,
            OSError
        ) as error:
            print(f"Помилка з'єднання: {error}")
            print("Повторне підключення через 3 секунди...")
            time.sleep(3)

        except KeyboardInterrupt:
            print(f"\nЗупинка сенсора {sensor_id}.")
            break

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Клієнтський вузол погодного сенсора"
    )

    parser.add_argument(
        "--id",
        type=str,
        default="Sensor-01",
        help="Ідентифікатор сенсора"
    )

    parser.add_argument(
        "--host",
        type=str,
        default="127.0.0.1",
        help="IP-адреса сервера"
    )

    parser.add_argument(
        "--port",
        type=int,
        default=9008,
        help="TCP-порт сервера"
    )

    parser.add_argument(
        "--interval",
        type=float,
        default=2.5,
        help="Інтервал надсилання даних у секундах"
    )

    args = parser.parse_args()

    if args.interval <= 0:
        parser.error("--interval повинен бути більше нуля")

    run_sensor(
        args.id,
        args.host,
        args.port,
        args.interval
    )
