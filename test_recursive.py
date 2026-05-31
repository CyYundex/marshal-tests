"""
Tests for recursive and self-referential containers.
"""
import marshal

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
    """Deeply nested lists (non-cyclic)."""
    depth = 1000
    nested = []
    cur = nested
    for _ in range(depth):
        cur.append([])
        cur = cur[-1]
    data = marshal.dumps(nested)
    loaded = marshal.loads(data)
    cur = loaded
    for _ in range(depth):
        assert isinstance(cur, list)
        if cur:
            cur = cur[0]
        else:
            break