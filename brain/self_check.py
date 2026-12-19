class SelfCheck:

    def check(self, answer):

        if not isinstance(answer, str):
            return False

        if not answer.strip():
            return False

        if len(answer) > 20000:
            return False

        return True
