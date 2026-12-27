"""Vercel Python Serverless Function entry point for ACCESSMATE AI FastAPI backend.

Routes all /api/* requests directly to the FastAPI app on the same domain as the
React frontend (zero separate backend deployment required for live preview).

Persistence note:
- Set MONGODB_URI and DATABASE_MODE=mongodb in Vercel Environment Variables for
  permanent production persistence.
- Without MONGODB_URI, Vercel falls back to ephemeral /tmp SQLite (resets on cold starts).
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

os.environ.setdefault("VERCEL", "1")
os.environ.setdefault("APP_ENV", "production")
os.environ.setdefault("COOKIE_SECURE", "true")

from app.main import app  # noqa: E402, F401
