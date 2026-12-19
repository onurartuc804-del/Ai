import torch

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


def generate(prompt, max_new_tokens=200):

    if not MODEL_FILE.exists():

        return (
            "Transformer modeli henüz eğitilmemiş. "
            "Önce training/train.py dosyasını çalıştır."
        )

    checkpoint = torch.load(
        MODEL_FILE,
        map_location="cpu",
        weights_only=True
    )

    tokenizer = CharTokenizer()

    tokenizer.stoi = checkpoint["stoi"]

    tokenizer.itos = {
        int(key): value
        for key, value in checkpoint["itos"].items()
    }

    model = TinyTransformer(
        len(tokenizer.stoi),
        BLOCK_SIZE,
        EMBED_DIM,
        HEADS,
        LAYERS,
        DROPOUT
    )

    model.load_state_dict(
        checkpoint["state_dict"]
    )

    model.eval()

    ids = tokenizer.encode(prompt)

    ids = ids[-BLOCK_SIZE:]

    if not ids:
        return "Mesaj okunamadı."

    x = torch.tensor(
        [ids],
        dtype=torch.long
    )

    with torch.no_grad():

        for _ in range(max_new_tokens):

            logits = model(
                x[:, -BLOCK_SIZE:]
            )

            logits = logits[:, -1, :]

            probabilities = torch.softmax(
                logits / 0.9,
                dim=-1
            )

            next_id = torch.multinomial(
                probabilities,
                num_samples=1
            )

            x = torch.cat(
                [x, next_id],
                dim=1
            )

    generated = tokenizer.decode(
        x[0].tolist()
    )

    original = tokenizer.decode(ids)

    return generated[len(original):].strip()
