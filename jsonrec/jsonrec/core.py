"""jsonrec"""

import json

MAXLEN = 1024


def _dec(body):
    obj = json.loads(body.decode('utf-8', 'replace'))
    return float(sum(float(v) for v in obj.values()))


class JsonRec:
    def __init__(self):
        raise NotImplementedError

    def feed(self, chunk):
        raise NotImplementedError

    def close(self):
        raise NotImplementedError

    def errors(self):
        raise NotImplementedError
