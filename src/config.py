from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[1]   # src/config.py -> repo root
CONFIG_PATH = PROJECT_ROOT / "config" / "settings.yaml"


def load_config(path=CONFIG_PATH):
    with open(path) as f:
        return yaml.safe_load(f)