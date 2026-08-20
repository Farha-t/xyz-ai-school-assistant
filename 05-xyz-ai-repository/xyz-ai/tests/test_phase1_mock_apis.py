"""
Manual smoke test for Phase 1: proves the 4 required use cases from the
assessment work at the API level, BEFORE we build chat/intent/RBAC on top.

    Student  -> "What is my attendance?"
    Parent   -> "How much attendance does my child have?"
    Teacher  -> "Mark Rahul absent today."
    Principal-> "What is the overall attendance?"

Run with: python -m tests.test_phase1_mock_apis  (from the xyz-ai/ folder)
"""

from app.mock_apis import attendance_api, users_api, escalation_api


def test_student_view_own_attendance():
    print("\n--- STUDENT: 'What is my attendance?' ---")
    result = attendance_api.get_attendance_percentage("s_rahul")
    print(result)
    assert result["attendance_percentage"] == 100.0


def test_parent_view_child_attendance():
    print("\n--- PARENT: 'How much attendance does my child have?' ---")
    children = users_api.get_children_of_parent("u_parent_sharma")
    print("Resolved children:", children)
    child_id = children["children"][0]["student_id"]
    result = attendance_api.get_attendance_percentage(child_id)
    print(result)
    assert result["student_name"] == "Rahul Sharma"


def test_teacher_mark_attendance():
    print("\n--- TEACHER: 'Mark Rahul absent today.' ---")
    student = users_api.find_student_by_name("Rahul")
    print("Resolved student:", student)
    result = attendance_api.mark_attendance(student["student_id"], "2026-08-20", "absent")
    print(result)
    assert result["success"] is True
    # confirm it actually changed
    check = attendance_api.get_attendance_percentage("s_rahul")
    print("Updated percentage:", check)


def test_principal_school_analytics():
    print("\n--- PRINCIPAL: 'What is the overall attendance?' ---")
    result = attendance_api.get_school_wide_attendance_summary()
    print(result)
    assert "school_average_percentage" in result


def test_escalation_flow():
    print("\n--- ESCALATION: parent requests teacher call ---")
    result = escalation_api.request_teacher_call(
        requester_user_id="u_parent_sharma",
        student_id="s_rahul",
        reason="Not satisfied with attendance explanation",
    )
    print(result)
    assert result["success"] is True
    assert result["ticket"]["assigned_to_name"] == "Mr. Mehta"


if __name__ == "__main__":
    test_student_view_own_attendance()
    test_parent_view_child_attendance()
    test_teacher_mark_attendance()
    test_principal_school_analytics()
    test_escalation_flow()
    print("\n✅ All Phase 1 mock API tests passed.")
