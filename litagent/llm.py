"""Sağlayıcıdan bağımsız LLM katmanı. Model .env içindeki LLM_MODEL ile seçilir."""
import base64
import os
import time

from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, SystemMessage

from litagent.config import LLM_MODEL

# Ücretsiz kotalarda dakika başı istek sınırı var; çağrılar arasına bekleme koyuyoruz.
MIN_INTERVAL = float(os.getenv("LLM_MIN_INTERVAL", "4"))
_last_call = 0.0
STATS = {"calls": 0}

_llm = None


def get_llm():
    global _llm
    if _llm is None:
        _llm = init_chat_model(LLM_MODEL, temperature=0, max_retries=6)
    return _llm


def _throttle():
    global _last_call
    wait = MIN_INTERVAL - (time.time() - _last_call)
    if wait > 0:
        time.sleep(wait)
    _last_call = time.time()
    STATS["calls"] += 1


def text_of(msg) -> str:
    c = msg.content
    if isinstance(c, str):
        return c
    return "".join(p.get("text", "") if isinstance(p, dict) else str(p) for p in c)


def chat(system: str, user: str) -> str:
    _throttle()
    return text_of(get_llm().invoke([SystemMessage(system), HumanMessage(user)]))


def structured(schema, system: str, user: str):
    _throttle()
    return get_llm().with_structured_output(schema).invoke([SystemMessage(system), HumanMessage(user)])


def structured_with_image(schema, system: str, user: str, png: bytes):
    _throttle()
    b64 = base64.b64encode(png).decode()
    msg = HumanMessage(content=[
        {"type": "text", "text": user},
        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}},
    ])
    return get_llm().with_structured_output(schema).invoke([SystemMessage(system), msg])
