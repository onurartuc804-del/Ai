
import torch
from torch.utils.data import Dataset


class TextDataset(Dataset):

    def __init__(self, ids, block_size):

        if block_size < 1:
            raise ValueError(
                "block_size en az 1 olmalıdır."
            )

        if ids is None:
            raise ValueError(
                "Eğitim tokenları boş."
            )

        if len(ids) <= block_size:
            raise ValueError(
                "Eğitim verisi BLOCK_SIZE değerinden uzun olmalıdır."
            )

        self.ids = torch.as_tensor(
            ids,
            dtype=torch.long
        )

        self.block_size = int(block_size)

    def __len__(self):

        return len(self.ids) - self.block_size

    def __getitem__(self, index):

        if index < 0 or index >= len(self):
            raise IndexError(
                "Dataset indeksi geçersiz."
            )

        chunk = self.ids[
            index:index + self.block_size + 1
        ]

        x = chunk[:-1]
        y = chunk[1:]

        return x, y
