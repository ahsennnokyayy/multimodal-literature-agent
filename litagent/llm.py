"""Sağlayıcıdan bağımsız LLM katmanı. Model .env içindeki LLM_MODEL ile seçilir.

İki model var:
- LLM_MODEL (ana model): vision, makale kartları, rapor yazma, Critic.
- LLM_FAST_MODEL (hızlı model, fast=True): değerlendirme hakemi gibi yan işler. Ücretsiz kota
  model başına sayıldığı için bu çağrılar ana modelin kotasından yemez.
"""
import base64
import os
import re
import time

from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, SystemMessage

from litagent.config import LLM_FAST_MODEL, LLM_MODEL, LLM_TIMEOUT

# Ücretsiz kotalarda dakika başı istek sınırı var; çağrılar arasına bekleme koyuyoruz.
MIN_INTERVAL = float(os.getenv("LLM_MIN_INTERVAL", "4"))
# Google yoğunken (503 / zaman aşımı) kaç kez ve ne kadar arayla tekrar denensin (saniye).
# Her deneme kotadan düşebildiği için az sayıda ve ARALIKLI deniyoruz.
OVERLOAD_WAITS = [int(x) for x in os.getenv("LLM_OVERLOAD_WAITS", "30,90").split(",") if x.strip()]
_last_call = 0.0
STATS = {"calls": 0, "fast_calls": 0, "retries": 0}  # calls = Google'a giden GERÇEK istek sayısı (tekrarlar dahil)

_llms = {}


class LLMUnavailable(RuntimeError):
    """Çalıştırmayı durdurmak gereken durum: devam etmek sadece kota harcar."""


class QuotaExhausted(LLMUnavailable):
    pass


class ModelOverloaded(LLMUnavailable):
    pass


def get_llm(fast: bool = False):
    name = LLM_FAST_MODEL if fast else LLM_MODEL
    if name not in _llms:
        # max_retries=1: kütüphanenin kendi tekrar denemesi KAPALI. O, her hatayı (günlük kota bitmiş olsa bile)
        # ~1 sn arayla 4 kez tekrar deniyor ve kotayı boşa harcıyordu. Tekrar denemeyi _call() yönetiyor.
        _llms[name] = init_chat_model(name, temperature=0, max_retries=1, timeout=LLM_TIMEOUT)
    return _llms[name]


def _throttle(fast: bool = False):
    global _last_call
    wait = MIN_INTERVAL - (time.time() - _last_call)
    if wait > 0:
        time.sleep(wait)
    _last_call = time.time()
    STATS["fast_calls" if fast else "calls"] += 1


def _classify(e: Exception) -> tuple[str, float]:
    """Hatayı sınıflar: ("credits", 0) | ("daily", 0) | ("minute", bekleme_sn) | ("overload", 0) | ("other", 0)."""
    msg = str(e)
    if re.search(r"\b402\b|prepayment credits", msg):  # ön ödemeli bakiye bitti (bu da RESOURCE_EXHAUSTED der)
        return "credits", 0
    if "RESOURCE_EXHAUSTED" in msg or " 429" in msg or "(429)" in msg:
        if "PerDay" in msg or "per day" in msg.lower():
            return "daily", 0
        m = re.search(r"retry in ([\d.]+)s", msg) or re.search(r"retryDelay'?: '(\d+)s", msg)
        return "minute", (float(m.group(1)) + 2 if m else 60)
    if re.search(r"\b(500|502|503|504)\b|UNAVAILABLE|overloaded|DEADLINE_EXCEEDED|timed? ?out", msg, re.I):
        return "overload", 0
    return "other", 0


def _call(fn, fast: bool = False):
    """Tek bir LLM isteği; geçici hatalarda aralıklı ve SINIRLI tekrar dener.
    - Günlük kota bitti  -> hemen QuotaExhausted (tekrar denemek boşuna istek harcar).
    - Dakikalık sınır    -> Google'ın söylediği kadar bekle, tekrar dene.
    - Yoğunluk (503 vb.) -> OVERLOAD_WAITS kadar bekleyerek tekrar dene; olmazsa ModelOverloaded.
    """
    overload_tries = minute_tries = 0
    while True:
        _throttle(fast)
        try:
            return fn()
        except Exception as e:
            kind, wait = _classify(e)
            if kind == "credits":
                raise QuotaExhausted("Ön ödemeli Gemini bakiyesi bitmiş (veya yeni yükleme henüz yansımamış). "
                                     "Kontrol: https://aistudio.google.com/billing ; okunanlar cache'te. "
                                     f"[{str(e)[:150]}]") from e
            if kind == "daily":
                raise QuotaExhausted(f"Günlük ücretsiz kota doldu ({'hızlı' if fast else 'ana'} model). "
                                     f"Yarın veya başka bir anahtarla devam edin; okunanlar cache'te. "
                                     f"[{str(e)[:150]}]") from e
            if kind == "minute" and minute_tries < 3:
                minute_tries += 1
            elif kind == "overload" and overload_tries < len(OVERLOAD_WAITS):
                wait = OVERLOAD_WAITS[overload_tries]
                overload_tries += 1
            elif kind == "overload":
                raise ModelOverloaded(f"Model {overload_tries + 1} denemede de yoğun/cevapsız. Birkaç dakika "
                                      f"sonra tekrar çalıştırın; okunanlar cache'te. [{str(e)[:150]}]") from e
            else:
                raise
            STATS["retries"] += 1
            print(f"[LLM] {kind} hatası, {wait:.0f} sn bekleyip tekrar deneniyor "
                  f"(toplam tekrar: {STATS['retries']}): {str(e)[:120]}")
            time.sleep(wait)


def text_of(msg) -> str:
    c = msg.content
    if isinstance(c, str):
        return c
    return "".join(p.get("text", "") if isinstance(p, dict) else str(p) for p in c)


def chat(system: str, user: str, fast: bool = False) -> str:
    msgs = [SystemMessage(system), HumanMessage(user)]
    return text_of(_call(lambda: get_llm(fast).invoke(msgs), fast))


def structured(schema, system: str, user: str, fast: bool = False):
    msgs = [SystemMessage(system), HumanMessage(user)]
    return _call(lambda: get_llm(fast).with_structured_output(schema).invoke(msgs), fast)


def _image_part(png: bytes) -> dict:
    b64 = base64.b64encode(png).decode()
    return {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}}


def structured_with_image(schema, system: str, user: str, png: bytes):
    return structured_with_images(schema, system, user, [png])


def structured_with_images(schema, system: str, user: str, pngs: list[bytes]):
    """Birden fazla sayfa resmini TEK istekte gönderir (kota tasarrufu)."""
    msg = HumanMessage(content=[{"type": "text", "text": user}] + [_image_part(p) for p in pngs])
    return _call(lambda: get_llm().with_structured_output(schema).invoke([SystemMessage(system), msg]))
