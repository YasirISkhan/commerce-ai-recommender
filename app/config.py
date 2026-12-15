
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import URL, make_url

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# --------------------------------------------------
# API and AI configuration
# --------------------------------------------------

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

LLM_MODEL = os.getenv(
    "LLM_MODEL",
    "openai/gpt-oss-20b",
)

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "sentence-transformers/all-MiniLM-L6-v2",
)

# --------------------------------------------------
# Vector database configuration
# --------------------------------------------------

VECTOR_BACKEND = os.getenv("VECTOR_BACKEND", "chroma").lower()

CHROMA_PATH = os.getenv(
    "CHROMA_PATH",
    str(BASE_DIR / "vectorstore"),
)

# Neon connection is used for production vector retrieval.
NEON_DATABASE_URL = os.getenv("NEON_DATABASE_URL", "")

# --------------------------------------------------
# Relational database configuration
# --------------------------------------------------

DATABASE_URL_ENV = os.getenv("DATABASE_URL", "").strip()

if DATABASE_URL_ENV:
    database_url = make_url(DATABASE_URL_ENV)

    if database_url.drivername in ("postgres", "postgresql"):
        database_url = database_url.set(
            drivername="postgresql+psycopg"
        )

    DATABASE_URL = database_url

else:
    # Preserve the existing local PostgreSQL configuration.
    DATABASE_URL = URL.create(
        drivername="postgresql+psycopg",
        username=os.getenv("DB_USER", "ecommerce_user"),
        password=os.getenv("DB_PASSWORD", ""),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "ecommerce_db"),
    )

# --------------------------------------------------
# Backend API configuration
# --------------------------------------------------

API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8000",
)

# --------------------------------------------------
# Embedding configuration
# --------------------------------------------------

EMBEDDING_DIMENSION = 384

if VECTOR_BACKEND not in ("chroma", "neon"):
    raise ValueError(
        "VECTOR_BACKEND must be either 'chroma' or 'neon'."
    )

if VECTOR_BACKEND == "neon" and not NEON_DATABASE_URL:
    raise ValueError(
        "NEON_DATABASE_URL is required when VECTOR_BACKEND=neon."
    )
