
import json
import os

MEMORY_FILE = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "memory",
    "conversations.json"
)


def load_memory():
    if not os.path.exists(MEMORY_FILE):
        return {}

    try:
        with open(
            MEMORY_FILE,
            "r",
            encoding="utf-8"
        ) as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return {}


def save_message(session_id, role, message):
    data = load_memory()

    if session_id not in data:
        data[session_id] = []

    data[session_id].append({
        "role": role,
        "message": message
    })

    data[session_id] = data[session_id][-30:]

    os.makedirs(
        os.path.dirname(MEMORY_FILE),
        exist_ok=True
    )

    with open(
        MEMORY_FILE,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=2
        )


def get_history(session_id):
    return load_memory().get(session_id, [])
