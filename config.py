# ============================================================
#  PaperMind Configuration
#  Load settings from .env file for security
# ============================================================

import os
from dotenv import load_dotenv

# Load from .env file
load_dotenv()

# LLM Provider (from .env or defaults)
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq")

# API Key (from .env - REQUIRED)
API_KEY = os.getenv("API_KEY", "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")

# ============================================================
# Advanced settings (optional — defaults are fine)
# ============================================================

# Model options (can be overridden in .env)
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-haiku-4-5-20251001")

# Flask server port
PORT = int(os.getenv("PORT", 5000))
