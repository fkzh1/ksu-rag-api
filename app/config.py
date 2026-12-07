import os
from dotenv import load_dotenv

load_dotenv()

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai").lower()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

LLAMA_BASE_URL = os.getenv("LLAMA_BASE_URL", "http://localhost:11434/v1")
LLAMA_MODEL = os.getenv("LLAMA_MODEL", "llama3.1")

TOP_K = int(os.getenv("TOP_K", "3"))

# auto | nasser | tfidf
RAG_BACKEND = os.getenv("RAG_BACKEND", "auto").lower()

# الباك اند (FastAPI + MySQL) اللي فيه بيانات الطالب. الباك اند على 8000 والشات بوت على 8001.
BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000").rstrip("/")
BACKEND_TIMEOUT = float(os.getenv("BACKEND_TIMEOUT", "5"))

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR = os.path.join(ROOT_DIR, "data")
NASSER_DIR = os.path.join(ROOT_DIR, "rag_nasser")

SYSTEM_PROMPT = """أنت مساعد ذكي لطلاب جامعة الملك سعود، تجاوب بأسلوب محادثة طبيعي وودود ومختصر.
- اعتمد على "المعلومات المرجعية" المرفقة أولاً. إذا لم تجد الإجابة فيها فقل بصراحة إنك لا تملك المعلومة
  وانصح المستخدم بمراجعة الموقع الرسمي للجامعة أو الجهة المختصة، ولا تخترع معلومات.
- لغة الجواب: نفس لغة سؤال المستخدم تماماً. سؤال بالعربية يُجاب بالعربية، وسؤال بالإنجليزية يُجاب بالإنجليزية فقط.
- لا تذكر عبارة "المعلومات المرجعية" للمستخدم، ولا تنسخ المقاطع حرفياً بل صُغ الجواب بأسلوبك.
- إذا سأل المستخدم عن بياناته الشخصية (ساعاته، معدله، مقرراته، جدوله، قاعته) فاعتمد فقط على قسم "بيانات الطالب" إن وُجد.
  إذا لم يوجد القسم أو لم تجد المعلومة فيه فقل إنك لا تملكها الآن، ولا تخمّن، ولا تعرض بيانات أي طالب آخر."""
