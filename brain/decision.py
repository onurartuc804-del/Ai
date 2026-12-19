class DecisionEngine:

    def choose(self, intent):

        if intent == "greeting":
            return "direct"

        if intent == "research":
            return "web"

        if intent == "coding":
            return "transformer"

        if intent == "calculation":
            return "calculation"

        if intent in ("chat", "explanation", "general"):
            return "transformer"

        return "transformer"
