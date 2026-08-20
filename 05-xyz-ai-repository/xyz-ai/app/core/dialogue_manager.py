"""
dialogue_manager.py
--------------------
This is XYZ AI's "brain" - the orchestrator that every chat message flows
through. It does NOT talk to the database directly, and it does NOT decide
permissions itself - it delegates to the specialist files we already built:

    1. users_api.get_user()       -> who is this, really? (never trust the message)
    2. intent_detector.detect_intent() -> what do they want?
    3. rbac.check_permission()    -> are they ALLOWED to have it?
    4. mock_apis.attendance_api / escalation_api -> actually do it
    5. persona_manager             -> phrase the response in the right voice

This ordering is the whole security model of the project: intent is
detected BEFORE permission is checked, and permission is checked BEFORE
any data is touched. No step can be skipped or reordered.
"""

from app.mock_apis import users_api, attendance_api, escalation_api
from app.core import rbac, intent_detector
from app.personas import persona_manager


def handle_message(user_id: str, message: str) -> dict:
    """
    Main entry point. Takes a raw chat message from a logged-in user and
    returns a structured response.

    Returns: {"reply": str, "intent": str, "allowed": bool, "role": str}
    """
    # Step 1: who is this, for real? (from mock_db, never from the message)
    user = users_api.get_user(user_id)
    if "error" in user:
        return {"reply": "Sorry, I couldn't verify your account. Please log in again.",
                "intent": None, "allowed": False, "role": None}

    role = user["role"]
    name = user["name"]

    # Step 2: what do they want?
    intent = intent_detector.detect_intent(message)

    if intent == "unknown":
        return {"reply": "I'm not sure I understood that. Could you rephrase your question?",
                "intent": intent, "allowed": False, "role": role}

    if intent == "greeting":
        return {"reply": persona_manager.build_greeting(role, name),
                "intent": intent, "allowed": True, "role": role}

    # Step 3 + 4 differ slightly per intent, because each needs different
    # target info (whose attendance? which class?) before we can even ask
    # RBAC the right question. But RBAC is ALWAYS checked before the mock
    # API call - that line never moves.

    if intent == "view_own_attendance":
        target_student_id = user.get("student_id")
        permission = rbac.check_permission(user_id, intent, target_student_id=target_student_id)
        if not permission["allowed"]:
            return _denied(permission, role)
        data = attendance_api.get_attendance_percentage(target_student_id)
        reply = (f"Sure {name}, let me check that for you. You currently have "
                 f"{data['attendance_percentage']}% attendance "
                 f"({data['present_days']}/{data['total_days']} days present).")
        return {"reply": reply, "intent": intent, "allowed": True, "role": role, "data": data}

    if intent == "view_child_attendance":
        children = users_api.get_children_of_parent(user_id).get("children", [])
        if not children:
            return {"reply": "I couldn't find a child linked to your account.",
                     "intent": intent, "allowed": False, "role": role}
        target_student_id = children[0]["student_id"]  # Phase 2: first/only child; multi-child selection is a Phase 3 refinement
        permission = rbac.check_permission(user_id, intent, target_student_id=target_student_id)
        if not permission["allowed"]:
            return _denied(permission, role)
        data = attendance_api.get_attendance_percentage(target_student_id)
        reply = (f"Sure, let me check that for you. {data['student_name']} currently has "
                 f"{data['attendance_percentage']}% attendance. Would you like me to check "
                 f"his/her recent attendance too?")
        return {"reply": reply, "intent": intent, "allowed": True, "role": role, "data": data}

    if intent == "mark_attendance":
        student_name = intent_detector.extract_student_name(message)
        status = intent_detector.extract_attendance_status(message)
        if not student_name or not status:
            return {"reply": "Please specify the student name and whether to mark present or absent.",
                     "intent": intent, "allowed": False, "role": role}
        student_lookup = users_api.find_student_by_name(student_name)
        if "error" in student_lookup:
            return {"reply": student_lookup["error"], "intent": intent, "allowed": False, "role": role}

        target_student_id = student_lookup["student_id"]
        target_class = student_lookup["class"]
        permission = rbac.check_permission(user_id, intent, target_student_id=target_student_id, target_class=target_class)
        if not permission["allowed"]:
            return _denied(permission, role)

        import datetime
        today = datetime.date.today().isoformat()
        data = attendance_api.mark_attendance(target_student_id, today, status)
        reply = f"Done. I've marked {data['student_name']} as {data['status']} for {data['date']}."
        return {"reply": reply, "intent": intent, "allowed": True, "role": role, "data": data}

    if intent == "view_school_attendance":
        permission = rbac.check_permission(user_id, intent)
        if not permission["allowed"]:
            return _denied(permission, role)
        data = attendance_api.get_school_wide_attendance_summary()
        reply = (f"The overall school attendance is currently {data['school_average_percentage']}% "
                 f"across {data['student_count']} students.")
        return {"reply": reply, "intent": intent, "allowed": True, "role": role, "data": data}

    if intent in ("escalate_teacher", "escalate_management"):
        permission = rbac.check_permission(user_id, intent)
        if not permission["allowed"]:
            return _denied(permission, role)

        if intent == "escalate_teacher":
            student_id = user.get("student_id") or (
                users_api.get_children_of_parent(user_id).get("children", [{}])[0].get("student_id")
            )
            reply = ("Of course. I can connect you with the teacher. "
                     "Would you like me to request a call now? (reply 'yes' to confirm)")
            return {"reply": reply, "intent": intent, "allowed": True, "role": role,
                     "pending_confirmation": "teacher_call", "target_student_id": student_id}
        else:
            reply = ("I can help you reach school management. "
                     "Would you like me to submit that request now? (reply 'yes' to confirm)")
            return {"reply": reply, "intent": intent, "allowed": True, "role": role,
                     "pending_confirmation": "management_contact"}

    return {"reply": "Sorry, I'm not able to help with that yet.", "intent": intent, "allowed": False, "role": role}


def confirm_escalation(user_id: str, pending_type: str, target_student_id: str = None, reason: str = "") -> dict:
    """
    Called AFTER the user says 'yes' to an escalation offer. This is kept
    separate from handle_message() on purpose: XYZ AI must NEVER claim a
    human was contacted based on the AI's own text generation - only after
    this function calls the real (mock) escalation API and gets success=True
    back do we tell the user it worked.
    """
    if pending_type == "teacher_call":
        result = escalation_api.request_teacher_call(user_id, target_student_id, reason)
    else:
        result = escalation_api.request_management_contact(user_id, reason)

    if result.get("success"):
        return {"reply": f"Your request has been submitted to {result['ticket']['assigned_to_name']}.", "success": True}
    return {"reply": "Sorry, I couldn't submit that request right now. Please try again.", "success": False}


def _denied(permission: dict, role: str) -> dict:
    return {
        "reply": f"Sorry, I can't do that. {permission['reason']}",
        "intent": None,
        "allowed": False,
        "role": role,
    }
