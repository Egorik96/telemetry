from datetime import datetime, timezone
from typing import List
from .domain import Telemetry, Anomaly


def validate_telemetry(t: Telemetry, now: datetime = None) -> List[str]:
    errors = []
    if now is None:
        now = datetime.now(timezone.utc)
    if t.value == 999.0:
        errors.append("Сбой датчика (значение 999.0)")
    if t.value < 0:
        errors.append("Отрицательное значение")
    if t.ts.replace(tzinfo=None) > now.replace(tzinfo=None):
        errors.append("Время из будущего")

    return errors


def detect_anomaly(t: Telemetry) -> Anomaly | None:
    if 10.0 < t.value <= 13.0:
        return Anomaly(
            anomaly_id="",
            machine_code=t.machine_code,
            ts=t.ts,
            type="VIBRATION_WARNING",
            value=t.value,
            threshold=10.0,
            severity="WARNING",
            rule="vibration_warning"
        )

    elif 13.0 < t.value <= 16.0:
        return Anomaly(
            anomaly_id="",
            machine_code=t.machine_code,
            ts=t.ts,
            type="VIBRATION_HIGH",
            value=t.value,
            threshold=13.0,
            severity="HIGH",
            rule="vibration_high"
        )

    elif t.value > 16.0:
        return Anomaly(
            anomaly_id="",
            machine_code=t.machine_code,
            ts=t.ts,
            type="VIBRATION_CRITICAL",
            value=t.value,
            threshold=16.0,
            severity="CRITICAL",
            rule="vibration_critical"
        )

    return None
