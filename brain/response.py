class ResponseStrategy:

    def create_prompt(self, analysis, research=None):

        prompt = f"""
Sen yardımcı bir yapay zekâsın.

Kullanıcının mesajı:
{analysis['message']}

Mesajın amacı:
{analysis['intent']}

Konuşma bağlamı:
{analysis['context']}

Talimat:
{analysis['instructions']}
"""

        if research:
            prompt += f"""

İnternet araştırma sonuçları:
{research}

Araştırma sonuçlarını değerlendir.
Kaynaklarda bulunmayan bilgileri uydurma.
"""

        prompt += """

Kullanıcıya doğrudan, anlaşılır ve doğal cevap ver.
Gereksiz tekrar yapma.
"""

        return prompt
