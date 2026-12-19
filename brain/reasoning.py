class ReasoningEngine:

    def analyze(self, message, intent, history):

        context = ""

        if history:
            context = "\n".join(
                f"{item['role']}: {item['content']}"
                for item in history[-6:]
            )

        return {
            "message": message,
            "intent": intent,
            "context": context,
            "instructions": self.get_instructions(intent)
        }

    def get_instructions(self, intent):

        instructions = {
            "greeting": "Doğal, kısa ve samimi selamlaş.",
            "chat": "Doğal bir sohbet gerçekleştir.",
            "research": "Güncel bilgileri kaynaklarla destekle.",
            "coding": "Çalışabilir, açıklamalı kod üret.",
            "calculation": "İşlemi doğru hesapla.",
            "explanation": "Konuyu anlaşılır biçimde açıkla.",
            "general": "Kullanıcının isteğini doğru anlayıp cevapla."
        }

        return instructions.get(intent, instructions["general"])
