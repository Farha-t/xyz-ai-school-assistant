"""
persona_manager.py
-------------------
XYZ AI must NOT sound identical to every user - the spec defines 4 distinct
personas. This file is the single place that owns "how XYZ AI talks" for
each role, so tone changes never leak into rbac.py or the mock APIs.

Each persona has:
    - a name/description (for logging/debugging, matches the spec's wording)
    - a greeting template
    - phrasing style used by the dialogue manager when building responses
"""

PERSONAS = {
    "student": {
        "label": "Friendly and supportive Academic Assistant",
        "greeting": "Hey {name}! 👋 How can I help you today?",
        "tone": "casual_encouraging",
    },
    "parent": {
        "label": "Caring and patient Parent Support Assistant",
        "greeting": "Hello {name}, it's good to hear from you. How can I help with your child today?",
        "tone": "warm_reassuring",
    },
    "teacher": {
        "label": "Professional Teaching Assistant",
        "greeting": "Hello {name}. Ready to assist with your class.",
        "tone": "professional_efficient",
    },
    "principal": {
        "label": "Professional Management Assistant",
        "greeting": "Good day, {name}. How can I assist with school administration today?",
        "tone": "professional_formal",
    },
}


def get_persona(role: str) -> dict:
    """Returns the persona config for a role, defaulting to a neutral one if unknown."""
    return PERSONAS.get(role, {
        "label": "General Assistant",
        "greeting": "Hello, how can I help you?",
        "tone": "neutral",
    })


def build_greeting(role: str, name: str) -> str:
    persona = get_persona(role)
    return persona["greeting"].format(name=name)
