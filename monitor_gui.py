import tkinter as tk
from tkinter import ttk
import csv
from pathlib import Path


class WeatherMonitorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Монітор погодних сенсорів — ЛР №6")
        self.root.geometry("850x450")
        self.root.minsize(750, 400)

        self.create_widgets()
        self.update_data()

    def create_widgets(self):
        title = ttk.Label(
            self.root,
            text="Монітор погодних сенсорів",
            font=("Arial", 16, "bold")
        )
        title.pack(pady=15)

        columns = (
            "sensor_id",
            "timestamp",
            "temperature",
            "humidity",
            "pressure",
            "pressure_trend"
        )

        self.tree = ttk.Treeview(
            self.root,
            columns=columns,
            show="headings",
            height=10
        )

        headings = {
            "sensor_id": "Сенсор",
            "timestamp": "Час",
            "temperature": "Темп., °C",
            "humidity": "Вологість, %",
            "pressure": "Тиск, мм рт. ст.",
            "pressure_trend": "Тенденція, мм/год"
        }

        for column, heading in headings.items():
            self.tree.heading(column, text=heading)
            self.tree.column(
                column,
                width=130,
                anchor=tk.CENTER
            )

        self.tree.column("timestamp", width=170)
        self.tree.column("sensor_id", width=100)

        self.tree.pack(
            fill=tk.BOTH,
            expand=True,
            padx=10,
            pady=10
        )

        self.status_var = tk.StringVar(
            value="Очікування даних..."
        )

        ttk.Label(
            self.root,
            textvariable=self.status_var,
            relief="sunken",
            anchor=tk.W
        ).pack(
            fill=tk.X,
            padx=10,
            pady=(0, 10)
        )

    def load_latest_readings(self):
        """Отримує останні показники кожного сенсора."""

        csv_file = Path("telemetry_log.csv")

        if not csv_file.exists():
            self.status_var.set(
                "Файл telemetry_log.csv ще не створено."
            )
            return

        latest = {}

        try:
            with csv_file.open(
                "r",
                newline="",
                encoding="utf-8"
            ) as file:
                reader = csv.DictReader(file)

                for row in reader:
                    sensor_id = row["sensor_id"]
                    previous = latest.get(sensor_id)

                    if (
                        previous is None
                        or row["timestamp"] > previous["timestamp"]
                    ):
                        latest[sensor_id] = row

        except (OSError, KeyError, csv.Error) as error:
            self.status_var.set(
                f"Помилка читання даних: {error}"
            )
            return

        for item in self.tree.get_children():
            self.tree.delete(item)

        for sensor_id, row in sorted(latest.items()):
            self.tree.insert(
                "",
                tk.END,
                values=(
                    sensor_id,
                    row["timestamp"][:19].replace("T", " "),
                    row["temperature"],
                    row["humidity"],
                    row["pressure"],
                    row["pressure_trend"]
                )
            )

        self.status_var.set(
            f"Сенсорів: {len(latest)} | Дані оновлено"
        )

    def update_data(self):
        """Періодично оновлює таблицю сенсорів."""

        self.load_latest_readings()

        self.root.after(
            2000,
            self.update_data
        )




if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherMonitorApp(root)
    root.mainloop()
