"""Sağlayıcıdan bağımsız LLM katmanı. Model .env içindeki LLM_MODEL ile seçilir.

İki model var:
- LLM_MODEL (ana model): vision, makale kartları, rapor yazma, Critic.
- LLM_FAST_MODEL (hızlı model, fast=True): değerlendirme hakemi gibi yan işler. Ücretsiz kota
  model başına sayıldığı için bu çağrılar ana modelin kotasından yemez.
"""
import base64
import os
import time

from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, SystemMessage

from litagent.config import LLM_FAST_MODEL, LLM_MODEL, LLM_TIMEOUT

# Ücretsiz kotalarda dakika başı istek sınırı var; çağrılar arasına bekleme koyuyoruz.
MIN_INTERVAL = float(os.getenv("LLM_MIN_INTERVAL", "4"))
_last_call = 0.0
STATS = {"calls": 0, "fast_calls": 0}

_llms = {}


def get_llm(fast: bool = False):
    name = LLM_FAST_MODEL if fast else LLM_MODEL
    if name not in _llms:
        # timeout: Google yoğunken (503) sonsuza kadar beklemesin; max_retries geçici hataları tekrar dener.
        _llms[name] = init_chat_model(name, temperature=0, max_retries=4, timeout=LLM_TIMEOUT)
    return _llms[name]


def _throttle(fast: bool = False):
    global _last_call
    wait = MIN_INTERVAL - (time.time() - _last_call)
    if wait > 0:
        time.sleep(wait)
    _last_call = time.time()
    STATS["fast_calls" if fast else "calls"] += 1


def text_of(msg) -> str:
    c = msg.content
    if isinstance(c, str):
        return c
    return "".join(p.get("text", "") if isinstance(p, dict) else str(p) for p in c)


def chat(system: str, user: str, fast: bool = False) -> str:
    _throttle(fast)
    return text_of(get_llm(fast).invoke([SystemMessage(system), HumanMessage(user)]))


def structured(schema, system: str, user: str, fast: bool = False):
    _throttle(fast)
    return get_llm(fast).with_structured_output(schema).invoke([SystemMessage(system), HumanMessage(user)])


def _image_part(png: bytes) -> dict:
    b64 = base64.b64encode(png).decode()
    return {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}}


def structured_with_image(schema, system: str, user: str, png: bytes):
    return structured_with_images(schema, system, user, [png])


def structured_with_images(schema, system: str, user: str, pngs: list[bytes]):
    """Birden fazla sayfa resmini TEK istekte gönderir (kota tasarrufu)."""
    _throttle()
    msg = HumanMessage(content=[{"type": "text", "text": user}] + [_image_part(p) for p in pngs])
    return get_llm().with_structured_output(schema).invoke([SystemMessage(system), msg])
