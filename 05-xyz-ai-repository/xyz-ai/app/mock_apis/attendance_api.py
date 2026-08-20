"""
attendance_api.py
------------------
Pretend REST endpoints for attendance. Every function here represents an API
call XYZ AI would make to the real School ERP (e.g. GET /attendance/{id}).

IMPORTANT: These functions do NOT check permissions. They trust whoever calls
them. Permission checking happens one layer up, in core/rbac.py, BEFORE these
functions are ever called. This mirrors real-world API design: the API itself
enforces auth via tokens, and our "tool layer" (rbac.py) is what decides
whether XYZ AI is even allowed to call it for this user.
"""

from .mock_db import ATTENDANCE, STUDENTS


def get_attendance_percentage(student_id: str) -> dict:
    """Returns overall attendance % for one student."""
    records = ATTENDANCE.get(student_id)
    if records is None:
        return {"error": f"No attendance records found for student_id={student_id}"}

    total_days = len(records)
    present_days = sum(1 for status in records.values() if status == "present")
    percentage = round((present_days / total_days) * 100, 1) if total_days else 0.0

    return {
        "student_id": student_id,
        "student_name": STUDENTS.get(student_id, {}).get("name", "Unknown"),
        "present_days": present_days,
        "total_days": total_days,
        "attendance_percentage": percentage,
    }


def get_recent_attendance(student_id: str, days: int = 5) -> dict:
    """Returns the most recent N days of attendance for one student."""
    records = ATTENDANCE.get(student_id)
    if records is None:
        return {"error": f"No attendance records found for student_id={student_id}"}

    sorted_dates = sorted(records.keys(), reverse=True)[:days]
    recent = {date: records[date] for date in sorted(sorted_dates)}

    return {
        "student_id": student_id,
        "student_name": STUDENTS.get(student_id, {}).get("name", "Unknown"),
        "recent_attendance": recent,
    }


def mark_attendance(student_id: str, date: str, status: str) -> dict:
    """Teacher-only action: mark a student present/absent for a given date."""
    if student_id not in STUDENTS:
        return {"error": f"No such student_id={student_id}"}
    if status not in ("present", "absent"):
        return {"error": f"Invalid status '{status}', must be 'present' or 'absent'"}

    ATTENDANCE.setdefault(student_id, {})[date] = status
    return {
        "success": True,
        "student_id": student_id,
        "student_name": STUDENTS[student_id]["name"],
        "date": date,
        "status": status,
    }


def get_class_attendance_summary(class_name: str) -> dict:
    """Principal-only analytics: attendance % across an entire class."""
    class_students = [s for s in STUDENTS.values() if s["class"] == class_name]
    if not class_students:
        return {"error": f"No students found in class {class_name}"}

    percentages = []
    per_student = []
    for student in class_students:
        result = get_attendance_percentage(student["student_id"])
        percentages.append(result["attendance_percentage"])
        per_student.append(result)

    return {
        "class": class_name,
        "class_average_percentage": round(sum(percentages) / len(percentages), 1),
        "student_count": len(class_students),
        "per_student": per_student,
    }


def get_school_wide_attendance_summary() -> dict:
    """Principal-only analytics: attendance % across the whole school."""
    all_results = [get_attendance_percentage(sid) for sid in STUDENTS.keys()]
    percentages = [r["attendance_percentage"] for r in all_results]

    return {
        "school_average_percentage": round(sum(percentages) / len(percentages), 1) if percentages else 0.0,
        "student_count": len(all_results),
        "per_student": all_results,
    }
