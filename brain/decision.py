class DecisionEngine:

    def choose(self, intent):

        if intent == "research":
            return "web"

        return "transformer"
