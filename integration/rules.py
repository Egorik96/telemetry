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
    import os
    THRESHOLD = float(os.getenv("ANOMALY_VIBRATION_THRESHOLD", "10.0"))
    if t.value > THRESHOLD:
        return Anomaly(
            anomaly_id="",
            machine_code=t.machine_code,
            ts=t.ts,
            type="VIBRATION_HIGH",
            value=t.value,
            threshold=THRESHOLD,
            severity="HIGH" if t.value > 15.0 else "MEDIUM",
            rule="threshold_exceeded"
        )
    return None