from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _load_dotenv_file(path: Path) -> None:
    if not path.exists():
        return

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


def load_environment() -> None:
    backend_dir = Path(__file__).resolve().parents[1]
    project_root = backend_dir.parent
    _load_dotenv_file(project_root / ".env")
    _load_dotenv_file(backend_dir / ".env")


@dataclass(frozen=True)
class Settings:
    github_token: str | None
    llm_api_key: str | None
    llm_base_url: str
    llm_model: str
    frontend_origins: list[str]


def get_settings() -> Settings:
    load_environment()
    origins = os.getenv(
        "FRONTEND_ORIGINS",
        "http://127.0.0.1:5173,http://localhost:5173",
    )
    return Settings(
        github_token=os.getenv("GITHUB_TOKEN") or None,
        llm_api_key=os.getenv("LLM_API_KEY") or None,
        llm_base_url=os.getenv(
            "LLM_BASE_URL",
            "https://token-plan-sgp.xiaomimimo.com/v1",
        ).rstrip("/"),
        llm_model=os.getenv("LLM_MODEL", "mimo-v2.5-pro"),
        frontend_origins=[origin.strip() for origin in origins.split(",") if origin.strip()],
    )
