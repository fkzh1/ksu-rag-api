"""يسحب بيانات الطالب من الباك اند (FastAPI + MySQL) ويحوّلها لنص عربي مختصر للنموذج.

نرسل للنموذج الحقول اللازمة فقط، بدون الإيميل ولا الرقم الجامعي.
لو الباك اند طافي أو الطالب غير موجود نرجع None والشات بوت يكمل بدون بيانات شخصية.
"""
import logging

import requests

from . import config

log = logging.getLogger("student")

_MAX_ITEMS = 60  # سقف لعدد المقررات/الحصص عشان ما يطول الـ prompt


def _get(session: requests.Session, path: str):
    resp = session.get(f"{config.BACKEND_URL}{path}", timeout=config.BACKEND_TIMEOUT)
    if resp.status_code == 404:
        return None
    resp.raise_for_status()
    return resp.json()


def _get_optional(session: requests.Session, path: str):
    """للنقاط الاختيارية (مثل الجدول): أي فشل يعني نكمل بدونها."""
    try:
        return _get(session, path)
    except (requests.RequestException, ValueError) as e:
        log.warning("تعذر جلب %s: %s", path, e)
        return None


def format_student(summary: dict, courses=None, schedule=None) -> str | None:
    lines = []

    def add(label: str, key: str):
        value = summary.get(key)
        if value is not None:
            lines.append(f"{label}: {value}")

    add("الاسم", "name")
    add("التخصص", "major")
    add("المستوى الدراسي", "academic_level")
    add("المعدل التراكمي", "gpa")
    add("الساعات المكتملة", "completed_hours")
    add("الساعات المتبقية للتخرج", "remaining_hours")
    add("إجمالي ساعات الخطة", "total_hours")

    items = courses.get("courses") if isinstance(courses, dict) else courses
    if items:
        lines.append("المقررات:")
        for c in items[:_MAX_ITEMS]:
            parts = [f"{c.get('code', '')} {c.get('name', '')}".strip()]
            if c.get("hours") is not None:
                parts.append(f"{c['hours']} ساعات")
            if c.get("status"):
                parts.append(f"الحالة: {c['status']}")
            if c.get("grade"):
                parts.append(f"الدرجة: {c['grade']}")
            lines.append("- " + " | ".join(parts))

    sessions = schedule.get("schedule") if isinstance(schedule, dict) else schedule
    if sessions:
        lines.append("الجدول الدراسي:")
        for s in sessions[:_MAX_ITEMS]:
            name = s.get("course_name") or s.get("name") or ""
            code = s.get("course_code") or s.get("code") or ""
            parts = [f"{code} {name}".strip()]
            for label, key in (("اليوم", "day"), ("الوقت", "time"), ("القاعة", "classroom")):
                if s.get(key):
                    parts.append(f"{label}: {s[key]}")
            lines.append("- " + " | ".join(parts))

    return "\n".join(lines) if lines else None


def fetch_student_context(student_id: int) -> str | None:
    """يرجع نص بيانات الطالب، أو None لو الطالب غير موجود أو الباك اند ما رد."""
    try:
        with requests.Session() as session:
            summary = _get(session, f"/student/{student_id}/summary")
            if summary is None:
                log.warning("الطالب %s غير موجود في الباك اند", student_id)
                return None
            courses = _get_optional(session, f"/student/{student_id}/courses")
            # نقطة الجدول غير موجودة بالباك اند حالياً. لو أضافوها نقرأها تلقائياً.
            schedule = _get_optional(session, f"/student/{student_id}/schedule")
    except (requests.RequestException, ValueError) as e:
        log.warning("تعذر الاتصال بالباك اند (%s): %s", config.BACKEND_URL, e)
        return None
    return format_student(summary, courses, schedule)
