import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "vocab.db"

# Upload settings for custom audio
UPLOAD_DIR = BASE_DIR / "static" / "uploads" / "audio"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
ALLOWED_AUDIO_EXTENSIONS = {"mp3", "wav", "m4a", "ogg", "aac", "weba"}

# External API URLs
JISHO_API_URL = "https://jisho.org/api/v1/search/words"
KANJI_API_URL = "https://kanjiapi.dev/v1/kanji"

# Translation APIs
GOOGLE_TRANSLATE_URL = "https://translate.googleapis.com/translate_a/single"
MYMEMORY_TRANSLATE_URL = "https://api.mymemory.translated.net/get"

# HTTP request timeouts (seconds)
REQUEST_TIMEOUT = 3.5
KANJI_TIMEOUT = 2.5
TRANSLATION_TIMEOUT = 2.5

# Server settings
HOST = os.environ.get("FLASK_HOST", "127.0.0.1")
PORT = int(os.environ.get("FLASK_PORT", 5000))
DEBUG = os.environ.get("FLASK_DEBUG", "True").lower() in ("1", "true", "yes")
