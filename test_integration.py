"""يختبر الاسترجاع فقط (بدون Llama او OpenAI) ويطبع اي نسخة استرجاع تعمل."""
from app import retrieval

print("RAG backend:", retrieval.backend_name())
for q in ["متى الحذف والاضافه؟", "وين قاعتي لمادة قواعد البيانات؟", "كم باقي لي عشان اتخرج؟", "كيف اسوي تحضير ذاتي"]:
    ctx, src = retrieval.get_context(q)
    print("\nالسؤال:", q)
    print("المصادر:", src)
    print(ctx[:300])
    print("-" * 40)
