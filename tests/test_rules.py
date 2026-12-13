from datetime import datetime, timezone, timedelta
from integration.domain import Telemetry
from integration.rules import validate_telemetry, detect_anomaly

NOW = datetime.now(timezone.utc)


def test_correct_telemetry():
    t = Telemetry("M-001", 5.0, NOW)
    assert validate_telemetry(t, now=NOW) == []


def test_fault_999():
    t = Telemetry("M-001", 999.0, NOW)
    errors = validate_telemetry(t, now=NOW)
    assert len(errors) == 1
    assert "Сбой датчика" in errors[0]


def test_future_time():
    future_time = NOW + timedelta(hours=1)
    t = Telemetry("M-001", 5.0, future_time)
    errors = validate_telemetry(t, now=NOW)
    assert len(errors) == 1
    assert "Время из будущего" in errors[0]


def test_anomaly_detected():
    t = Telemetry("M-001", 12.5, NOW)
    anomaly = detect_anomaly(t)
    assert anomaly is not None
    assert anomaly.type == "VIBRATION_WARNING"
    assert anomaly.severity == "WARNING"


def test_anomaly_high_detected():
    t = Telemetry("M-001", 14.0, NOW)
    anomaly = detect_anomaly(t)
    assert anomaly is not None
    assert anomaly.type == "VIBRATION_HIGH"
    assert anomaly.severity == "HIGH"


def test_anomaly_critical_detected():
    t = Telemetry("M-001", 17.0, NOW)
    anomaly = detect_anomaly(t)
    assert anomaly is not None
    assert anomaly.type == "VIBRATION_CRITICAL"
    assert anomaly.severity == "CRITICAL"
