import random
from datetime import datetime, timedelta
from .domain import Telemetry

def simulate(machine_codes: list[str], count: int = 50, seed: int = None) -> list[Telemetry]:
    if seed is not None:
        random.seed(seed)
    
    batch = []
    now = datetime.utcnow()

    for _ in range(count):
        machine = random.choice(machine_codes)
        
        if random.random() < 0.1:
            value = 999.0
        else:
            value = round(random.uniform(1.0, 15.0), 2)

        if random.random() < 0.05:
            ts = now + timedelta(hours=1)
        else:
            ts = now - timedelta(minutes=random.randint(0, 100))

        batch.append(Telemetry(machine_code=machine, value=value, ts=ts))
    
    return batch