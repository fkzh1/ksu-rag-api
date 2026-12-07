import re

from . import config, llm, retrieval, student

_ARABIC = re.compile(r"[\u0600-\u06FF]")


def _language_note(question: str) -> str:
    # Llama أحياناً يتجاهل تعليمة اللغة في الـ system prompt، فنكررها بجانب السؤال نفسه
    if _ARABIC.search(question):
        return "أجب باللغة العربية."
    return "Answer in English only."


def _student_block(student_id: int | None) -> str:
    if student_id is None:
        return ""
    info = student.fetch_student_context(student_id)
    if info:
        return f"بيانات الطالب (من قاعدة بيانات الجامعة):\n{info}\n\n"
    return "بيانات الطالب: غير متاحة حالياً.\n\n"


def build_messages(question: str, history: list[dict] | None = None,
                   student_id: int | None = None) -> tuple[list[dict], list[str]]:
    context, sources = retrieval.get_context(question)
    messages = [{"role": "system", "content": config.SYSTEM_PROMPT}]
    messages += (history or [])[-6:]  # آخر 6 رسائل فقط
    messages.append({
        "role": "user",
        "content": (
            f"المعلومات المرجعية:\n{context}\n\n"
            f"{_student_block(student_id)}"
            f"سؤال المستخدم: {question}\n\n"
            f"{_language_note(question)}"
        ),
    })
    return messages, sources


def answer(question: str, history: list[dict] | None = None, provider: str | None = None,
           student_id: int | None = None) -> dict:
    messages, sources = build_messages(question, history, student_id)
    text = llm.chat(messages, provider=provider)
    return {"answer": text, "sources": sources}
