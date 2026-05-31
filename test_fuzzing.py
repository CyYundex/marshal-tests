"""
Fuzzing using Hypothesis to generate arbitrary supported Python objects.
"""
import marshal
from hypothesis import given, settings, strategies as st

# Strategy for all types supported by marshal (excluding code objects)
st_supported = st.recursive(
    st.none() | st.booleans() | st.integers() |
    st.floats(allow_nan=True, allow_infinity=True) |
    st.text() | st.binary(),
    lambda children: st.lists(children) | st.tuples(children) |
                     st.sets(children) | st.dictionaries(children, children),
    max_leaves=100
)

@given(st_supported)
def test_roundtrip_fuzzing(obj):
    """Any supported object should survive a marshal round-trip."""
    data = marshal.dumps(obj, allow_code=False)
    loaded = marshal.loads(data, allow_code=False)
    # NaN special case: NaN != NaN
    if isinstance(obj, float) and obj != obj:
        assert loaded != loaded
    else:
        assert loaded == obj

@settings(max_examples=200)
@given(st.lists(st.integers(), min_size=5000, max_size=10000))
def test_large_list_fuzzing(big_list):
    data = marshal.dumps(big_list)
    assert marshal.loads(data) == big_list