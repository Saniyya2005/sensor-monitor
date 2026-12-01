"""Simple tests for the alert rules. Run with:  python test_monitor.py"""
from monitor import check_reading

TEMP = {"min": 20, "max": 85, "max_jump": 10}


def test_normal_reading_gives_no_alert():
    assert check_reading("temperature_c", 60.0, 59.5, TEMP) == []


def test_value_above_max_gives_limit_alert():
    alerts = check_reading("temperature_c", 90.0, 89.0, TEMP)
    assert any(a.startswith("LIMIT") for a in alerts)


def test_value_below_min_gives_limit_alert():
    alerts = check_reading("temperature_c", 10.0, 11.0, TEMP)
    assert any(a.startswith("LIMIT") for a in alerts)


def test_sudden_change_gives_jump_alert():
    alerts = check_reading("temperature_c", 70.0, 55.0, TEMP)
    assert any(a.startswith("JUMP") for a in alerts)


def test_first_reading_has_no_jump_check():
    assert check_reading("temperature_c", 60.0, None, TEMP) == []


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print(f"PASS  {t.__name__}")
    print(f"{len(tests)} tests passed")
