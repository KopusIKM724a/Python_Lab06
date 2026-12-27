import csv
import threading
from dataclasses import dataclass
from typing import List

@dataclass
class WeatherReading:
    sensor_id: str
    timestamp: str
    temperature: float
    humidity: float
    pressure: float
    pressure_trend: float
    def is_valid(self) -> bool:
        """Перевірка фізичної коректності вимірювань."""

        if not (-60.0 <= self.temperature <= 60.0):
            return False

        if not (0.0 <= self.humidity <= 100.0):
            return False

        if not (600.0 <= self.pressure <= 850.0):
            return False

        if not (-5.0 <= self.pressure_trend <= 5.0):
            return False

        return True
class TelemetryStorage:
    """Потокобезпечне сховище погодних вимірювань."""

    def __init__(self, filename: str = "telemetry_log.csv"):
        self.filename = filename
        self.lock = threading.Lock()
        self._init_file()
    
    def _init_file(self) -> None:
        """Створює CSV-файл із заголовками, якщо він ще не існує."""

        with self.lock:
            try:
                with open(
                    self.filename,
                    mode="x",
                    newline="",
                    encoding="utf-8"
                ) as file:
                    writer = csv.writer(file)
                    writer.writerow([
                        "sensor_id",
                        "timestamp",
                        "temperature",
                        "humidity",
                        "pressure",
                        "pressure_trend"
                    ])
            except FileExistsError:
                pass
    
    def save_reading(self, reading: WeatherReading) -> bool:
        """Перевіряє та зберігає погодне вимірювання."""

        if not reading.is_valid():
            return False

        with self.lock:
            with open(
                self.filename,
                mode="a",
                newline="",
                encoding="utf-8"
            ) as file:
                writer = csv.writer(file)
                writer.writerow([
                    reading.sensor_id,
                    reading.timestamp,
                    reading.temperature,
                    reading.humidity,
                    reading.pressure,
                    reading.pressure_trend
                ])

        return True
    
    def get_latest_readings(self) -> List[WeatherReading]:
        """Повертає всі збережені вимірювання."""

        readings = []

        with self.lock:
            with open(
                self.filename,
                mode="r",
                newline="",
                encoding="utf-8"
            ) as file:
                reader = csv.DictReader(file)

                for row in reader:
                    readings.append(
                        WeatherReading(
                            sensor_id=row["sensor_id"],
                            timestamp=row["timestamp"],
                            temperature=float(row["temperature"]),
                            humidity=float(row["humidity"]),
                            pressure=float(row["pressure"]),
                            pressure_trend=float(
                                row["pressure_trend"]
                            )
                        )
                    )

        return readings



