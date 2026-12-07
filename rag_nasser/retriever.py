# retriever.py
# الخطوة 4: محرك الاسترجاع (Retriever)
# هذا هو "التسليم" النهائي من مهمتك: دالة تاخذ سؤال الطالب
# وترجع أقرب المعلومات ذات الصلة، جاهزة يستلمها منصور (جزء الذكاء الاصطناعي)

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

from build_index import EMBEDDING_MODEL_NAME, INDEX_SAVE_PATH


def load_retriever(k: int = 3):
    """
    يحمّل الفهرس المحفوظ ويرجع "retriever" جاهز.
    k = عدد أقرب النتائج اللي نبيها لكل سؤال (3 غالباً كافية).
    """
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL_NAME)
    vector_store = FAISS.load_local(
        INDEX_SAVE_PATH, embeddings, allow_dangerous_deserialization=True
    )
    return vector_store.as_retriever(search_kwargs={"k": k})


def get_relevant_context(question: str, retriever) -> str:
    """
    الدالة الرئيسية: تاخذ سؤال الطالب (بأي صياغة أو لهجة)
    وترجع نص واحد مجمّع فيه أقرب المعلومات، جاهز يترسل لموديل الذكاء الاصطناعي.
    """
    relevant_docs = retriever.invoke(question)

    if not relevant_docs:
        return "لا توجد معلومات ذات صلة بهذا السؤال."

    context_parts = [doc.page_content for doc in relevant_docs]
    return "\n\n---\n\n".join(context_parts)


if __name__ == "__main__":
    # اختبار سريع: جرب أسئلة بصياغات مختلفة (عامية وفصحى) وشوف هل يجيب المعلومة الصح
    retriever = load_retriever(k=3)

    test_questions = [
        "متى الحذف والاضافه؟",
        "وين قاعتي لمادة قواعد البيانات؟",
        "كم باقي لي عشان اتخرج؟",
        "كيف اسوي تحضير ذاتي",
    ]

    for q in test_questions:
        print(f"\n السؤال: {q}")
        print("-" * 50)
        context = get_relevant_context(q, retriever)
        print(context)
        print("=" * 50)
