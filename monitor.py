"""Read sensor readings, apply simple rules, log alerts, and draw a dashboard.

Rules (set in config.json):
  1. LIMIT: a value is above its maximum or below its minimum.
  2. JUMP:  a value changes by more than max_jump since the previous reading.
"""
import csv
import json
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")  # draw to a file, no window needed
import matplotlib.pyplot as plt

SENSORS = ["temperature_c", "pressure_bar"]


def load_config(path="config.json"):
    with open(path) as f:
        return json.load(f)


def check_reading(sensor, value, previous, limits):
    """Return a list of alert messages for one reading (empty list = all fine)."""
    alerts = []
    if value > limits["max"]:
        alerts.append(f"LIMIT: {sensor} {value} above max {limits['max']}")
    if value < limits["min"]:
        alerts.append(f"LIMIT: {sensor} {value} below min {limits['min']}")
    if previous is not None and abs(value - previous) > limits["max_jump"]:
        alerts.append(
            f"JUMP: {sensor} changed {abs(value - previous):.2f} since last reading "
            f"(allowed {limits['max_jump']})"
        )
    return alerts


def run_checks(rows, config):
    """Go through the readings per device, in time order, and collect alerts."""
    by_device = defaultdict(list)
    for row in rows:
        by_device[row["device"]].append(row)

    alerts = []
    for device, readings in by_device.items():
        readings.sort(key=lambda r: r["timestamp"])
        previous = {s: None for s in SENSORS}
        for row in readings:
            for sensor in SENSORS:
                value = float(row[sensor])
                for message in check_reading(sensor, value, previous[sensor], config[sensor]):
                    alerts.append({
                        "timestamp": row["timestamp"],
                        "device": device,
                        "sensor": sensor,
                        "value": value,
                        "alert": message,
                    })
                previous[sensor] = value
    return alerts


def draw_dashboard(rows, alerts, path="dashboard.png"):
    fig, axes = plt.subplots(len(SENSORS), 1, figsize=(10, 7), sharex=True)
    by_device = defaultdict(list)
    for row in rows:
        by_device[row["device"]].append(row)

    for ax, sensor in zip(axes, SENSORS):
        for device, readings in by_device.items():
            readings.sort(key=lambda r: r["timestamp"])
            xs = list(range(len(readings)))
            ax.plot(xs, [float(r[sensor]) for r in readings], label=device)
        # mark alerts with red crosses
        times = {r["timestamp"]: i for i, r in enumerate(sorted(by_device[next(iter(by_device))], key=lambda r: r["timestamp"]))}
        for a in alerts:
            if a["sensor"] == sensor:
                ax.scatter(times[a["timestamp"]], a["value"], color="red", marker="x", s=80, zorder=5)
        ax.set_ylabel(sensor)
        ax.legend(loc="upper right")
        ax.grid(alpha=0.3)
    axes[-1].set_xlabel("Reading number (one every 5 seconds)")
    fig.suptitle("Device monitor (red x = alert)")
    fig.tight_layout()
    fig.savefig(path, dpi=120)


if __name__ == "__main__":
    config = load_config()
    with open("readings.csv") as f:
        rows = list(csv.DictReader(f))
    alerts = run_checks(rows, config)

    with open("alerts.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["timestamp", "device", "sensor", "value", "alert"])
        writer.writeheader()
        writer.writerows(alerts)

    draw_dashboard(rows, alerts)
    print(f"Checked {len(rows)} readings, found {len(alerts)} alerts:")
    for a in alerts:
        print(f"  {a['timestamp']}  {a['device']:<10} {a['alert']}")
