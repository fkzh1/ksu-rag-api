"""طبقة موحّدة للنماذج: OpenAI و Llama.

Ollama يوفّر واجهة متوافقة مع OpenAI، لذلك نستخدم نفس مكتبة openai للاثنين
ونغيّر فقط base_url و model. هذا يجعل التبديل بين المزوّدين سطراً واحداً.
"""
from typing import Iterator
from openai import OpenAI
from . import config


def _client_and_model(provider: str):
    if provider == "openai":
        if not config.OPENAI_API_KEY:
            raise RuntimeError("OPENAI_API_KEY غير موجود في ملف .env")
        return OpenAI(api_key=config.OPENAI_API_KEY), config.OPENAI_MODEL
    if provider == "llama":
        # Ollama لا يحتاج مفتاحاً حقيقياً، لكن المكتبة تتطلب قيمة
        return OpenAI(base_url=config.LLAMA_BASE_URL, api_key=config.OPENAI_API_KEY or "ollama"), config.LLAMA_MODEL
    raise ValueError(f"مزوّد غير معروف: {provider} (استخدم openai أو llama)")


def chat(messages: list[dict], provider: str | None = None, temperature: float = 0.0) -> str:
    provider = (provider or config.LLM_PROVIDER).lower()
    client, model = _client_and_model(provider)
    resp = client.chat.completions.create(
        model=model, messages=messages, temperature=temperature
    )
    return resp.choices[0].message.content


def chat_stream(messages: list[dict], provider: str | None = None,
                temperature: float = 0.0) -> Iterator[str]:
    provider = (provider or config.LLM_PROVIDER).lower()
    client, model = _client_and_model(provider)
    stream = client.chat.completions.create(
        model=model, messages=messages, temperature=temperature, stream=True
    )
    for chunk in stream:
        delta = chunk.choices[0].delta.content
        if delta:
            yield delta
