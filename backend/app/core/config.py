import os
from dataclasses import dataclass
from pathlib import Path
from typing import Tuple


BASE_DIR = Path(__file__).resolve().parents[2]


def _boolean_env(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _origins_env() -> Tuple[str, ...]:
    default_origins = (
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8080",
        "http://127.0.0.1:8080",
    )
    value = os.getenv("FRONTEND_ORIGINS")
    if not value:
        return default_origins
    return tuple(origin.strip() for origin in value.split(",") if origin.strip())


@dataclass(frozen=True)
class Settings:
    app_name: str
    app_version: str
    frontend_origins: Tuple[str, ...]
    allow_demo_identity: bool
    data_dir: Path
    max_upload_bytes: int


settings = Settings(
    app_name=os.getenv("APP_NAME", "KPI Align Tree API"),
    app_version=os.getenv("APP_VERSION", "0.2.0"),
    frontend_origins=_origins_env(),
    allow_demo_identity=_boolean_env("ALLOW_DEMO_IDENTITY", False),
    data_dir=Path(os.getenv("KPI_DATA_DIR", str(BASE_DIR / "data"))).expanduser(),
    max_upload_bytes=int(os.getenv("MAX_UPLOAD_BYTES", str(10 * 1024 * 1024))),
)
