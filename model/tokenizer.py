
class Tokenizer:
    def encode(self, text):
        return list(text.encode("utf-8"))

    def decode(self, tokens):
        return bytes(
            [int(x) for x in tokens if 0 <= int(x) <= 255]
        ).decode("utf-8", errors="replace")
