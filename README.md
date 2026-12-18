
# AI

Kendi Transformer tabanlı yapay zekâ projem.

## Özellikler

- Transformer dil modeli
- Türkçe ve İngilizce metin işleme
- Tavily internet araması
- Hugging Face görsel üretimi
- Flask API sunucusu
- Web tabanlı kullanıcı arayüzü
- Model eğitim sistemi

## Teknolojiler

- Python
- PyTorch
- Flask
- JavaScript
- HTML
- CSS
- Hugging Face
- Tavily

## Kurulum

Paketleri yükle:

```bash
pip install -r requirements.txt
```

## Eğitim

```bash
python -m training.train
```

## Sunucuyu başlat

```bash
python server.py
```

## Render

Build:

```bash
pip install -r requirements.txt
```

Start:

```bash
gunicorn server:app
```

## Environment Variables

HF_TOKEN

HF_SPACE_ID

TAVILY_API_KEY

API anahtarlarını gizli tut.
