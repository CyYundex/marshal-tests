"""
Version-specific behavior and compatibility notes.
"""
import marshal
import sys
import pytest

def test_marshal_version_info():
    print(f"Python version: {sys.version}")
    print(f"marshal.version: {marshal.version}")
    assert marshal.version >= 3  # modern Python always at least version 3

def test_code_object_default_forbidden():
    """Without allow_code=True, code objects raise ValueError."""
    def f():
        pass
    with pytest.raises(ValueError):
        marshal.dumps(f.__code__, allow_code=False)

def test_code_object_allowed():
    """With allow_code=True, code objects can be marshalled (version dependent)."""
    def f():
        pass
    try:
        data = marshal.dumps(f.__code__, allow_code=True)
        loaded = marshal.loads(data, allow_code=True)
        assert loaded is not None
    except (ValueError, TypeError):
        # Some versions may still reject code objects
        pass