class ContextManager:

    def __init__(self, max_messages=12):
        self.max_messages = max_messages
        self.sessions = {}

    def add(self, user_id, role, content):
        history = self.sessions.setdefault(user_id, [])

        history.append({
            "role": role,
            "content": content
        })

        self.sessions[user_id] = history[-self.max_messages:]

    def get(self, user_id):
        return self.sessions.get(user_id, [])

    def clear(self, user_id):
        self.sessions.pop(user_id, None)
