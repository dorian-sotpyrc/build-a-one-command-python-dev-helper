from __future__ import annotations

from typing import Union

Number = Union[int, float]


def add(a: Number, b: Number) -> Number:
    """Return the sum of two numbers."""

    return a + b


def subtract(a: Number, b: Number) -> Number:
    """Return the difference of two numbers (a - b)."""

    return a - b


def multiply(a: Number, b: Number) -> Number:
    """Return the product of two numbers."""

    return a * b


def divide(a: Number, b: Number) -> float:
    """Return the quotient of two numbers.

    Raises:
        ZeroDivisionError: if b is zero.
    """

    if b == 0:
        raise ZeroDivisionError("Cannot divide by zero")
    return a / b
