import marshal
import pytest

def test_int_stability():
    value = 42
    data = marshal.dumps(value)
    assert data == marshal.dumps(value)  