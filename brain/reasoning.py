class ReasoningEngine:

    def analyze(self, message, intent, history):

        context = ""

        if history:
            context = "\n".join(
                f"{item['role']}: {item['content']}"
                for item in history[-8:]
            )

        return {
            "message": message,
            "intent": intent,
            "context": context
        }
