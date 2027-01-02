import os
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[1]   # src/config.py -> repo root
CONFIG_PATH = PROJECT_ROOT / "config" / "settings.yaml"
ENV_PATH = PROJECT_ROOT / ".env"


def load_config(path=CONFIG_PATH):
    with open(path) as f:
        return yaml.safe_load(f)


def load_env(path=ENV_PATH):
    """Copy KEY=value lines from .env into os.environ. Variables already set are kept."""
    path = Path(path)
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("\"'"))
