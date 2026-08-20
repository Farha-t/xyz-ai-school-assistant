"""
intent_detector.py
-------------------
Turns a natural-language message into a structured intent, using simple
keyword/pattern rules - NOT a paid LLM API. This keeps the whole project
free to run, and (as a bonus) makes behavior 100% predictable, which is
exactly what you want for a security-sensitive system like this one.

This is intentionally simple for Phase 2. It's easy to extend later:
add new keyword lists, or swap this file's internals for spaCy/a local
Ollama model, WITHOUT changing rbac.py or the mock APIs at all - that's
the benefit of keeping these layers separate.

Every intent name here must exactly match a key used in rbac.PERMISSIONS.
"""

import re

# Each intent maps to a list of trigger phrases/keywords. We check if ANY
# of them appear in the (lowercased) message.
INTENT_KEYWORDS = {
    "view_own_attendance": ["my attendance", "how much attendance do i have", "am i present", "my present"],
    "view_child_attendance": ["my child", "my kid", "my son", "my daughter", "child's attendance", "child attendance"],
    "mark_attendance": ["mark", "attendance for", "mark absent", "mark present"],
    "view_class_attendance": ["class attendance", "attendance for class", "how is class"],
    "view_school_attendance": ["overall attendance", "school attendance", "school-wide", "school wide"],
    "escalate_teacher": ["talk to teacher", "speak to teacher", "contact teacher", "call teacher", "not satisfied"],
    "escalate_management": ["contact school management", "talk to principal", "school management", "contact management"],
    "greeting": ["hi", "hello", "hey", "good morning", "good afternoon"],
}


def detect_intent(message: str) -> str:
    """Returns the best-matching intent name, or 'unknown' if nothing matches."""
    text = message.lower().strip()

    for intent, keywords in INTENT_KEYWORDS.items():
        for kw in keywords:
            if kw in text:
                return intent

    return "unknown"


def extract_student_name(message: str) -> str:
    """
    Very simple name extraction for teacher commands like:
    'Mark Rahul absent today' -> 'Rahul'

    Looks for the word right after 'mark', since that's our teacher command
    pattern. This is deliberately simple (Phase 2) - a production system
    would use proper NLU/NER here.
    """
    match = re.search(r"mark\s+(\w+)", message, re.IGNORECASE)
    if match:
        return match.group(1)
    return None


def extract_attendance_status(message: str) -> str:
    """'Mark Rahul absent today' -> 'absent'. Defaults to 'present' if unclear."""
    text = message.lower()
    if "absent" in text:
        return "absent"
    if "present" in text:
        return "present"
    return None


def extract_class_name(message: str) -> str:
    """
    Looks for a simple class pattern like '8B' or 'class 8B' in the message.
    """
    match = re.search(r"\b(\d{1,2}[A-Za-z])\b", message)
    if match:
        return match.group(1).upper()
    return None
