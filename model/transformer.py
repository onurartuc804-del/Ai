
import torch
import torch.nn as nn

from model.config import (
    VOCAB_SIZE,
    BLOCK_SIZE,
    EMBED_SIZE,
    NUM_HEADS,
    NUM_LAYERS,
    DROPOUT
)


class AITransformer(nn.Module):
    def __init__(self):
        super().__init__()

        self.token_embedding = nn.Embedding(
            VOCAB_SIZE, EMBED_SIZE
        )

        self.position_embedding = nn.Embedding(
            BLOCK_SIZE, EMBED_SIZE
        )

        layer = nn.TransformerEncoderLayer(
            d_model=EMBED_SIZE,
            nhead=NUM_HEADS,
            dim_feedforward=EMBED_SIZE * 4,
            dropout=DROPOUT,
            batch_first=True,
            activation="gelu"
        )

        self.transformer = nn.TransformerEncoder(
            layer,
            num_layers=NUM_LAYERS
        )

        self.norm = nn.LayerNorm(EMBED_SIZE)
        self.output = nn.Linear(EMBED_SIZE, VOCAB_SIZE)

    def forward(self, idx):
        batch, length = idx.shape

        positions = torch.arange(
            length, device=idx.device
        )

        x = (
            self.token_embedding(idx)
            + self.position_embedding(positions)
        )

        mask = torch.triu(
            torch.ones(
                length,
                length,
                device=idx.device
            ),
            diagonal=1
        ).bool()

        x = self.transformer(
            x,
            mask=mask
        )

        x = self.norm(x)

        return self.output(x)
