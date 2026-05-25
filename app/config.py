from __future__ import annotations

from pathlib import Path
from typing import Any, Dict
import yaml

ROOT_DIR = Path(__file__).resolve().parents[1]


def load_config(config_path: str = "config/config.yaml") -> Dict[str, Any]:
    path = ROOT_DIR / config_path
    if not path.exists():
        raise FileNotFoundError(f"Arquivo de configuração não encontrado: {path}")

    with path.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file) or {}

    required = ["site_url", "search_phrase", "months", "output_excel", "images_folder"]
    missing = [key for key in required if key not in config]
    if missing:
        raise ValueError(f"Campos obrigatórios ausentes no config.yaml: {', '.join(missing)}")

    config["root_dir"] = ROOT_DIR
    config["output_excel"] = str(ROOT_DIR / config["output_excel"])
    config["images_folder"] = str(ROOT_DIR / config["images_folder"])
    config["sections"] = config.get("sections") or []
    config["max_results"] = int(config.get("max_results", 50))
    config["headless"] = bool(config.get("headless", True))
    config["timeout_ms"] = int(config.get("timeout_ms", 30000))
    return config
