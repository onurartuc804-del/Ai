class ResearchEngine:

    def __init__(self, search_function):
        self.search_function = search_function

    def search(self, query):
        return self.search_function(query)

    def format(self, data):

        output = []

        if data.get("answer"):
            output.append(
                "Araştırma özeti:\n" + data["answer"]
            )

        for item in data.get("results", []):

            output.append(
                f"""
Başlık: {item.get('title', '')}

Bilgi:
{item.get('content', '')}

Kaynak:
{item.get('url', '')}
"""
            )

        return "\n\n".join(output)
