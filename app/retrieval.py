"""طبقة الاسترجاع الموحّدة.

تحاول استخدام RAG ناصر (LangChain + FAISS) من مجلد rag_nasser.
إذا لم يكن جاهزاً (مكتبات ناقصة أو الفهرس غير مبني) ترجع تلقائياً للنسخة المؤقتة (TF-IDF)
وتطبع تحذيراً واضحاً، حتى لا يتوقف المشروع.
"""
import logging
import sys

from . import config

log = logging.getLogger("retrieval")

# بيانات الطالب التجريبية داخل فهرس ناصر: ما نرسلها للنموذج.
# بيانات الطالب الفعلية تجي من الباك اند عبر app/student.py (وتخص الطالب الحالي فقط).
_STUDENT_SOURCES = {"student_profile", "student_schedule"}

_backend_name = None
_retriever = None
_kb = None


def _init():
    global _backend_name, _retriever, _kb

    if config.RAG_BACKEND in ("auto", "nasser"):
        try:
            if config.NASSER_DIR not in sys.path:
                sys.path.insert(0, config.NASSER_DIR)
            from retriever import load_retriever  # ملف ناصر

            _retriever = load_retriever(k=config.TOP_K + 4)  # زيادة، لأننا نشيل مستندات الطالب التجريبي بعدين
            _backend_name = "nasser"
            log.warning("RAG backend: nasser (LangChain + FAISS)")
            return
        except Exception as e:  # noqa: BLE001
            if config.RAG_BACKEND == "nasser":
                raise
            log.warning("RAG ناصر غير جاهز (%s: %s) -> استخدام النسخة المؤقتة TF-IDF. "
                        "شغّل: python rag_nasser/build_index.py", type(e).__name__, e)

    from .rag import KnowledgeBase

    _kb = KnowledgeBase()
    _backend_name = "tfidf"
    log.warning("RAG backend: tfidf (مؤقت)")


_init()


def backend_name() -> str:
    return _backend_name


def get_context(question: str) -> tuple[str, list[str]]:
    """يرجع (نص السياق، قائمة المصادر)."""
    if _backend_name == "nasser":
        docs = _retriever.invoke(question)
        docs = [d for d in docs if d.metadata.get("source") not in _STUDENT_SOURCES][: config.TOP_K]
        if not docs:
            return "لا توجد معلومات ذات صلة بهذا السؤال.", []
        # نفس تنسيق get_relevant_context عند ناصر، لكن نحتفظ بالـ metadata لنرجع المصادر
        context = "\n\n---\n\n".join(d.metadata.get("display", d.page_content) for d in docs)
        sources = sorted({d.metadata.get("source", "") for d in docs if d.metadata.get("source")})
        return context, sources

    hits = _kb.search(question, k=config.TOP_K)
    if not hits:
        return "لا توجد معلومات ذات صلة بهذا السؤال.", []
    context = "\n\n".join(f"[{h['source']}]\n{h['text']}" for h in hits)
    return context, sorted({h["source"] for h in hits})
