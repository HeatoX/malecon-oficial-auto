"""Configuración mínima autocontenida para MusicVideoDirector en Malecón Cloud ($0)."""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = str(ROOT / "musica para subir a youtube")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
PEXELS_API_KEY = os.getenv("PEXELS_API_KEY", "").strip()
PIXABAY_API_KEY = os.getenv("PIXABAY_API_KEY", "").strip()
