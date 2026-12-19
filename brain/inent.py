import re

class IntentDetector:

    def detect(self, message):
        text = message.lower().strip()

        if re.search(r"^(selam|merhaba|hey|sa|günaydın|iyi akşamlar)\b", text):
            return "greeting"

        if any(x in text for x in [
            "nasılsın", "ne yapıyorsun", "naber"
        ]):
            return "chat"

        if any(x in text for x in [
            "internette ara", "internetten araştır",
            "güncel", "son haberler", "bugün",
            "en yeni", "şu an", "son sürüm"
        ]):
            return "research"

        if any(x in text for x in [
            "kod yaz", "python kodu", "javascript kodu",
            "programla", "fonksiyon oluştur"
        ]):
            return "coding"

        if any(x in text for x in [
            "hesapla", "kaç eder", "matematik",
            "topla", "çıkar", "çarp", "böl"
        ]):
            return "calculation"

        if any(x in text for x in [
            "nedir", "nasıl çalışır", "neden",
            "açıkla", "anlat"
        ]):
            return "explanation"

        return "general"
