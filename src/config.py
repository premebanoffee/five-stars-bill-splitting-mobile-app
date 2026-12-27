"""Paths and secrets. Secrets come from environment variables or a local .env file."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

CAPTURE_DIR = ROOT / "captures"
RECEIPT_PHOTO = CAPTURE_DIR / "receipt.jpg"
RECEIPT_COMPRESSED = CAPTURE_DIR / "receipt_compressed.jpg"
ITEM_PHOTO = CAPTURE_DIR / "item.jpg"


def getSecret(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"{name} is not set. Copy .env.example to .env and fill it in.")
    return value
