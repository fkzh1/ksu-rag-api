"""يختبر ربط الشات بوت مع الباك اند بدون MySQL وبدون OpenAI/Llama.

يشغّل باك اند وهمي محلياً (ردوده بنفس شكل ردود main.py عند عبدالله)، ويتأكد إن:
  - بيانات الطالب توصل للـ prompt وبدون الإيميل والرقم الجامعي
  - الجدول يُقرأ لو النقطة /schedule موجودة، ويُتجاهل لو غير موجودة
  - طالب غير موجود أو باك اند طافي ما يوقف الشات بوت
  - مستندات الطالب التجريبي في فهرس ناصر ما تدخل السياق

التشغيل من داخل مجلد chatbot:   python test_student_link.py
"""
import json
import os
import sys
import threading
import types
from http.server import BaseHTTPRequestHandler, HTTPServer

os.environ["RAG_BACKEND"] = "tfidf"  # الاختبار ما يحتاج LangChain ولا الفهرس

try:
    import openai  # noqa: F401
except ImportError:  # بيئة الاختبار بدون مكتبة openai: نحط بديل فاضي عشان الاستيراد
    stub = types.ModuleType("openai")
    stub.OpenAI = object
    sys.modules["openai"] = stub

from app import bot, config, retrieval, student  # noqa: E402

ROUTES = {
    "/student/7/summary": {
        "student_id": 7, "university_id": "441999999", "name": "طالب تجريبي",
        "email": "demo@example.com", "major": "علوم حاسب", "academic_level": 6,
        "gpa": 3.8, "completed_hours": 96, "remaining_hours": 36, "total_hours": 132,
    },
    "/student/7/courses": {"student_id": 7, "courses": [
        {"code": "CSC 220", "name": "هياكل البيانات", "hours": 3, "status": "completed", "grade": "A+"},
        {"code": "CSC 340", "name": "قواعد البيانات", "hours": 3, "status": "in_progress", "grade": None},
    ]},
    "/student/8/summary": {"student_id": 8, "name": "طالب ثاني", "major": "علوم حاسب",
                           "remaining_hours": 12, "total_hours": 132},
    "/student/8/schedule": [
        {"course_name": "قواعد البيانات", "course_code": "CSC 340", "day": "الإثنين",
         "time": "11:00 ص - 12:30 م", "classroom": "مبنى 9 - قاعة 110"},
    ],
}


class FakeBackend(BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802
        body = ROUTES.get(self.path)
        if body is None:
            self.send_response(404)
            self.end_headers()
            return
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


def user_message(question, student_id):
    messages, _ = bot.build_messages(question, [], student_id)
    return messages[-1]["content"]


server = HTTPServer(("127.0.0.1", 0), FakeBackend)
threading.Thread(target=server.serve_forever, daemon=True).start()
config.BACKEND_URL = f"http://127.0.0.1:{server.server_port}"

# 1) طالب موجود (بدون نقطة الجدول)
msg = user_message("كم باقي لي عشان اتخرج؟", 7)
assert "بيانات الطالب (من قاعدة بيانات الجامعة)" in msg
assert "الساعات المتبقية للتخرج: 36" in msg
assert "CSC 340 قواعد البيانات | 3 ساعات | الحالة: in_progress" in msg
assert "demo@example.com" not in msg and "441999999" not in msg, "الإيميل والرقم الجامعي لازم ما يترسلون"
assert "الجدول الدراسي" not in msg
print("1) بيانات الطالب توصل للـ prompt بدون إيميل/رقم جامعي، وغياب /schedule ما يكسر شي  ✔")

# 2) طالب عنده جدول
msg = user_message("وين قاعتي؟", 8)
assert "القاعة: مبنى 9 - قاعة 110" in msg
print("2) الجدول والقاعة تنقرا لو نقطة /schedule موجودة  ✔")

# 3) طالب غير موجود
assert "بيانات الطالب: غير متاحة حالياً" in user_message("كم ساعاتي؟", 99)
print("3) طالب غير موجود -> الشات بوت يكمل ويقول إن البيانات غير متاحة  ✔")

# 4) الباك اند طافي
saved = config.BACKEND_URL
config.BACKEND_URL = "http://127.0.0.1:9"  # منفذ مقفل
assert "بيانات الطالب: غير متاحة حالياً" in user_message("كم ساعاتي؟", 7)
config.BACKEND_URL = saved
print("4) الباك اند طافي -> ما يوقف الشات بوت  ✔")

# 5) بدون student_id ما فيه قسم بيانات الطالب
assert "بيانات الطالب" not in user_message("كيف أحذف مادة؟", None)
print("5) بدون student_id ما يتصل بالباك اند أصلاً  ✔")


# 6) فلترة مستندات الطالب التجريبي من فهرس ناصر
class Doc:
    def __init__(self, text, source, **extra):
        self.page_content = text
        self.metadata = {"source": source, **extra}


class FakeRetriever:
    def invoke(self, question):
        return [
            Doc("معلومات طالب تجريبي", "student_profile"),
            Doc("جدول طالب تجريبي", "student_schedule"),
            Doc("جواب 1", "qa_general"),
            Doc("جواب 2", "qa_general"),
            Doc("جواب 3", "qa_general"),
            Doc("جواب 4", "qa_general"),
        ]


retrieval._backend_name, retrieval._retriever = "nasser", FakeRetriever()
context, sources = retrieval.get_context("أي سؤال")
assert "تجريبي" not in context and context.count("جواب") == config.TOP_K
assert sources == ["qa_general"]
print(f"6) مستندات الطالب التجريبي تنشال والباقي يقص على TOP_K={config.TOP_K}  ✔")

print("\nكل الاختبارات نجحت")
