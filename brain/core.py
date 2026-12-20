
from brain.inent import IntentDetector
from brain.planner import Planner
from brain.decision import DecisionEngine
from brain.reasoning import ReasoningEngine
from brain.self_check import SelfCheck


class AIBrain:

    def __init__(
        self,
        generator,
        research_engine,
        memory_manager
    ):
        self.generator = generator
        self.research = research_engine
        self.memory = memory_manager

        self.intent = IntentDetector()
        self.planner = Planner()
        self.decision = DecisionEngine()
        self.reasoning = ReasoningEngine()
        self.checker = SelfCheck()

    def process(
        self,
        user_id,
        message,
        force_search=False
    ):
        message = message.strip()

        if not message:
            return "Bir mesaj yazmalısın."

        history = self.memory.get(user_id)

        intent = self.intent.detect(message)

        if force_search:
            intent = "research"

        if intent == "greeting":
            answer = "Merhaba! Sana nasıl yardımcı olabilirim?"

        else:
            analysis = self.reasoning.analyze(
                message,
                intent,
                history
            )

            plan = self.planner.create_plan(intent)

            research_text = ""

            if self.decision.choose(intent) == "web":
                try:
                    research_data = self.research.search(message)

                    research_text = self.research.format(
                        research_data
                    )

                except Exception as exc:
                    answer = (
                        f"İnternet araştırması yapılamadı: {exc}"
                    )
                    self._save(user_id, message, answer)
                    return answer

            prompt = f"""
Sen yardımcı bir yapay zekâsın.

Amaç:
{intent}

Plan:
{plan}

Önceki konuşma:
{analysis['context']}

Kullanıcının mesajı:
{message}

Araştırma sonuçları:
{research_text}

Kaynaklarda olmayan güncel bilgileri uydurma.
Doğal ve anlaşılır cevap ver.
"""

            answer = self.generator(prompt)

        if not self.checker.check(answer):
            answer = "Şu anda düzgün bir cevap oluşturamadım."

        self._save(user_id, message, answer)

        return answer

    def _save(self, user_id, message, answer):
        self.memory.save(user_id, "user", message)
        self.memory.save(user_id, "assistant", answer)
