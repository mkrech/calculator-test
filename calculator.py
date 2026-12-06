"""Command-line calculator with the four basic operations."""

import argparse
import sys
from collections.abc import Callable


def add(a: float, b: float) -> float:
    return a + b


def subtract(a: float, b: float) -> float:
    return a - b


def multiply(a: float, b: float) -> float:
    return a * b


def square(a: float) -> float:
    """Return a raised to the power of two."""
    return a * a


def divide(a: float, b: float) -> float:
    """Raise ValueError when b is zero."""
    if b == 0:
        raise ValueError("division by zero")
    return a / b


OPERATIONS: dict[str, Callable[[float, float], float]] = {
    "add": add,
    "sub": subtract,
    "mul": multiply,
    "div": divide,
}

ALIASES: dict[str, str] = {
    "+": "add",
    "-": "sub",
    "*": "mul",
    "/": "div",
}


def format_result(value: float) -> str:
    """Format an integral result without a decimal point."""
    if value.is_integer():
        return str(int(value))
    return repr(value)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="A simple command-line calculator.")
    parser.add_argument(
        "operator",
        choices=[*OPERATIONS, *ALIASES],
        help="operation to perform",
    )
    parser.add_argument("a", type=float, help="first operand")
    parser.add_argument("b", type=float, help="second operand")
    args = parser.parse_args(argv)

    operator = ALIASES.get(args.operator, args.operator)
    try:
        result = OPERATIONS[operator](args.a, args.b)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    print(format_result(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
