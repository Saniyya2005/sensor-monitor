# Sensor Monitor: a small device-monitoring demo

A small Python project that simulates readings from industrial devices, checks them against rules, logs alerts, and draws a dashboard. It is a learning project, built to practise digital-systems basics: specification, testing, documentation and security thinking. It is not connected to real hardware.

**How this was built:** I built this project with AI assistance (Claude). I then ran it myself, traced through `check_reading`, `run_checks` and `simulate.py`, and tested a configuration change (max temperature 85 to 80) to see how the alerts responded. All data is simulated.

![Dashboard](dashboard.png)

## How to run

```bash
pip install matplotlib
python simulate.py       # creates readings.csv (360 readings)
python monitor.py        # creates alerts.csv and dashboard.png
python test_monitor.py   # runs the 5 rule tests
```

## Specification

| Item | Value |
|---|---|
| Devices | pump-01, pump-02, boiler-01 (simulated) |
| Signals | temperature (C) and pressure (bar), one reading every 5 seconds |
| Rule 1: LIMIT | alert if a value is above its maximum or below its minimum |
| Rule 2: JUMP | alert if a value changes by more than `max_jump` since the previous reading |
| Limits | set in `config.json`, not in the code, so they can change without editing the program |
| Outputs | `alerts.csv` (every alert, with time, device, value and reason) and `dashboard.png` |

Current limits: temperature 20 to 85 C (jump 10 C); pressure 2.0 to 8.0 bar (jump 1.5 bar).

## Test plan and results

| # | Test | Expected | Result |
|---|---|---|---|
| 1 | Normal reading (60 C after 59.5 C) | no alert | pass |
| 2 | Value above max (90 C) | LIMIT alert | pass |
| 3 | Value below min (10 C) | LIMIT alert | pass |
| 4 | Sudden change (55 C to 70 C) | JUMP alert | pass |
| 5 | First reading of a device | no JUMP check (nothing to compare) | pass |

**End-to-end check:** three faults were injected on purpose (a temperature spike on pump-01, a pressure drop on pump-02, a temperature spike on boiler-01). The monitor found all three, 9 alerts in total. Each fault produces 3 alerts: one LIMIT and one JUMP when it starts, and one more JUMP when the value returns to normal.

## Basic security notes

Real control systems need these; this demo only describes them:
- **Least privilege:** only authorised people should be able to change the limits in `config.json`. A wrong threshold can hide a real fault.
- **Integrity of readings:** a real system should check that readings really come from the device (authentication) and have not been changed on the way.
- **Segmentation:** monitoring systems should sit on a separate network from the office network, so a problem in one does not spread to the other.
- **Logging:** `alerts.csv` is an audit trail. In a real system it should be protected from editing.

## Limitations and next steps

- Data is simulated. Next step: read from a real protocol such as Modbus or MQTT.
- Rules are fixed thresholds. Next step: add a trend rule (for example, a rolling average) to catch slow drifts.
- Output is a static chart. Next step: a live dashboard.
- A recovery back to normal also triggers a JUMP alert. Next step: suppress alerts that only report a return to normal.
- The tests use fixed values and do not read `config.json`, so a wrong threshold in the config would not be caught by them.
