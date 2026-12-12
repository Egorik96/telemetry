import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    db_host: str = "localhost"
    db_port: int = 1433
    db_name: str = "telemetry"
    db_user: str = "sa"
    db_password: str = ""

    @classmethod
    def from_env(cls, env=None):
        env = os.environ if env is None else env
        return cls(
            db_host=env.get("DB_HOST", "localhost"),
            db_port=int(env.get("DB_PORT", 1433)),
            db_name=env.get("DB_NAME", "telemetry"),
            db_user=env.get("DB_USER", "sa"),
            db_password=env.get("DB_PASSWORD", "")
        )
