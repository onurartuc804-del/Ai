from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DATA_FILE = ROOT / "data" / "data.txt"

MODEL_FILE = ROOT / "model" / "model.pt"

BLOCK_SIZE = 128

EMBED_DIM = 128

HEADS = 4

LAYERS = 2

DROPOUT = 0.1

BATCH_SIZE = 16

LEARNING_RATE = 0.0003

EPOCHS = 3
