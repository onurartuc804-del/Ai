import torch
import torch.nn as nn


class TinyTransformer(nn.Module):

    def __init__(
        self,
        vocab_size,
        block_size=128,
        embed_dim=128,
        heads=4,
        layers=2,
        dropout=0.1
    ):

        super().__init__()

        self.block_size = block_size

        self.token = nn.Embedding(
            vocab_size,
            embed_dim
        )

        self.position = nn.Embedding(
            block_size,
            embed_dim
        )

        encoder_layer = nn.TransformerEncoderLayer(
            d_model=embed_dim,
            nhead=heads,
            dim_feedforward=embed_dim * 4,
            dropout=dropout,
            batch_first=True
        )

        self.encoder = nn.TransformerEncoder(
            encoder_layer,
            num_layers=layers
        )

        self.norm = nn.LayerNorm(embed_dim)

        self.output = nn.Linear(
            embed_dim,
            vocab_size
        )

    def forward(self, x):

        batch, sequence = x.shape

        positions = torch.arange(
            sequence,
            device=x.device
        ).unsqueeze(0)

        embeddings = (
            self.token(x) +
            self.position(positions)
        )

        mask = torch.triu(
            torch.ones(
                sequence,
                sequence,
                device=x.device
            ),
            diagonal=1
        ).bool()

        result = self.encoder(
            embeddings,
            mask=mask
        )

        result = self.norm(result)

        return self.output(result)
