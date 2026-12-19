import torch
from torch.utils.data import Dataset


class TextDataset(Dataset):

    def __init__(self, ids, block_size):

        self.ids = torch.tensor(
            ids,
            dtype=torch.long
        )

        self.block_size = block_size

    def __len__(self):

        return max(
            0,
            len(self.ids) - self.block_size
        )

    def __getitem__(self, index):

        chunk = self.ids[
            index:index + self.block_size + 1
        ]

        return chunk[:-1], chunk[1:]
