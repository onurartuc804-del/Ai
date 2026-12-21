
import torch
import torch.nn.functional as F

from model.config import (
    MODEL_FILE,
    BLOCK_SIZE,
    EMBED_DIM,
    HEADS,
    LAYERS,
    DROPOUT
)

from model.transformer import TinyTransformer
from model.tokenizer import CharTokenizer


# Modeli bellekte tut
_cached_model = None
_cached_tokenizer = None
_cached_mtime = None


def load_model():

    global _cached_model
    global _cached_tokenizer
    global _cached_mtime

    if not MODEL_FILE.exists():
        raise FileNotFoundError(
            "Transformer modeli bulunamadı. "
            "Önce eğitim yapmalısın."
        )

    current_mtime = MODEL_FILE.stat().st_mtime

    # Model daha önce yüklenmişse tekrar yükleme
    if (
        _cached_model is not None
        and _cached_mtime == current_mtime
    ):
        return _cached_model, _cached_tokenizer

    checkpoint = torch.load(
        MODEL_FILE,
        map_location="cpu",
        weights_only=True
    )

    if "state_dict" not in checkpoint:
        raise ValueError("Model dosyası hatalı: state_dict eksik.")

    if "stoi" not in checkpoint:
        raise ValueError("Model dosyası hatalı: tokenizer sözlüğü eksik.")

    tokenizer = CharTokenizer(
        stoi=checkpoint["stoi"]
    )

    saved_block_size = checkpoint.get(
        "block_size",
        BLOCK_SIZE
    )

    model = TinyTransformer(
        len(tokenizer.stoi),
        saved_block_size,
        EMBED_DIM,
        HEADS,
        LAYERS,
        DROPOUT
    )

    model.load_state_dict(
        checkpoint["state_dict"],
        strict=True
    )

    model.eval()

    _cached_model = model
    _cached_tokenizer = tokenizer
    _cached_mtime = current_mtime

    return model, tokenizer


def generate(
    prompt,
    max_new_tokens=200,
    temperature=0.8,
    top_k=40
):

    try:

        if not isinstance(prompt, str):
            return "Hata: Mesaj metin olmalıdır."

        prompt = prompt.strip()

        if not prompt:
            return "Lütfen bir mesaj yaz."

        if not MODEL_FILE.exists():
            return (
                "Transformer modeli henüz eğitilmemiş. "
                "Önce training/train.py dosyasını çalıştır."
            )

        model, tokenizer = load_model()

        block_size = model.position_embedding.shape[1] if hasattr(
            model, "position_embedding"
        ) else BLOCK_SIZE

        ids = tokenizer.encode(prompt)

        if not ids:
            return "Mesaj okunamadı."

        ids = ids[-block_size:]

        x = torch.tensor(
            [ids],
            dtype=torch.long
        )

        temperature = max(
            0.1,
            min(float(temperature), 2.0)
        )

        max_new_tokens = max(
            1,
            min(int(max_new_tokens), 500)
        )

        with torch.no_grad():

            for _ in range(max_new_tokens):

                logits = model(
                    x[:, -block_size:]
                )

                logits = logits[:, -1, :]

                logits = logits / temperature

                # En yüksek olasılıklı tokenları tut
                if top_k > 0:
                    k = min(
                        int(top_k),
                        logits.size(-1)
                    )

                    values, _ = torch.topk(
                        logits,
                        k
                    )

                    threshold = values[:, [-1]]

                    logits = logits.masked_fill(
                        logits < threshold,
                        float("-inf")
                    )

                probabilities = F.softmax(
                    logits,
                    dim=-1
                )

                if not torch.isfinite(probabilities).all():
                    raise RuntimeError(
                        "Model geçersiz olasılık üretti."
                    )

                next_id = torch.multinomial(
                    probabilities,
                    num_samples=1
                )

                x = torch.cat(
                    [x, next_id],
                    dim=1
                )

        # Yalnızca yeni üretilen tokenları çöz
        new_ids = x[0, len(ids):].tolist()

        answer = tokenizer.decode(
            new_ids
        ).strip()

        if not answer:
            return "Model boş cevap üretti. Eğitim verisini kontrol et."

        return answer

    except FileNotFoundError as error:
        return str(error)

    except Exception as error:
        print(
            "TRANSFORMER GENERATE ERROR:",
            repr(error)
        )

        return (
            "Cevap üretme hatası: "
            + str(error)
        )
