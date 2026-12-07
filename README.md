# Teststs

[![PyPI Downloads](https://static.pepy.tech/personalized-badge/teststs?period=total&units=INTERNATIONAL_SYSTEM&left_color=BLACK&right_color=GREEN&left_text=downloads)](https://pepy.tech/projects/teststs)
[![Run Tests](https://github.com/sinokadev/teststs/actions/workflows/test.yml/badge.svg)](https://github.com/sinokadev/teststs/actions/workflows/test.yml)
![PyPI - Version](https://img.shields.io/pypi/v/teststs)
![PyPI - License](https://img.shields.io/pypi/l/teststs)

**No classes. No boilerplate.** Just pass tuples and test your functions.

## Installation

```bash
pip install teststs
```

PyPI: https://pypi.org/project/teststs/

## Usage

### Basic Testing

Define each test case as a tuple of `(*args, expected)` and pass it to `teststs`:

```python
from teststs import teststs

def add_five(inp):
    return int(inp) + 5

tests = [
    ("5", 10),
    ("10", 15),
]

teststs(tests, add_five)               # Compact output (default)
teststs(tests, add_five, detail=True)  # Detailed input/expected/actual logs on failure
```

### CI / GitHub Actions (`action_test`)

Use `action_test` in your CI pipelines. It automatically enables `detail=True` and exits with code `1` (`sys.exit(1)`) if any test fails so your workflow stops immediately:

```python
from teststs import action_test

def multiply(a, b):
    return a * b

tests = [
    (2, 3, 6),
    (-1, 5, -5),
]

action_test(tests, multiply)
```

### Custom Comparator (`eq`)

Pass any comparison function `(actual, expected) -> bool` via `eq`—handy for floating-point tolerances or custom objects:

```python
import math
from teststs import teststs

def add(a, b):
    return a + b

tests = [
    (0.1, 0.2, 0.3),
]

teststs(tests, add, eq=math.isclose)
```

### Key Options

* `detail` (`bool`, default `False`): Print `input`, `expected`, `actual`, and `error` on failure.
* `failed_stop` (`bool`, default `True`): Stop immediately on the first failed case, or set to `False` to collect all failures.
* `ok_log` (`bool`, default `False`): Print passed test cases as well.
* `log` (`bool`, default `True`): Set to `False` to suppress all stdout output and inspect the returned list of failures directly.
* `eq` (`callable`, default `a == b`): Custom equality check function.

## License

BSD-3-Clause License

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=sinokadev/teststs&type=date&legend=top-left)](https://www.star-history.com/#sinokadev/teststs&type=date&legend=top-left)
