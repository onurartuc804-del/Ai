class ResearchEngine:

    def __init__(self, search_function=None):
        self.search_function = search_function

    def search(self, query):

        if self.search_function is None:
            return {
                "success": False,
                "results": [],
                "error": "Arama sistemi bağlanmamış."
            }

        try:
            results = self.search_function(query)

            return {
                "success": True,
                "results": results
            }

        except Exception as error:
            return {
                "success": False,
                "results": [],
                "error": str(error)
            }

    def format_results(self, data):

        if not data["success"]:
            return "İnternet araştırması yapılamadı."

        output = []

        for item in data["results"]:
            title = item.get("title", "Başlıksız")
            content = item.get("content", "")
            url = item.get("url", "")

            output.append(
                f"Başlık: {title}\n"
                f"Bilgi: {content}\n"
                f"Kaynak: {url}"
            )

        return "\n\n".join(output)
