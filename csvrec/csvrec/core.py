"""csvrec"""

import json

MAXLEN = 1024


def _dec(body):
    text = body.decode('utf-8', 'replace')
    return float(len(text.split(','))) if text else 0.0


class CsvRec:
    def __init__(self):
        raise NotImplementedError

    def feed(self, chunk):
        raise NotImplementedError

    def close(self):
        raise NotImplementedError

    def errors(self):
        raise NotImplementedError
