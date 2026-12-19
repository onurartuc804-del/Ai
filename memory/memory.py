
import os
import json
import threading

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MEMORY_DIR = os.path.join(BASE_DIR, "memory_data")
MEMORY_FILE = os.path.join(MEMORY_DIR, "conversations.json")

os.makedirs(MEMORY_DIR, exist_ok=True)

_lock = threading.Lock()


def load_memory():
    """Kayıtlı konuşmaları yükle."""
    with _lock:
        if not os.path.exists(MEMORY_FILE):
            return {}

        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)
                return data if isinstance(data, dict) else {}
        except (json.JSONDecodeError, OSError):
            return {}


def save_memory(data):
    """Konuşmaları güvenli şekilde kaydet."""
    if not isinstance(data, dict):
        raise ValueError("Memory verisi dict olmalıdır.")

    with _lock:
        os.makedirs(MEMORY_DIR, exist_ok=True)

        temp_file = MEMORY_FILE + ".tmp"

        with open(temp_file, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)

        os.replace(temp_file, MEMORY_FILE)


def add_message(user_id, role, content):
    """Yeni mesaj ekle."""
    if not user_id or role not in ("user", "assistant"):
        return False

    if not isinstance(content, str) or not content.strip():
        return False

    data = load_memory()

    user_id = str(user_id)

    if user_id not in data:
        data[user_id] = []

    data[user_id].append({
        "role": role,
        "content": content.strip()
    })

    # Son 100 mesajı sakla.
    data[user_id] = data[user_id][-100:]

    save_memory(data)
    return True


def get_history(user_id, limit=20):
    """Önceki konuşmaları getir."""
    data = load_memory()

    history = data.get(str(user_id), [])

    return history[-limit:]


def clear_memory(user_id):
    """Bir kullanıcının konuşma hafızasını temizle."""
    data = load_memory()

    user_id = str(user_id)

    if user_id in data:
        del data[user_id]
        save_memory(data)
        return True

    return False
