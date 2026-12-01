"""Simulate readings from three industrial devices and save them to readings.csv.

Each device reports temperature (C) and pressure (bar) every 5 seconds for 10 minutes.
A few faults are injected on purpose so the monitor has something to find.
"""
import csv
import random
from datetime import datetime, timedelta

random.seed(42)  # same data every run, so results are repeatable

DEVICES = {
    "pump-01": {"temp": 60.0, "pressure": 5.0},
    "pump-02": {"temp": 55.0, "pressure": 4.5},
    "boiler-01": {"temp": 75.0, "pressure": 6.0},
}

# (device, step number, type of fault)
FAULTS = {
    ("pump-01", 40): "temp_spike",       # sudden jump above the limit
    ("pump-02", 70): "pressure_drop",    # sudden drop below the limit
    ("boiler-01", 100): "temp_spike",
}

STEPS = 120
START = datetime(2026, 12, 1, 9, 0, 0)


def generate():
    rows = []
    for device, base in DEVICES.items():
        for step in range(STEPS):
            temp = base["temp"] + random.gauss(0, 0.8)
            pressure = base["pressure"] + random.gauss(0, 0.1)
            fault = FAULTS.get((device, step))
            if fault == "temp_spike":
                temp += 30
            elif fault == "pressure_drop":
                pressure -= 3.5
            timestamp = START + timedelta(seconds=5 * step)
            rows.append({
                "timestamp": timestamp.isoformat(),
                "device": device,
                "temperature_c": round(temp, 2),
                "pressure_bar": round(pressure, 2),
            })
    return rows


if __name__ == "__main__":
    rows = generate()
    with open("readings.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} readings to readings.csv")
