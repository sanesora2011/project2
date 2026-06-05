"""桌面截图工具配置。"""
import os
import json
from pathlib import Path

CONFIG_DIR = Path.home() / ".knowledge-base"
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULT_CONFIG = {
    "api_url": "http://localhost:8000",
    "hotkey": "ctrl+shift+k",
    "auto_upload": True,
    "save_local": True,
    "local_dir": str(Path.home() / "Pictures" / "KnowledgeBase"),
}

def load_config() -> dict:
    """加载配置文件。"""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return {**DEFAULT_CONFIG, **json.load(f)}
    return DEFAULT_CONFIG

def save_config(config: dict):
    """保存配置文件。"""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
