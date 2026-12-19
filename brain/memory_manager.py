from memory.memory import add_message, get_history


class MemoryManager:

    def save(self, user_id, role, content):

        return add_message(
            user_id,
            role,
            content
        )

    def get(self, user_id):

        return get_history(
            user_id,
            limit=12
        )
