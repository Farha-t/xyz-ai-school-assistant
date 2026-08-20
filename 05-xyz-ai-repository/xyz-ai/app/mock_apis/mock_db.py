"""
mock_db.py
-----------
This is a FAKE school database, kept in memory (a Python dict), standing in for
the real School ERP's database. In a real deployment, mock_apis/*.py would call
the actual ERP's REST APIs instead of reading this dict.

Keeping it separate like this means: when the real ERP team is ready, we only
need to rewrite the functions in attendance_api.py / users_api.py — nothing
about intent detection, personas, or RBAC has to change. That's the whole
point of a mock layer.
"""

# -----------------------------------------------------------------------
# USERS
# -----------------------------------------------------------------------
# Every person who can talk to XYZ AI. `role` drives which persona and which
# permissions apply. `linked_student_id` is how we know which child a parent
# is allowed to ask about (RBAC uses this).

USERS = {
    "u_student_rahul": {
        "user_id": "u_student_rahul",
        "name": "Rahul Sharma",
        "role": "student",
        "student_id": "s_rahul",
        "class": "8B",
    },
    "u_parent_sharma": {
        "user_id": "u_parent_sharma",
        "name": "Mrs. Sharma",
        "role": "parent",
        "linked_student_ids": ["s_rahul"],  # a parent can have multiple kids
    },
    "u_teacher_mehta": {
        "user_id": "u_teacher_mehta",
        "name": "Mr. Mehta",
        "role": "teacher",
        "teaches_classes": ["8B", "8C"],
    },
    "u_principal_rao": {
        "user_id": "u_principal_rao",
        "name": "Dr. Rao",
        "role": "principal",
    },
}

# -----------------------------------------------------------------------
# STUDENTS
# -----------------------------------------------------------------------
STUDENTS = {
    "s_rahul": {
        "student_id": "s_rahul",
        "name": "Rahul Sharma",
        "class": "8B",
        "class_teacher_id": "u_teacher_mehta",
    },
    "s_anita": {
        "student_id": "s_anita",
        "name": "Anita Verma",
        "class": "8B",
        "class_teacher_id": "u_teacher_mehta",
    },
}

# -----------------------------------------------------------------------
# ATTENDANCE
# -----------------------------------------------------------------------
# day-by-day attendance records. "present" / "absent".
ATTENDANCE = {
    "s_rahul": {
        "2026-08-18": "present",
        "2026-08-19": "present",
        "2026-08-20": "present",
    },
    "s_anita": {
        "2026-08-18": "present",
        "2026-08-19": "absent",
        "2026-08-20": "present",
    },
}

# -----------------------------------------------------------------------
# ESCALATION / SUPPORT REQUESTS
# -----------------------------------------------------------------------
# In-memory list simulating a "call/support request" ticketing system.
SUPPORT_REQUESTS = []
