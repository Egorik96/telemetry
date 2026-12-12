from dataclasses import dataclass
from datetime import datetime


class UnknownMachine(Exception):
    pass


@dataclass
class Telemetry:
    machine_code: str
    value: float
    ts: datetime


@dataclass
class Anomaly:
    anomaly_id: str
    machine_code: str
    ts: datetime
    type: str
    value: float
    threshold: float
    severity: str
    rule: str
