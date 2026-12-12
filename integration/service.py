import uuid
from .domain import Telemetry, UnknownMachine
from .rules import validate_telemetry, detect_anomaly
from .repository import TelemetryRepository


def process_telemetry(batch: list[Telemetry], repo: TelemetryRepository) -> tuple[int, int, int]:
    accepted = 0
    rejected = 0
    anomalies_count = 0

    for t in batch:
        errors = validate_telemetry(t)
        if errors:
            repo.add_rejected(t, "; ".join(errors))
            rejected += 1
            continue

        try:
            repo.add_telemetry(t)
            accepted += 1
        except UnknownMachine:
            repo.add_rejected(t, "Неизвестный станок")
            rejected += 1
            continue

        anomaly = detect_anomaly(t)
        if anomaly:
            anomaly.anomaly_id = str(uuid.uuid4())
            repo.add_anomaly(anomaly)
            anomalies_count += 1

    return accepted, rejected, anomalies_count
