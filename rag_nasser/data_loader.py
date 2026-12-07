# data_loader.py
# الخطوة 1: تجهيز البيانات - نحول ملفات JSON إلى "Documents" يفهمها LangChain
# كل سؤال/جواب أو معلومة عن الطالب تصير قطعة نص مستقلة (chunk)

import json
from langchain_core.documents import Document


def load_qa_documents(qa_file_path: str) -> list[Document]:
    """
    يقرأ ملف الأسئلة والأجوبة العامة (qa_data.json)
    ويحول كل سؤال/جواب إلى Document مستقل.
    """
    with open(qa_file_path, "r", encoding="utf-8") as f:
        qa_list = json.load(f)

    documents = []
    for item in qa_list:
        # ندمج السؤال والجواب بنفس النص عشان البحث الدلالي يشتغل صح
        content = f"السؤال: {item['question']}\nالجواب: {item['answer']}"
        doc = Document(
            page_content=content,
            metadata={"source": "qa_general", "question": item["question"]},
        )
        documents.append(doc)

    return documents


def load_student_documents(student_file_path: str) -> list[Document]:
    """
    يقرأ ملف بيانات الطالب التجريبية (student_mock_data.json)
    ويحول كل معلومة (الساعات، الجدول، إلخ) إلى Document مستقل.
    """
    with open(student_file_path, "r", encoding="utf-8") as f:
        student = json.load(f)

    documents = []

    # معلومة عامة عن الطالب (الساعات المتبقية، المعدل، التخرج)
    general_info = (
        f"اسم الطالب: {student['name']}\n"
        f"التخصص: {student['major']}\n"
        f"المستوى: {student['level']}\n"
        f"الساعات المكتملة: {student['completed_hours']} من {student['total_required_hours']}\n"
        f"الساعات المتبقية للتخرج: {student['remaining_hours']}\n"
        f"المعدل التراكمي: {student['gpa']}\n"
        f"التخرج المتوقع: {student['expected_graduation']}"
    )
    documents.append(
        Document(
            page_content=general_info,
            metadata={"source": "student_profile", "student_id": student["student_id"]},
        )
    )

    # كل مادة بجدول الطالب تصير Document مستقل (عشان لما يسأل عن مادة معينة نلقاها بسرعة)
    for course in student["schedule"]:
        course_info = (
            f"المادة: {course['course_name']} ({course['course_code']})\n"
            f"اليوم: {course['day']}\n"
            f"الوقت: {course['time']}\n"
            f"القاعة: {course['classroom']}"
        )
        documents.append(
            Document(
                page_content=course_info,
                metadata={
                    "source": "student_schedule",
                    "course_code": course["course_code"],
                    "student_id": student["student_id"],
                },
            )
        )

    return documents


if __name__ == "__main__":
    # اختبار سريع: تأكد إن الملفات تتحول صح قبل لا نكمل
    qa_docs = load_qa_documents("qa_data.json")
    student_docs = load_student_documents("student_mock_data.json")

    print(f"عدد أسئلة/أجوبة عامة: {len(qa_docs)}")
    print(f"عدد معلومات الطالب: {len(student_docs)}")
    print("\n--- مثال على Document عام ---")
    print(qa_docs[0].page_content)
    print("\n--- مثال على Document خاص بالطالب ---")
    print(student_docs[1].page_content)
