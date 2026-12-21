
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


_cached_model = None
_cached_tokenizer = None
_cached_mtime = None


def load_model():
    global _cached_model
    global _cached_tokenizer
    global _cached_mtime

    if not MODEL_FILE.exists():
        raise FileNotFoundError(
            "Transformer modeli bulunamadı. Eğitim yapmalısın."
        )

    current_mtime = MODEL_FILE.stat().st_mtime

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

    required = ["state_dict", "stoi"]

    for key in required:
        if key not in checkpoint:
            raise ValueError(
                f"Model dosyasında {key} eksik."
            )

    tokenizer = CharTokenizer(
        stoi=checkpoint["stoi"]
    )

    block_size = int(
        checkpoint.get("block_size", BLOCK_SIZE)
    )

    embed_dim = int(
        checkpoint.get("embed_dim", EMBED_DIM)
    )

    heads = int(
        checkpoint.get("heads", HEADS)
    )

    layers = int(
        checkpoint.get("layers", LAYERS)
    )

    model = TinyTransformer(
        vocab_size=len(tokenizer.stoi),
        block_size=block_size,
        embed_dim=embed_dim,
        heads=heads,
        layers=layers,
        dropout=DROPOUT
    )

    model.load_state_dict(
        checkpoint["state_dict"],
        strict=True
    )

    model.eval()

    _cached_model = model
    _cached_tokenizer = tokenizer
    _cached_mtime = current_mtime

    print("TRANSFORMER MODEL YÜKLENDİ")
    print("Block size:", block_size)
    print("Embedding:", embed_dim)
    print("Heads:", heads)
    print("Layers:", layers)

    return model, tokenizer


def generate(
    prompt,
    max_new_tokens=200,
    temperature=0.8,
    top_k=40
):
    try:
        if not isinstance(prompt, str):
            return "Mesaj metin olmalıdır."

        prompt = prompt.strip()

        if not prompt:
            return "Lütfen bir mesaj yaz."

        model, tokenizer = load_model()

        block_size = model.block_size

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

        new_ids = x[0, len(ids):].tolist()

        answer = tokenizer.decode(
            new_ids
        ).strip()

        if not answer:
            return "Model boş cevap üretti."

        return answer

    except Exception as error:
        print(
            "TRANSFORMER GENERATE ERROR:",
            repr(error)
        )

        return "Cevap üretme hatası: " + str(error)
