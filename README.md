# KSU Chatbot — خدمة الذكاء الاصطناعي

الجزء الخاص بالـ AI في مشروع تخرج شات بوت جامعة الملك سعود:
- دعم **OpenAI API** و **Llama** (عبر Ollama) بتبديل سطر واحد
- **RAG**: يجيب من ملفات المعرفة في مجلد `data/` بدل التخمين
- **FastAPI**: نقاط اتصال جاهزة لفريق الواجهة

## التشغيل
```bash
python -m venv venv && source venv/bin/activate      # ويندوز: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # ثم عدّل المفاتيح والمزوّد
uvicorn app.main:app --port 8001 --reload   # الباك اند على 8000 فلازم منفذ مختلف
```
افتح http://localhost:8001/docs لتجربة الـ API مباشرة.

## استخدام Llama
1. ثبّت Ollama من ollama.com
2. `ollama pull llama3.1`
3. في `.env`:  `LLM_PROVIDER=llama`

## نقاط الاتصال لفريق الواجهة
| المسار | الوصف |
|---|---|
| `POST /chat` | يرجع `{answer, sources}` |
| `POST /chat/stream` | نفس الشيء كنص متدفق (للكتابة الحيّة) |
| `GET /health` | فحص التشغيل |

مثال الطلب:
```json
{"question": "كم باقي لي عشان اتخرج؟", "history": [], "provider": "llama", "student_id": 1}
```

## هيكل المشروع
```
app/config.py   الإعدادات والـ System Prompt
app/llm.py      OpenAI + Llama
app/rag.py      البحث في قاعدة المعرفة
app/bot.py      دمج السياق مع السؤال
app/main.py     FastAPI
data/           ملفات المعرفة (.md / .txt)
```

## أفكار لتطوير المشروع (للتقرير والعرض)
- استبدال TF-IDF بـ Embeddings (OpenAI أو `nomic-embed-text` عبر Ollama) مع قاعدة متجهات مثل Chroma
- مقارنة OpenAI مقابل Llama من حيث الدقة والسرعة والتكلفة وعرضها في جدول
- تقييم الإجابات بمجموعة أسئلة اختبار ثابتة


> `student_id` اختياري: لو انرسل، الشات بوت يسحب بيانات الطالب من الباك اند (`BACKEND_URL` في `.env`). التفاصيل في `README_ربط.md` بالمجلد الرئيسي.
