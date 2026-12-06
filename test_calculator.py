import subprocess
import sys
import unittest
from pathlib import Path

from calculator import add, divide, multiply, square, subtract

ROOT = Path(__file__).resolve().parent


class TestOperations(unittest.TestCase):
    def test_add(self):
        self.assertEqual(add(2, 3), 5)
        self.assertEqual(add(-1.5, 0.5), -1.0)

    def test_subtract(self):
        self.assertEqual(subtract(5, 3), 2)
        self.assertEqual(subtract(0.5, 1.25), -0.75)

    def test_multiply(self):
        self.assertEqual(multiply(3, 4), 12)
        self.assertEqual(multiply(-2, 2.5), -5.0)

    def test_square(self):
        self.assertEqual(square(4), 16)
        self.assertEqual(square(-3), 9)
        self.assertEqual(square(1.5), 2.25)

    def test_divide(self):
        self.assertEqual(divide(6, 3), 2)
        self.assertEqual(divide(1, 4), 0.25)

    def test_divide_by_zero(self):
        with self.assertRaises(ValueError) as ctx:
            divide(1, 0)
        self.assertEqual(str(ctx.exception), "division by zero")
        with self.assertRaises(ValueError):
            divide(0, 0)


class TestCli(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "calculator.py", *args],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_operations(self):
        cases = [
            ("add", "2", "3", "5\n"),
            ("sub", "5", "3", "2\n"),
            ("mul", "2", "2.5", "5\n"),
            ("div", "1", "4", "0.25\n"),
            ("+", "2", "3", "5\n"),
            ("-", "2", "3", "-1\n"),
            ("*", "2", "3", "6\n"),
            ("/", "1", "4", "0.25\n"),
        ]
        for operator, a, b, expected in cases:
            with self.subTest(operator=operator):
                result = self.run_cli(operator, a, b)
                self.assertEqual(result.returncode, 0)
                self.assertEqual(result.stdout, expected)
                self.assertEqual(result.stderr, "")

    def test_divide_by_zero(self):
        result = self.run_cli("div", "1", "0")
        self.assertEqual(result.returncode, 2)
        self.assertIn("division by zero", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_unknown_operator(self):
        result = self.run_cli("foo", "1", "2")
        self.assertEqual(result.returncode, 2)

    def test_non_numeric_operand(self):
        result = self.run_cli("add", "one", "2")
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
