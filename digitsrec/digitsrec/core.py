"""digitsrec"""

import json

MAXLEN = 1024


def _dec(body):
    text = body.decode('utf-8', 'replace')
    return float(sum(int(x) for x in text.split(';') if x))


class DigitsRec:
    def __init__(self):
        raise NotImplementedError

    def feed(self, chunk):
        raise NotImplementedError

    def close(self):
        raise NotImplementedError

    def errors(self):
        raise NotImplementedError
