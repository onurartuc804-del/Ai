class SelfCheck:

    def check(self, answer, message):

        if not isinstance(answer, str):
            return False

        if not answer.strip():
            return False

        if len(answer.strip()) < 2:
            return False

        if len(answer) > 20000:
            return False

        return True
