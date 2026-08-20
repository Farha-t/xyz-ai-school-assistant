"""
users_api.py
------------
Pretend REST endpoints for identity + relationships. This is how XYZ AI knows
"which student does THIS parent's 'my child' refer to", or "which class does
THIS teacher teach" — without ever trusting the user's own claims about who
they are (a user could type "I am the principal", but their role always comes
from this lookup, never from their message).
"""

from .mock_db import USERS, STUDENTS


def get_user(user_id: str) -> dict:
    """Look up a logged-in user's identity + role. This is the source of truth
    for role — never derived from anything the user types in chat."""
    user = USERS.get(user_id)
    if user is None:
        return {"error": f"No such user_id={user_id}"}
    return user


def get_children_of_parent(user_id: str) -> dict:
    """Returns the student(s) linked to a parent account."""
    user = USERS.get(user_id)
    if user is None or user.get("role") != "parent":
        return {"error": "Not a valid parent user_id"}

    children = [STUDENTS[sid] for sid in user.get("linked_student_ids", []) if sid in STUDENTS]
    return {"parent_id": user_id, "children": children}


def get_classes_of_teacher(user_id: str) -> dict:
    """Returns the class(es) a teacher is authorized to manage."""
    user = USERS.get(user_id)
    if user is None or user.get("role") != "teacher":
        return {"error": "Not a valid teacher user_id"}
    return {"teacher_id": user_id, "classes": user.get("teaches_classes", [])}


def find_student_by_name(name: str) -> dict:
    """Helper: teacher says 'mark Rahul absent' -> resolve name to student_id."""
    matches = [s for s in STUDENTS.values() if s["name"].lower().startswith(name.lower())]
    if not matches:
        return {"error": f"No student found matching '{name}'"}
    if len(matches) > 1:
        return {"error": f"Multiple students match '{name}'", "candidates": matches}
    return matches[0]
