
import os
import torch
import torch.nn as nn

from torch.utils.data import DataLoader

from model.config import (
    DATA_DIR,
    MODEL_PATH,
    BATCH_SIZE,
    LEARNING_RATE,
    EPOCHS
)

from model.transformer import AITransformer
from training.dataset import TextDataset


device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

data_file = os.path.join(DATA_DIR, "data.txt")

dataset = TextDataset(data_file)

if len(dataset) == 0:
    raise RuntimeError(
        "data/data.txt dosyasına daha fazla eğitim metni ekle."
    )

loader = DataLoader(
    dataset,
    batch_size=BATCH_SIZE,
    shuffle=True
)

model = AITransformer().to(device)

optimizer = torch.optim.AdamW(
    model.parameters(),
    lr=LEARNING_RATE
)

loss_function = nn.CrossEntropyLoss()

for epoch in range(EPOCHS):
    model.train()
    total_loss = 0

    for x, y in loader:
        x = x.to(device)
        y = y.to(device)

        optimizer.zero_grad()

        logits = model(x)

        loss = loss_function(
            logits.reshape(-1, logits.size(-1)),
            y.reshape(-1)
        )

        loss.backward()

        torch.nn.utils.clip_grad_norm_(
            model.parameters(),
            1.0
        )

        optimizer.step()

        total_loss += loss.item()

    average_loss = total_loss / len(loader)

    print(
        f"Epoch {epoch + 1}/{EPOCHS} "
        f"- Loss: {average_loss:.4f}"
    )

    torch.save(
        model.state_dict(),
        MODEL_PATH
    )

print("Model eğitimi tamamlandı.")
