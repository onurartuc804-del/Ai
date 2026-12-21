
import os
from pathlib import Path


# =====================================
# PROJE KLASÖRÜ
# =====================================

ROOT = Path(__file__).resolve().parent.parent


# =====================================
# DOSYA YOLLARI
# =====================================

DATA_FILE = ROOT / "data" / "data.txt"

MODEL_FILE = ROOT / "model" / "model.pt"


# =====================================
# TRANSFORMER AYARLARI
# =====================================

BLOCK_SIZE = int(
    os.getenv("BLOCK_SIZE", "128")
)

EMBED_DIM = int(
    os.getenv("EMBED_DIM", "128")
)

HEADS = int(
    os.getenv("HEADS", "4")
)

LAYERS = int(
    os.getenv("LAYERS", "2")
)

DROPOUT = float(
    os.getenv("DROPOUT", "0.1")
)


# =====================================
# EĞİTİM AYARLARI
# =====================================

BATCH_SIZE = int(
    os.getenv("BATCH_SIZE", "16")
)

LEARNING_RATE = float(
    os.getenv("LEARNING_RATE", "0.0003")
)

EPOCHS = int(
    os.getenv("EPOCHS", "10")
)


# =====================================
# CİHAZ
# =====================================

import torch

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


# =====================================
# AYAR KONTROLLERİ
# =====================================

if BLOCK_SIZE < 2:
    raise ValueError(
        "BLOCK_SIZE en az 2 olmalıdır."
    )

if EMBED_DIM < 1:
    raise ValueError(
        "EMBED_DIM pozitif olmalıdır."
    )

if HEADS < 1:
    raise ValueError(
        "HEADS en az 1 olmalıdır."
    )

if EMBED_DIM % HEADS != 0:
    raise ValueError(
        "EMBED_DIM, HEADS değerine tam bölünmelidir."
    )

if LAYERS < 1:
    raise ValueError(
        "LAYERS en az 1 olmalıdır."
    )

if not 0 <= DROPOUT < 1:
    raise ValueError(
        "DROPOUT 0 ile 1 arasında olmalıdır."
    )

if BATCH_SIZE < 1:
    raise ValueError(
        "BATCH_SIZE en az 1 olmalıdır."
    )

if LEARNING_RATE <= 0:
    raise ValueError(
        "LEARNING_RATE pozitif olmalıdır."
    )

if EPOCHS < 1:
    raise ValueError(
        "EPOCHS en az 1 olmalıdır."
    )


# =====================================
# BİLGİ
# =====================================

print("Transformer yapılandırması yüklendi.")
print("Block size:", BLOCK_SIZE)
print("Embedding:", EMBED_DIM)
print("Heads:", HEADS)
print("Layers:", LAYERS)
print("Epochs:", EPOCHS)
print("Device:", DEVICE)
