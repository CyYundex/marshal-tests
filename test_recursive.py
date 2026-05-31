"""
Tests for recursive and self-referential containers.
"""
import marshal
import pytest

def test_recursive_list():
    lst = []
    lst.append(lst)
    data = marshal.dumps(lst)
    loaded = marshal.loads(data)
    assert len(loaded) == 1
    assert loaded[0] is loaded

def test_recursive_dict():
    d = {}
    d["self"] = d
    data = marshal.dumps(d)
    loaded = marshal.loads(data)
    assert loaded["self"] is loaded

def test_deep_nesting():
    """Deeply nested lists: marshal has a recursion limit (observed 999)."""
    # Find maximum safe depth by trial (but we hardcode known limit)
    max_safe_depth = 999   # In CPython 3.12, depth 999 works, 1000 fails
    safe_depth = 900
    nested = []
    cur = nested
    for _ in range(safe_depth):
        cur.append([])
        cur = cur[-1]
    data = marshal.dumps(nested)
    loaded = marshal.loads(data)
    # Verify structure depth (simplified)
    cur = loaded
    count = 0
    while cur and isinstance(cur, list):
        count += 1
        cur = cur[0]
    assert count >= safe_depth

    # Depth beyond limit should raise ValueError
    with pytest.raises(ValueError, match="too deeply nested"):
        nested = []
        cur = nested
        for _ in range(1000):
            cur.append([])
            cur = cur[-1]
        marshal.dumps(nested)