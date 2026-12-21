
import os
import random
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
    # ----------------------------------
    # AYARLAR
    # ----------------------------------

    seed = int(os.getenv("SEED", "42"))
    epochs = int(os.getenv("EPOCHS", "10"))
    batch_size = int(os.getenv("BATCH_SIZE", "16"))

    random.seed(seed)
    torch.manual_seed(seed)

    device = torch.device(
        "cuda" if torch.cuda.is_available() else "cpu"
    )

    print("Eğitim başlıyor...")
    print("Cihaz:", device)

    # ----------------------------------
    # EĞİTİM VERİSİ
    # ----------------------------------

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Eğitim verisi bulunamadı: {DATA_FILE}"
        )

    text = DATA_FILE.read_text(
        encoding="utf-8"
    )

    text = text.strip()

    if len(text) < BLOCK_SIZE + 2:
        raise ValueError(
            "Eğitim verisi çok kısa. data/data.txt dosyasına "
            "daha fazla eğitim metni ekle."
        )

    print("Karakter sayısı:", len(text))

    # ----------------------------------
    # TOKENIZER
    # ----------------------------------

    tokenizer = CharTokenizer(text)

    ids = tokenizer.encode(text)

    if len(ids) < BLOCK_SIZE + 1:
        raise ValueError(
            "Token sayısı eğitim için yetersiz."
        )

    print("Kelime/karakter sözlüğü:", len(tokenizer.stoi))

    # ----------------------------------
    # DATASET
    # ----------------------------------

    dataset = TextDataset(
        ids,
        BLOCK_SIZE
    )

    if len(dataset) == 0:
        raise ValueError(
            "Eğitim dataset'i boş."
        )

    loader = DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=True,
        drop_last=False
    )

    print("Eğitim örneği:", len(dataset))
    print("Batch sayısı:", len(loader))

    # ----------------------------------
    # TRANSFORMER
    # ----------------------------------

    model = TinyTransformer(
        len(tokenizer.stoi),
        BLOCK_SIZE,
        EMBED_DIM,
        HEADS,
        LAYERS,
        DROPOUT
    ).to(device)

    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=LEARNING_RATE
    )

    # ----------------------------------
    # EĞİTİM
    # ----------------------------------

    model.train()

    for epoch in range(epochs):
        total_loss = 0.0
        batch_count = 0

        for x, y in loader:
            x = x.to(device)
            y = y.to(device)

            logits = model(x)

            loss = F.cross_entropy(
                logits.reshape(-1, logits.size(-1)),
                y.reshape(-1)
            )

            if not torch.isfinite(loss):
                raise RuntimeError(
                    "Eğitim sırasında geçersiz loss değeri oluştu."
                )

            optimizer.zero_grad(set_to_none=True)

            loss.backward()

            torch.nn.utils.clip_grad_norm_(
                model.parameters(),
                1.0
            )

            optimizer.step()

            total_loss += loss.item()
            batch_count += 1

        average_loss = total_loss / max(1, batch_count)

        print(
            f"Epoch {epoch + 1}/{epochs} "
            f"| Loss: {average_loss:.4f}"
        )

    # ----------------------------------
    # MODELİ KAYDET
    # ----------------------------------

    MODEL_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    checkpoint = {
        "state_dict": model.cpu().state_dict(),
        "stoi": tokenizer.stoi,
        "itos": tokenizer.itos,
        "block_size": BLOCK_SIZE,
        "vocab_size": len(tokenizer.stoi),
        "epochs": epochs
    }

    temporary_file = MODEL_FILE.with_suffix(
        MODEL_FILE.suffix + ".tmp"
    )

    torch.save(
        checkpoint,
        temporary_file
    )

    os.replace(
        temporary_file,
        MODEL_FILE
    )

    print("--------------------------------")
    print("EĞİTİM TAMAMLANDI")
    print("Model kaydedildi:", MODEL_FILE)
    print("Sözlük boyutu:", len(tokenizer.stoi))
    print("--------------------------------")


if __name__ == "__main__":
    main()
