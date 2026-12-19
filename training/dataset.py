import torch
from torch.utils.data import Dataset

from model.tokenizer import Tokenizer
from model.config import BLOCK_SIZE


class TextDataset(Dataset):
    def __init__(self, file_path):
        self.tokenizer = Tokenizer()

        with open(
            file_path,
            "r",
            encoding="utf-8"
        ) as file:
            text = file.read()

        self.data = torch.tensor(
            self.tokenizer.encode(text),
            dtype=torch.long
        )

    def __len__(self):
        return max(0, len(self.data) - BLOCK_SIZE - 1)

    def __getitem__(self, index):
        x = self.data[index:index + BLOCK_SIZE]
        y = self.data[index + 1:index + BLOCK_SIZE + 1]

        return x, y
