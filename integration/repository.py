from typing import Protocol, List
from .domain import Telemetry, Anomaly, UnknownMachine


class TelemetryRepository(Protocol):
    def add_telemetry(self, t: Telemetry) -> None: ...
    def add_rejected(self, t: Telemetry, reason: str) -> None: ...
    def add_anomaly(self, a: Anomaly) -> None: ...
    def get_anomalies(self) -> List[Anomaly]: ...


class InMemoryRepository:
    def __init__(self, known_machines=("M-001", "M-002")):
        self.known_machines = set(known_machines)
        self.telemetry = []
        self.rejected = []
        self.anomalies = []

    def add_telemetry(self, t: Telemetry) -> None:
        if t.machine_code not in self.known_machines:
            raise UnknownMachine(t.machine_code)
        self.telemetry.append(t)

    def add_rejected(self, t: Telemetry, reason: str) -> None:
        self.rejected.append((t, reason))

    def add_anomaly(self, a: Anomaly) -> None:
        self.anomalies.append(a)

    def get_anomalies(self) -> List[Anomaly]:
        return self.anomalies


class MssqlRepository:
    def __init__(self, conn):
        self.conn = conn

    def mark_as_exported(self) -> None:
        cur = self.conn.cursor()
        cur.execute(
            "UPDATE dbo.anomaly SET status = 'Exported' WHERE status = 'New'")

    def add_telemetry(self, t: Telemetry) -> None:
        cur = self.conn.cursor()
        cur.execute(
            "INSERT INTO dbo.telemetry (machine_id, value, ts) "
            "SELECT id, %s, %s FROM dbo.machine WHERE code = %s",
            (t.value, t.ts.replace(tzinfo=None), t.machine_code)
        )
        if cur.rowcount == 0:
            raise UnknownMachine(t.machine_code)

    def add_rejected(self, t: Telemetry, reason: str) -> None:
        cur = self.conn.cursor()
        cur.execute(
            "INSERT INTO dbo.rejected (machine_code, raw_value, ts, reason) VALUES (%s, %s, %s, %s)",
            (t.machine_code, str(t.value), t.ts.replace(tzinfo=None), reason)
        )

    def add_anomaly(self, a: Anomaly) -> None:
        cur = self.conn.cursor()
        cur.execute(
            "INSERT INTO dbo.anomaly (anomaly_id, machine_id, ts, type, value, threshold, severity, rule_name, status) "
            "SELECT %s, id, %s, %s, %s, %s, %s, %s, 'New' FROM dbo.machine WHERE code = %s",
            (a.anomaly_id, a.ts.replace(tzinfo=None), a.type,
             a.value, a.threshold, a.severity, a.rule, a.machine_code)
        )

    def get_anomalies(self) -> List[Anomaly]:
        cur = self.conn.cursor()
        cur.execute(
            "SELECT a.anomaly_id, m.code, a.ts, a.type, a.value, a.threshold, a.severity, a.rule_name "
            "FROM dbo.anomaly a JOIN dbo.machine m ON a.machine_id = m.id WHERE a.status = 'New'"
        )
        rows = cur.fetchall()
        return [Anomaly(*row) for row in rows]
