
class CharTokenizer:

    UNK_TOKEN = "<UNK>"

    def __init__(self, text="", stoi=None):

        if stoi is not None:
            self.stoi = {
                str(char): int(index)
                for char, index in stoi.items()
            }

            if self.UNK_TOKEN not in self.stoi:
                next_id = max(self.stoi.values(), default=-1) + 1
                self.stoi[self.UNK_TOKEN] = next_id

        else:
            chars = sorted(set(text))

            if not chars:
                chars = list(
                    " abcdefghijklmnopqrstuvwxyz"
                    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
                    "0123456789"
                    "çğıöşüÇĞİÖŞÜ"
                    ".,!?;:-_()[]{}'\"/@#%&*+="
                )

            self.stoi = {
                self.UNK_TOKEN: 0
            }

            for char in chars:
                if char != self.UNK_TOKEN:
                    self.stoi[char] = len(self.stoi)

        self.itos = {
            index: char
            for char, index in self.stoi.items()
        }

        self.unk = self.stoi[self.UNK_TOKEN]

    def encode(self, text):

        return [
            self.stoi.get(char, self.unk)
            for char in text
        ]

    def decode(self, ids):

        result = []

        for index in ids:
            index = int(index)
            char = self.itos.get(index, "")

            if char != self.UNK_TOKEN:
                result.append(char)

        return "".join(result)

    def save(self):

        return {
            "stoi": self.stoi,
            "itos": self.itos
        }

    @classmethod
    def load(cls, data):

        return cls(stoi=data["stoi"])
