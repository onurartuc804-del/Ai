from brain.intent import IntentDetector
from brain.context import ContextManager
from brain.planner import Planner
from brain.decision import DecisionEngine
from brain.reasoning import ReasoningEngine
from brain.response import ResponseStrategy
from brain.self_check import SelfCheck


class AIBrain:

    def __init__(
        self,
        generator=None,
        research_engine=None,
        memory_manager=None
    ):

        self.generator = generator
        self.research_engine = research_engine
        self.memory_manager = memory_manager

        self.intent = IntentDetector()
        self.context = ContextManager()
        self.planner = Planner()
        self.decision = DecisionEngine()
        self.reasoning = ReasoningEngine()
        self.response = ResponseStrategy()
        self.checker = SelfCheck()

    def process(self, user_id, message):

        message = message.strip()

        if not message:
            return "Bir mesaj yazmalısın."

        # 1. Hafızayı al
        history = []

        if self.memory_manager:
            history = self.memory_manager.get(user_id)

        # 2. Mesajı anla
        intent = self.intent.detect(message)

        # 3. Selamlaşma
        if intent == "greeting":
            answer = (
                "Selam! Nasılsın? "
                "Bugün sana nasıl yardımcı olabilirim?"
            )

            self._save(user_id, message, answer)
            return answer

        # 4. Karar ver
        method = self.decision.choose(intent)

        # 5. Plan oluştur
        plan = self.planner.create_plan(intent, message)

        # 6. Akıl yürütme
        analysis = self.reasoning.analyze(
            message,
            intent,
            history
        )

        analysis["plan"] = plan

        # 7. İnternette araştır
        research_text = None

        if method == "web" and self.research_engine:

            research_data = self.research_engine.search(message)

            if research_data["success"]:
                research_text = (
                    self.research_engine.format_results(
                        research_data
                    )
                )

        # 8. Cevap oluştur
        if self.generator is None:
            answer = (
                "Beyin sistemi çalışıyor ancak Transformer "
                "cevap üreticisi henüz bağlanmamış."
            )
        else:
            prompt = self.response.create_prompt(
                analysis,
                research_text
            )

            answer = self.generator(prompt)

        # 9. Cevabı kontrol et
        if not self.checker.check(answer, message):
            answer = "Bu soruya düzgün bir cevap oluşturamadım."

        # 10. Hafızaya kaydet
        self._save(user_id, message, answer)

        return answer

    def _save(self, user_id, message, answer):

        if self.memory_manager:
            self.memory_manager.save(
                user_id,
                "user",
                message
            )

            self.memory_manager.save(
                user_id,
                "assistant",
                answer
            )
