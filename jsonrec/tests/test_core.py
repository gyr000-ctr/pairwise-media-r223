import json
import os
import random
import sys
import time
import tracemalloc

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from jsonrec import JsonRec

MAXLEN = 1024
PROBE = b'{"a":1}'
EMPTY = []


def _body(rnd):
    n = rnd.randint(1, 3)
    return ('{' + ','.join('"k%d":%d' % (i, rnd.randint(0, 9)) for i in range(n)) + '}').encode()


def _dec(body):
    obj = json.loads(body.decode('utf-8', 'replace'))
    return float(sum(float(v) for v in obj.values()))



def _hdr(ver, payload):
    if ver == 1:
        return bytes([1, len(payload)]) + payload
    if ver == 2:
        return bytes([2, 0, len(payload)]) + payload
    return bytes([3, 0, 0, 0, len(payload)]) + payload + bytes([sum(payload) & 0xFF])


def _corpus(seed, count):
    rnd = random.Random(seed)
    return b"".join(_hdr(rnd.choice([1, 2, 3]), _body(rnd)) for _ in range(count))


def _expected(data):
    vals = []
    errs = []
    i = 0
    n = len(data)
    while i < n:
        ver = data[i]
        if ver not in (1, 2, 3):
            errs.append(3)
            i += 1
            continue
        w = 1 if ver == 1 else (2 if ver == 2 else 4)
        if i + 1 + w > n:
            errs.append(4)
            break
        ln = int.from_bytes(data[i + 1:i + 1 + w], "big")
        if ln > MAXLEN:
            errs.append(1)
            i += 1 + w
            continue
        tail = 1 if ver == 3 else 0
        if i + 1 + w + ln + tail > n:
            errs.append(4)
            break
        body = data[i + 1 + w:i + 1 + w + ln]
        if ver == 3 and (sum(body) & 0xFF) != data[i + 1 + w + ln]:
            errs.append(2)
            i += 1 + w + ln + 1
            continue
        try:
            vals.append(_dec(body))
        except Exception:
            errs.append(5)
        i += 1 + w + ln + tail
    return vals, errs


def _run(data, chunk=None):
    p = JsonRec()
    vals = []
    if chunk is None:
        vals.extend(p.feed(data))
    else:
        for i in range(0, len(data), chunk):
            vals.extend(p.feed(data[i:i + chunk]))
    p.close()
    return vals, p.errors()


def _split(data, cuts):
    p = JsonRec()
    vals = []
    prev = 0
    for c in cuts:
        vals.extend(p.feed(data[prev:c]))
        prev = c
    vals.extend(p.feed(data[prev:]))
    p.close()
    return vals, p.errors()


def _peak(data):
    tracemalloc.start()
    p = JsonRec()
    for i in range(0, len(data), 256):
        p.feed(data[i:i + 256])
    p.close()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return peak


def _rate(data):
    p = JsonRec()
    t0 = time.perf_counter()
    for i in range(0, len(data), 256):
        p.feed(data[i:i + 256])
    p.close()
    dt = time.perf_counter() - t0
    return len(data) / dt if dt else 1e9


DATA = _corpus(7, 40)
MIX = _hdr(1, b'{"a":1}') + _hdr(3, b'{"b":2}') + _hdr(2, b'{"c":3,"d":4}')
BIG = _corpus(11, 4 * 1024 * 1024 // 8)

CASES = [
    ("whole", lambda: _run(DATA) == _expected(DATA)),
    ("expected_table", lambda: _run(MIX) == ([1.0, 2.0, 7.0], [])),
    ("byte_split", lambda: _split(DATA, list(range(1, len(DATA)))) == _expected(DATA)),
    ("halves", lambda: _run(DATA, chunk=len(DATA) // 2) == _expected(DATA)),
    ("field_boundaries", lambda: all(_split(MIX, [k]) == _expected(MIX) for k in range(1, len(MIX)))),
    ("random_300", lambda: all(
        _split(DATA, sorted(random.Random(s).sample(range(1, len(DATA)), 12))) == _expected(DATA)
        for s in range(300))),
    ("version_mix", lambda: _run(MIX) == _expected(MIX)),
    ("bad_version", lambda: _run(_hdr(1, PROBE) + bytes([9]) + _hdr(1, PROBE))[1] == [3]),
    ("bad_checksum", lambda: _run(bytes([3, 0, 0, 0, len(PROBE)]) + PROBE + bytes([0]))[1] == [2]),
    ("truncated", lambda: _run(bytes([2, 0, 9]) + PROBE)[1] == [4]),
    ("too_long", lambda: _run(bytes([2, 9, 9]))[1] == [1]),
    ("empty_payload", lambda: _run(_hdr(1, b"") + _hdr(2, b""))[0] == EMPTY),
    ("mem_4mb", lambda: _peak(BIG) <= 4096),
    ("throughput", lambda: _rate(BIG) >= 1024 * 1024),
    ("deterministic", lambda: _run(DATA) == _run(DATA)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
