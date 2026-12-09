"""byterec"""

import json

MAXLEN = 1024


def _dec(body):
    return float(sum(body))


class ByteRec:
    def __init__(self):
        raise NotImplementedError

    def feed(self, chunk):
        raise NotImplementedError

    def close(self):
        raise NotImplementedError

    def errors(self):
        raise NotImplementedError
