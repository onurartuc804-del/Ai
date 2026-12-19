class CharTokenizer:

    def __init__(self, text=""):

        chars = sorted(set(text))

        if not chars:
            chars = list(" abcdefghijklmnopqrstuvwxyz")

        self.stoi = {
            char: index
            for index, char in enumerate(chars)
        }

        self.itos = {
            index: char
            for char, index in self.stoi.items()
        }

        self.unk = 0

    def encode(self, text):

        return [
            self.stoi.get(char, self.unk)
            for char in text
        ]

    def decode(self, ids):

        return "".join(
            self.itos.get(int(index), "")
            for index in ids
        )
