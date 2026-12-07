# build_index.py
# الخطوة 2 و 3: نحول النصوص لتمثيل رقمي (Embeddings) ونخزنها بقاعدة متجهات (FAISS)
# هذا الملف نشغله مرة وحدة (أو كل ما تتحدث البيانات) عشان نبني "الفهرس" (index)

import os
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

from data_loader import load_qa_documents, load_student_documents

# نستخدم نموذج تضمين مجاني يدعم العربي بشكل جيد
EMBEDDING_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

# تعديل بسيط: مسارات مطلقة حتى يعمل الملف من أي مجلد (كان يعتمد على المجلد الحالي)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INDEX_SAVE_PATH = os.path.join(BASE_DIR, "faiss_index")


def build_and_save_index():
    print("جاري تحميل البيانات...")
    qa_docs = load_qa_documents(os.path.join(BASE_DIR, "qa_data.json"))
    student_docs = load_student_documents(os.path.join(BASE_DIR, "student_mock_data.json"))
    all_documents = qa_docs + student_docs
    print(f"إجمالي عدد المستندات: {len(all_documents)}")

    print("جاري تحميل نموذج التضمين (أول مرة قد تاخذ وقت لتحميل النموذج)...")
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL_NAME)

    print("جاري بناء قاعدة المتجهات (FAISS)...")
    vector_store = FAISS.from_documents(all_documents, embeddings)

    vector_store.save_local(INDEX_SAVE_PATH)
    print(f"تم حفظ الفهرس بنجاح في مجلد: {INDEX_SAVE_PATH}")


if __name__ == "__main__":
    build_and_save_index()
