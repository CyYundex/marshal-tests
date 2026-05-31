# Test Report: Stability and Correctness of Python `marshal` Module

## 1. Overview
This report evaluates the deterministic serialization behaviour of Python’s `marshal` module. A black‑box + white‑box test suite was developed, executed on **Python 3.12.2** (Windows). The suite comprises 19 tests covering basic types, containers, recursion, large data, fuzzing, and version‑specific API changes.

## 2. Test Strategies Applied

| Strategy                  | Implementation                                                                 | Test File(s)                     |
|---------------------------|--------------------------------------------------------------------------------|----------------------------------|
| **Equivalence Partitioning** | Integer (positive, negative, zero), Boolean, empty containers, Unicode strings | `test_basic.py`                  |
| **Boundary Value Analysis**  | String lengths (0, 1024, 2^16), nesting depth (999 vs 1000), large collections | `test_basic.py`, `test_recursive.py`, `test_large_data.py` |
| **Fuzzing**               | Hypothesis‑driven generation of nested lists/tuples with NaNs, infinities      | `test_fuzzing.py`                |
| **Special Values**        | `float('nan')`, `float('inf')`, `-0.0`, `bytearray`                            | `test_basic.py`                  |
| **White‑box (type coverage)** | All `TYPE_*` branches from `marshal.c` (int, float, complex, bytes, str, list, tuple, set, dict, slice, recursion references) | All test files                   |
| **White‑box (recursion limit)** | Trigger `MAX_MARSHAL_STACK_DEPTH` with depth 1000 → `ValueError`               | `test_recursive.py`              |
| **Version compatibility** | Adapt `allow_code` parameter (added in Python 3.13) using `sys.version_info`   | `test_version_behavior.py`, `test_fuzzing.py` |

## 3. Traceability Matrix

| Requirement / Risk                         | Test Case                                    | Technique               |
|--------------------------------------------|----------------------------------------------|-------------------------|
| Same input → identical byte stream         | `test_int_stability`, `test_string_boundary` | Equivalence + Boundary  |
| Recursive structures survive round‑trip    | `test_recursive_list`, `test_recursive_dict` | White‑box (REF branch)  |
| Deep nesting limit enforced                | `test_deep_nesting` (depth 1000 fails)       | Boundary + White‑box    |
| Floating‑point special values (NaN, Inf)   | `test_float_special_values`                  | Special values          |
| Short string optimisation (marshal v4)     | `test_string_boundary` (1024 vs 65536)       | Boundary                |
| Complex numbers                            | `test_complex_numbers`                       | Type coverage           |
| Large collections (100k elements)          | `test_large_list`, `test_large_set`, `test_large_dict` | Boundary          |
| Fuzzing over random structures             | `test_roundtrip_fuzzing`                     | Fuzzing                 |
| Code object handling across Python versions| `test_code_object_default_forbidden`, `test_code_object_allowed` | Version compatibility |
| Slice objects (marshal v5, Python ≥3.14)   | `test_container_boundaries` (try/except)     | Type coverage           |

## 4. Findings

### 4.1 Determinism
- **Int, bool, str, bytes, list, tuple, dict, set** produce identical byte streams for identical inputs (given fixed `PYTHONHASHSEED=42` to stabilise set iteration order).
- **Float special values** round‑trip correctly; however `nan == nan` is `False`. The fuzzing test uses a custom `recursive_equal()` to treat `nan` as equal to `nan` inside containers.

### 4.2 Recursion and Nesting Limits
- Self‑referential containers (`list` containing itself) are supported (marshal version ≥3).
- Maximum nesting depth: **999** succeeds; **1000** raises `ValueError: object too deeply nested to marshal`.

### 4.3 Version‑Dependent Behaviour
- `allow_code` parameter **does not exist** in Python ≤3.12 → calling `marshal.dumps(obj, allow_code=False)` raises `TypeError`. The test suite conditionally avoids this keyword for old versions.
- Code objects are always serialisable in Python 3.12, which may be a security concern (mitigated by not using `allow_code=False`).

### 4.4 Fuzzing
- Generating dictionaries or sets with unhashable elements (e.g., dict keys that are themselves dicts) causes Hypothesis to raise `TypeError`. The strategy was restricted to lists/tuples of hashable leaves.
- Large‑list fuzzing (5000–10000 integers) is **redundant** (already covered by explicit large‑data tests) and was removed due to Hypothesis health‑check failures (slow generation).

### 4.5 Unsupported / Undefined Behaviour
- `slice` objects are not supported before Python 3.14 (marshal version 5). The test gracefully skips older versions.
- Code object de‑serialisation across different Python versions is **undefined** (not tested, and discouraged by the module’s own documentation).

## 5. Limitations of the Test Suite

| Limitation                                | Reason / Impact                                                                 |
|-------------------------------------------|---------------------------------------------------------------------------------|
| No cross‑platform validation              | Tests run only on Windows (Python 3.12). Behaviour on Linux/macOS was not verified, but marshal aims for architecture independence. |
| No cross‑version validation               | Only one Python version tested. CI (e.g., GitHub Actions) would be needed to confirm format stability across 3.8–3.14. |
| Set ordering non‑determinism masked       | `PYTHONHASHSEED=42` forces iteration order; real‑world randomness may cause different marshal output for identical sets. The report must note this is not a marshal bug. |
| Code objects excluded from fuzzing        | `allow_code=False` or version‑skipping avoids them. Their format is version‑specific and undocumented. |
| Hypothesis `max_leaves=100` limits depth  | Extremely deep (e.g., 10k‑level) recursion cannot be fuzzed, but explicit test covers the depth limit. |
| No negative testing (malformed input)     | The module’s warning about “not secure against erroneous data” was not tested. That would require crafting corrupted marshal streams. |

## 6. Conclusion
The `marshal` module behaves deterministically for all supported types under fixed `PYTHONHASHSEED`. It correctly handles recursion, enforces a depth limit (999), and round‑trips special float values. Version‑dependent API changes (`allow_code`) must be handled by client code. The test suite achieves high structural coverage of `marshal.c`’s type branches and key control‑flow paths (recursion, short strings, depth limit). No bugs or non‑determinism were found within the tested scope, aside from the documented fact that set iteration order (hence marshal output) varies with `PYTHONHASHSEED`.

**All 19 tests pass** on Python 3.12.2 / Windows.

--- 
*Repository: https://github.com/CyYundex/marshal-tests*