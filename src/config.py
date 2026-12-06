import os
from pathlib import Path
from dotenv import load_dotenv

# Inject Windows native truststore once so HTTPS/TLS works cleanly for Gemini API
try:
    import truststore
    truststore.inject_into_ssl()
except Exception:
    pass

# Base Project Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DOCS_DIR = DATA_DIR / "documents"
DB_PATH = DATA_DIR / "database" / "enterprise_analytics.duckdb"
CHROMA_PERSIST_DIR = BASE_DIR / "chroma_db"

load_dotenv(BASE_DIR / ".env")

# LLM & Embedding Settings
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

# Default Model Selection
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "gemini") # 'gemini', 'openai', or 'rule-fallback'
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"

_CACHED_GEMINI_CLIENT = None

def get_gemini_client():
    """Returns a cached google.genai.Client if GEMINI_API_KEY is configured."""
    global _CACHED_GEMINI_CLIENT
    if not GEMINI_API_KEY:
        return None
    if _CACHED_GEMINI_CLIENT is None:
        from google import genai
        _CACHED_GEMINI_CLIENT = genai.Client(api_key=GEMINI_API_KEY)
    return _CACHED_GEMINI_CLIENT
