"""Basit JSON cache: aynı makaleyi/sorguyu tekrar LLM'e göndermemek için (maliyet + tekrarlanabilirlik)."""
import json
import re

from litagent.config import CACHE_DIR


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:60]


def load(name: str):
    p = CACHE_DIR / f"{name}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def save(name: str, data) -> None:
    (CACHE_DIR / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
