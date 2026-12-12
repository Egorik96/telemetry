from datetime import datetime, timezone
from integration.domain import Telemetry
from integration.service import process_telemetry
from integration.repository import InMemoryRepository

NOW = datetime.now(timezone.utc)

def test_process_telemetry_success():
    repo = InMemoryRepository()
    batch = [Telemetry("M-001", 5.0, NOW), Telemetry("M-001", 12.5, NOW)]
    
    accepted, rejected, anomalies = process_telemetry(batch, repo)
    
    assert accepted == 2
    assert rejected == 0
    assert anomalies == 1
    assert len(repo.telemetry) == 2
    assert len(repo.anomalies) == 1

def test_process_telemetry_with_errors():
    repo = InMemoryRepository()
    
    batch = [Telemetry("M-001", 999.0, NOW), Telemetry("M-001", -5.0, NOW)]
    
    accepted, rejected, anomalies = process_telemetry(batch, repo)
    
    assert accepted == 0
    assert rejected == 2
    assert anomalies == 0
    assert len(repo.rejected) == 2