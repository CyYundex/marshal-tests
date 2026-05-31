"""
Basic type stability and boundary value tests for marshal.
"""
import marshal
import math
import pytest

def test_int_stability():
    """Integers must produce identical byte streams for identical inputs."""
    values = [0, 1, -1, 2**31-1, -2**31, 2**63-1, -2**63]
    for v in values:
        b1 = marshal.dumps(v)
        b2 = marshal.dumps(v)
        assert b1 == b2, f"Non-deterministic marshal output for int {v}"

def test_bool_stability():
    assert marshal.dumps(True) == marshal.dumps(True)
    assert marshal.dumps(False) == marshal.dumps(False)

def test_float_special_values():
    """NaN, Inf, -0.0: round-trip must preserve value (NaN semantics)."""
    specials = [float('nan'), float('inf'), -float('inf'), 0.0, -0.0]
    for v in specials:
        data = marshal.dumps(v)
        loaded = marshal.loads(data)
        if math.isnan(v):
            assert math.isnan(loaded)
        else:
            # -0.0 may become 0.0; that's acceptable
            assert loaded == v or (v == 0.0 and loaded == 0.0)

def test_string_boundary():
    """Empty, null-byte, long, and Unicode strings."""
    cases = [
        b"",
        b"\x00",
        b"a" * 1024,
        b"a" * (2**16),
        "hello world".encode("utf-8")
    ]
    for s in cases:
        b1 = marshal.dumps(s)
        b2 = marshal.dumps(s)
        assert b1 == b2
        assert marshal.loads(b1) == s

def test_unicode_strings():
    s = "𝄞abc123hello"
    data = marshal.dumps(s)
    assert marshal.loads(data) == s

def test_bytes_like():
    """bytearray is marshalled as bytes."""
    ba = bytearray(b"test")
    data = marshal.dumps(ba)
    loaded = marshal.loads(data)
    assert loaded == b"test"
    assert isinstance(loaded, bytes)

def test_container_boundaries():
    """Empty containers and slice (if supported)."""
    assert marshal.loads(marshal.dumps(())) == ()
    assert marshal.loads(marshal.dumps([])) == []
    assert marshal.loads(marshal.dumps(set())) == set()
    assert marshal.loads(marshal.dumps({})) == {}
    # slice supported from Python 3.14 (marshal version 5)
    try:
        s = slice(1, 2, 3)
        data = marshal.dumps(s)
        assert marshal.loads(data) == s
    except ValueError:
        pass  # older Python version, slice not supported

def test_complex_numbers():
    """Complex numbers are supported."""
    c = 3 + 4j
    data = marshal.dumps(c)
    assert marshal.loads(data) == c