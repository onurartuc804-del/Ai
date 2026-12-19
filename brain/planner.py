class Planner:

    def create_plan(self, intent):
        plans = {
            "research": [
                "Soruyu analiz et",
                "İnternette araştır",
                "Kaynakları incele",
                "Bilgileri karşılaştır",
                "Cevabı hazırla"
            ],
            "coding": [
                "İsteği anla",
                "Kod yapısını belirle",
                "Kodu oluştur",
                "Kodu kontrol et"
            ],
            "calculation": [
                "İşlemi belirle",
                "Hesapla",
                "Sonucu kontrol et"
            ],
            "explanation": [
                "Konuyu analiz et",
                "Önemli bilgileri belirle",
                "Açıklama oluştur"
            ]
        }

        return plans.get(intent, [
            "Mesajı analiz et",
            "Uygun cevap yöntemini seç",
            "Cevabı oluştur",
            "Cevabı kontrol et"
        ])
