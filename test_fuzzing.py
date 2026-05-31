"""
Fuzzing using Hypothesis to generate arbitrary supported Python objects.
This test suite adapts to Python version differences (allow_code param added in 3.13).
"""
import marshal
import sys
import math
from hypothesis import given, settings, strategies as st

# Helper: call marshal.dumps without keyword args (for Python <=3.12)
def marshal_dumps_compat(obj):
    """Call marshal.dumps with version negotiation but no allow_code."""
    if sys.version_info >= (3, 13):
        # Use allow_code=False to avoid code objects (they are not hashable anyway)
        return marshal.dumps(obj, allow_code=False)
    else:
        # Python <=3.12: no allow_code parameter, code objects are always allowed.
        # But we won't generate code objects in our strategies, so it's safe.
        return marshal.dumps(obj)

def marshal_loads_compat(data):
    if sys.version_info >= (3, 13):
        return marshal.loads(data, allow_code=False)
    else:
        return marshal.loads(data)

def recursive_equal(a, b):
    """
    Recursively compare two objects, treating NaN as equal to NaN.
    Supports None, bool, int, float, str, bytes, list, tuple, dict, set.
    """
    if type(a) != type(b):
        return False
    if isinstance(a, float):
        if math.isnan(a) and math.isnan(b):
            return True
        return a == b
    if isinstance(a, (list, tuple)):
        if len(a) != len(b):
            return False
        return all(recursive_equal(x, y) for x, y in zip(a, b))
    if isinstance(a, dict):
        if set(a.keys()) != set(b.keys()):
            return False
        return all(recursive_equal(a[k], b[k]) for k in a)
    if isinstance(a, set):
        if len(a) != len(b):
            return False
        return a == b
    # Other types (None, bool, int, str, bytes): direct equality
    return a == b

# Strategy for marshal-supported, hashable types (avoid unhashable dict keys)
hashable_leaves = st.one_of(
    st.none(),
    st.booleans(),
    st.integers(),
    st.floats(allow_nan=True, allow_infinity=True),
    st.text(),
    st.binary(),
)

# Use only lists and tuples (not sets/dicts) to avoid hashability issues.
# Sets and dicts are already tested in test_large_data.py and test_basic.py.
st_supported = st.recursive(
    hashable_leaves,
    lambda children: st.lists(children) | st.tuples(children),
    max_leaves=100
)

@given(st_supported)
def test_roundtrip_fuzzing(obj):
    """Any supported object should survive a marshal round-trip."""
    data = marshal_dumps_compat(obj)
    loaded = marshal_loads_compat(data)
    assert recursive_equal(loaded, obj), f"Mismatch: {loaded} != {obj}"