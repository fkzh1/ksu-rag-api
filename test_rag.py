from app.rag import KnowledgeBase
kb = KnowledgeBase()
print("عدد المقاطع:", len(kb.chunks))
for q in ["كيف أسجل في الجامعة؟", "وين المكتبة والسكن؟"]:
    print(q, "->", [(h["text"][:25], round(h["score"], 2)) for h in kb.search(q)])
