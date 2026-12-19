
import re


class IntentDetector:

    def detect(self, message):
        text = message.lower()

        if re.search(
            r"\b(selam|merhaba|hey|günaydın)\b",
            text
        ):
            return "greeting"

        if any(x in text for x in [
            "internette ara",
            "internetten araştır",
            "güncel",
            "son haber",
            "bugün",
            "şu an",
            "son sürüm"
        ]):
            return "research"

        if any(x in text for x in [
            "kod yaz",
            "python",
            "javascript",
            "programla",
            "fonksiyon"
        ]):
            return "coding"

        if any(x in text for x in [
            "hesapla",
            "kaç eder",
            "matematik",
            "topla",
            "çıkar"
        ]):
            return "calculation"

        if any(x in text for x in [
            "nedir",
            "nasıl çalışır",
            "neden",
            "açıkla",
            "anlat"
        ]):
            return "explanation"

        return "general"
