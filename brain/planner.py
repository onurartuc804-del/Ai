class Planner:

    def create_plan(self, intent, message):

        plans = {
            "greeting": [
                "Selamlaş",
                "Doğal bir sohbet başlat"
            ],

            "research": [
                "Araştırma konusunu belirle",
                "İnternetten kaynakları bul",
                "Kaynakları karşılaştır",
                "Sonuçları açıkla",
                "Kaynak bağlantılarını ver"
            ],

            "coding": [
                "İstenen kodu anla",
                "Gerekli yapıyı belirle",
                "Kodu oluştur",
                "Kodu kontrol et"
            ],

            "explanation": [
                "Konuyu anla",
                "Gerekli bilgileri belirle",
                "Anlaşılır bir açıklama oluştur"
            ],

            "calculation": [
                "İşlemi belirle",
                "Hesaplamayı yap",
                "Sonucu kontrol et"
            ]
        }

        return plans.get(intent, [
            "Mesajı analiz et",
            "Uygun cevap yöntemini seç",
            "Cevabı oluştur"
        ])
