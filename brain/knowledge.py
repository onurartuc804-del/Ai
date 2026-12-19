class KnowledgeEngine:

    def __init__(self, memory=None):
        self.memory = memory

    def get_context(self, user_id):

        if self.memory is None:
            return []

        try:
            return self.memory.get_history(user_id, limit=10)
        except Exception:
            return []
