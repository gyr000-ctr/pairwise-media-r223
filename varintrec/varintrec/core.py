"""varintrec"""

import json

MAXLEN = 1024


def _dec(body):
    total = 0
    v = 0
    shift = 0
    for ch in body:
        v |= (ch & 0x7F) << shift
        if ch & 0x80:
            shift += 7
        else:
            total += v
            v = 0
            shift = 0
    return float(total)


class VarintRec:
    def __init__(self):
        raise NotImplementedError

    def feed(self, chunk):
        raise NotImplementedError

    def close(self):
        raise NotImplementedError

    def errors(self):
        raise NotImplementedError
