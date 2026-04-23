"""
ELA Configuration — All settings in one place
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

class Config:
    # ── Identity ──────────────────────────────────────────────
    ASSISTANT_NAME = "ELA"
    USER_NAME = os.getenv("USER_NAME", "Boss")

    # ── AI Model ──────────────────────────────────────────────
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
    MODEL = "claude-opus-4-6"          # Most powerful model
    MAX_TOKENS = 4096
    TEMPERATURE = 0.7

    # ── Paths ─────────────────────────────────────────────────
    BASE_DIR = Path(__file__).parent.parent
    MEMORY_DIR = BASE_DIR / "data" / "memory"
    LOGS_DIR = BASE_DIR / "data" / "logs"
    WORKSPACE_DIR = BASE_DIR / "workspace"   # ELA writes files here

    # ── Features ──────────────────────────────────────────────
    VOICE_ENABLED = os.getenv("VOICE_ENABLED", "false").lower() == "true"
    MEMORY_ENABLED = True
    MAX_MEMORY_ENTRIES = 50          # How many past messages to remember
    AUTO_SAVE_CODE = True            # Auto-save code ELA writes

    # ── Voice ─────────────────────────────────────────────────
    VOICE_RATE = 175                 # Words per minute
    VOICE_VOLUME = 1.0

    def __init__(self):
        # Create needed directories
        self.MEMORY_DIR.mkdir(parents=True, exist_ok=True)
        self.LOGS_DIR.mkdir(parents=True, exist_ok=True)
        self.WORKSPACE_DIR.mkdir(parents=True, exist_ok=True)
