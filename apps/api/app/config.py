"""Local-only, explicit environment contract. Never include values in errors."""
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import dotenv_values
from sqlalchemy import URL

API_DIR = Path(__file__).resolve().parents[1]
ROOT = API_DIR.parents[1]
LOCAL = {
    "APP_MODE": "simulation",
    "BIND_HOST": "127.0.0.1",
    "DB_HOST": "127.0.0.1",
    "POSTGRES_DB": "litrava_demo",
    "POSTGRES_USER": "litrava_admin",
    "ASSISTANT_PROVIDER": "fixture",
    "MESSAGE_PROVIDER": "memory",
    "EVIDENCE_STORE": "local_private",
}
SECRETS = ("POSTGRES_PASSWORD", "DB_OWNER_PASSWORD", "DB_API_PASSWORD", "SESSION_SECRET")


@dataclass(frozen=True, repr=False)
class Settings:
    port: int
    api_password: str
    owner_password: str
    session_secret: str
    database: str = "litrava_demo"

    def url(self, *, owner: bool = False) -> URL:
        return URL.create(
            "postgresql+psycopg",
            username="litrava_owner" if owner else "litrava_api",
            password=self.owner_password if owner else self.api_password,
            database=self.database,
            host="127.0.0.1",
            port=self.port,
        )


def settings(*, test: bool = False, env_file: Path = ROOT / ".env") -> Settings:
    env = {**dotenv_values(env_file, interpolate=False), **os.environ}
    for name, expected in LOCAL.items():
        if env.get(name) != expected:
            raise RuntimeError(f"{name} must be {expected} for this simulation")
    for key in SECRETS:
        if len((env.get(key) or "").strip()) < 32:
            raise RuntimeError(f"Missing or short {key}. Run python tools/setup_local.py")
    if len({env[key] for key in SECRETS}) != len(SECRETS):
        raise RuntimeError("Use distinct passwords and session secret")
    port = env.get("DB_PORT", "")
    if not port or not port.isdecimal() or not 1 <= int(port) <= 65535:
        raise RuntimeError("Invalid DB_PORT")
    return Settings(
        int(port), env["DB_API_PASSWORD"], env["DB_OWNER_PASSWORD"], env["SESSION_SECRET"],
        "litrava_test" if test else "litrava_demo",
    )
