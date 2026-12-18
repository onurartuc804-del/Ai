
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_DIR = os.path.join(BASE_DIR, "data")
MODEL_DIR = os.path.join(BASE_DIR, "trained_model")

os.makedirs(MODEL_DIR, exist_ok=True)

VOCAB_SIZE = 256
BLOCK_SIZE = 128
EMBED_SIZE = 256
NUM_HEADS = 4
NUM_LAYERS = 4
DROPOUT = 0.1

BATCH_SIZE = 16
LEARNING_RATE = 0.0003
EPOCHS = 10

MODEL_PATH = os.path.join(MODEL_DIR, "ai_model.pt")
