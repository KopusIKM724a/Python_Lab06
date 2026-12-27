from models import WeatherReading, TelemetryStorage

storage = TelemetryStorage("test_telemetry.csv")

valid_reading = WeatherReading(
    sensor_id="Sensor-01",
    timestamp="2026-12-26T19:00",
    temperature=20.5,
    humidity=65.0,
    pressure=750.0,
    pressure_trend=2.5
)

invalid_reading = WeatherReading(
    sensor_id="Sensor-02",
    timestamp="2026-12-26T19:05",
    temperature=21.0,
    humidity=70.0,
    pressure=755.0,
    pressure_trend=7.0
)

print("Коректні дані:", storage.save_reading(valid_reading))
print("Некоректні дані:", storage.save_reading(invalid_reading))

readings = storage.get_latest_readings()

print("Кількість записів:", len(readings))

for reading in readings:
    print(reading)
