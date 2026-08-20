"""
escalation_api.py
------------------
Simulates submitting a real support/call request to a teacher or school
management. XYZ AI must NEVER claim a human was contacted unless this
function actually returns success — see core/dialogue_manager.py where this
rule is enforced.
"""

import uuid
from datetime import datetime

from .mock_db import SUPPORT_REQUESTS, USERS


def request_teacher_call(requester_user_id: str, student_id: str, reason: str = "") -> dict:
    """Submit a mock call request to the student's class teacher."""
    from .mock_db import STUDENTS

    student = STUDENTS.get(student_id)
    if student is None:
        return {"error": f"No such student_id={student_id}"}

    teacher_id = student.get("class_teacher_id")
    teacher = USERS.get(teacher_id, {})

    ticket = {
        "ticket_id": str(uuid.uuid4())[:8],
        "type": "teacher_call",
        "requester_user_id": requester_user_id,
        "student_id": student_id,
        "assigned_to": teacher_id,
        "assigned_to_name": teacher.get("name", "Unknown Teacher"),
        "reason": reason,
        "status": "submitted",
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    SUPPORT_REQUESTS.append(ticket)
    return {"success": True, "ticket": ticket}


def request_management_contact(requester_user_id: str, reason: str = "") -> dict:
    """Submit a mock support request to school management/principal."""
    ticket = {
        "ticket_id": str(uuid.uuid4())[:8],
        "type": "management_contact",
        "requester_user_id": requester_user_id,
        "assigned_to": "u_principal_rao",
        "assigned_to_name": USERS.get("u_principal_rao", {}).get("name", "School Management"),
        "reason": reason,
        "status": "submitted",
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    SUPPORT_REQUESTS.append(ticket)
    return {"success": True, "ticket": ticket}
