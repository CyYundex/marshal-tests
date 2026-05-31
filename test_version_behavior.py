"""
Version-specific behavior and compatibility notes.
"""
import marshal
import sys
import pytest

def test_marshal_version_info():
    print(f"Python version: {sys.version}")
    print(f"marshal.version: {marshal.version}")
    assert marshal.version >= 3

def test_code_object_default_forbidden():
    """In Python 3.12, allow_code keyword does not exist; code objects are always allowed."""
    def f():
        pass

    if sys.version_info >= (3, 13):
        # Python 3.13+ supports allow_code=False
        with pytest.raises(ValueError):
            marshal.dumps(f.__code__, allow_code=False)
    else:
        # Python <=3.12: no way to forbid code objects; marshal always allows them.
        # So we just verify that serialization works.
        data = marshal.dumps(f.__code__)
        assert marshal.loads(data) is not None

def test_code_object_allowed():
    """With allow_code=True (or default) code objects can be marshalled."""
    def f():
        pass

    if sys.version_info >= (3, 13):
        # Explicit allow_code=True should succeed
        data = marshal.dumps(f.__code__, allow_code=True)
        loaded = marshal.loads(data, allow_code=True)
        assert loaded is not None
    else:
        # Python <=3.12: always allowed, no keyword
        data = marshal.dumps(f.__code__)
        loaded = marshal.loads(data)
        assert loaded is not None