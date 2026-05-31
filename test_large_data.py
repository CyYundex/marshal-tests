"""
Large data structures: lists, sets, dicts with many elements.
"""
import marshal

def test_large_list():
    size = 100_000
    lst = list(range(size))
    data = marshal.dumps(lst)
    loaded = marshal.loads(data)
    assert loaded == lst

def test_large_set():
    size = 50_000
    s = set(range(size))
    data = marshal.dumps(s)
    loaded = marshal.loads(data)
    assert loaded == s

def test_large_dict():
    size = 50_000
    d = {i: i*2 for i in range(size)}
    data = marshal.dumps(d)
    loaded = marshal.loads(data)
    assert loaded == d

def test_mixed_large():
    data = {
        "list": list(range(1000)),
        "set": set(range(500)),
        "tuple": tuple(range(200))
    }
    assert marshal.loads(marshal.dumps(data)) == data