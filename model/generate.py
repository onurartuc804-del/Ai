
import torch

from model.transformer import AITransformer
from model.tokenizer import Tokenizer
from model.config import MODEL_PATH, BLOCK_SIZE


device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

tokenizer = Tokenizer()
model = None


def load_model():
    global model

    if model is not None:
        return model

    model = AITransformer().to(device)

    try:
        state = torch.load(
            MODEL_PATH,
            map_location=device,
            weights_only=True
        )
        model.load_state_dict(state)
        model.eval()
    except FileNotFoundError:
        model = None
        raise RuntimeError(
            "Model eğitilmemiş. Önce training/train.py çalıştır."
        )

    return model


def generate(prompt, max_new_tokens=250):
    current_model = load_model()

    tokens = tokenizer.encode(prompt)

    if not tokens:
        tokens = [32]

    idx = torch.tensor(
        [tokens[-BLOCK_SIZE:]],
        dtype=torch.long,
        device=device
    )

    with torch.no_grad():
        for _ in range(max_new_tokens):
            context = idx[:, -BLOCK_SIZE:]

            logits = current_model(context)
            logits = logits[:, -1, :]

            probabilities = torch.softmax(
                logits / 0.8,
                dim=-1
            )

            next_token = torch.multinomial(
                probabilities,
                num_samples=1
            )

            idx = torch.cat(
                [idx, next_token],
                dim=1
            )

    new_tokens = idx[0, len(tokens):].tolist()

    return tokenizer.decode(new_tokens)
