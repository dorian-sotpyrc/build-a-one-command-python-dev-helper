from __future__ import annotations

import math

from calculator import add, divide, multiply, subtract


def test_add():
    assert add(1, 2) == 3
    assert add(-1, 1) == 0


def test_subtract():
    assert subtract(5, 3) == 2
    assert subtract(0, 3) == -3


def test_multiply():
    assert multiply(2, 3) == 6
    assert multiply(-1, 3) == -3


def test_divide():
    assert divide(6, 3) == 2
    assert math.isclose(divide(1, 4), 0.25)


def test_divide_by_zero():
    import pytest

    with pytest.raises(ZeroDivisionError):
        divide(1, 0)
