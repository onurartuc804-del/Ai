import os
import torch
import torch.nn.functional as F

from torch.utils.data import DataLoader

from model.config import (
    DATA_FILE,
    MODEL_FILE,
    BLOCK_SIZE,
    EMBED_DIM,
    HEADS,
    LAYERS,
    DROPOUT,
    LEARNING_RATE
)

from model.tokenizer import CharTokenizer
from model.transformer import TinyTransformer
from training.dataset import TextDataset


def main():

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Eğitim verisi bulunamadı: {DATA_FILE}"
        )

    text = DATA_FILE.read_text(
        encoding="utf-8"
    )

    if len(text) < BLOCK_SIZE + 2:
        raise ValueError(
            "Eğitim verisi çok kısa."
        )

    tokenizer = CharTokenizer(text)

    ids = tokenizer.encode(text)

    dataset = TextDataset(
        ids,
        BLOCK_SIZE
    )

    loader = DataLoader(
        dataset,
        batch_size=16,
        shuffle=True
    )

    model = TinyTransformer(
        len(tokenizer.stoi),
        BLOCK_SIZE,
        EMBED_DIM,
        HEADS,
        LAYERS,
        DROPOUT
    )

    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=LEARNING_RATE
    )

    epochs = int(
        os.getenv("EPOCHS", "3")
    )

    model.train()

    for epoch in range(epochs):

        total_loss = 0

        for x, y in loader:

            logits = model(x)

            loss = F.cross_entropy(
                logits.reshape(
                    -1,
                    logits.size(-1)
                ),
                y.reshape(-1)
            )

            optimizer.zero_grad()

            loss.backward()

            torch.nn.utils.clip_grad_norm_(
                model.parameters(),
                1.0
            )

            optimizer.step()

            total_loss += loss.item()

        average = total_loss / max(
            1,
            len(loader)
        )

        print(
            f"Epoch {epoch + 1}/{epochs} "
            f"Loss: {average:.4f}"
        )

    torch.save(
        {
            "state_dict": model.state_dict(),
            "stoi": tokenizer.stoi,
            "itos": tokenizer.itos
        },
        MODEL_FILE
    )

    print("Model kaydedildi:", MODEL_FILE)


if __name__ == "__main__":
    main()
