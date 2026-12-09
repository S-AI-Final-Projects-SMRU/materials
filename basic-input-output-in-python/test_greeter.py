"""Independent reference-comparison tests for greeter.py.

Source-line preconditions verified against basic-input-output-in-python/greeter.py:
- Line 11: ``name = input("Please enter your name: ")`` (input prompt and reading a single line).
- Line 12: ``print("Hello", name, "and welcome!")`` (greeting components, spacing, ordering, and newline).
"""

from __future__ import annotations

import io
import runpy
import sys
import unittest
from pathlib import Path

GREETER_PATH = Path(__file__).resolve().with_name("greeter.py")
EXPECTED_PROMPT = "Please enter your name: "

REFERENCE_CASES: tuple[tuple[str, str, str], ...] = (
    ("empty_string", "", "Hello  and welcome!\n"),
    ("single_letter", "A", "Hello A and welcome!\n"),
    ("student_name", "Jabeer", "Hello Jabeer and welcome!\n"),
    ("ordinary_alice", "Alice", "Hello Alice and welcome!\n"),
    ("short_name", "Jo", "Hello Jo and welcome!\n"),
    ("ordinary_bob", "Bob", "Hello Bob and welcome!\n"),
    ("lowercase_alice", "alice", "Hello alice and welcome!\n"),
    ("uppercase_alice", "ALICE", "Hello ALICE and welcome!\n"),
    ("multi_word_name", "Mary Jane", "Hello Mary Jane and welcome!\n"),
    ("leading_space", " Jean", "Hello  Jean and welcome!\n"),
    ("trailing_space", "Jean ", "Hello Jean  and welcome!\n"),
    ("two_spaces", "  ", "Hello    and welcome!\n"),
    ("double_internal_space", "A  B", "Hello A  B and welcome!\n"),
    ("apostrophe", "O'Neil", "Hello O'Neil and welcome!\n"),
    ("hyphen", "Anne-Marie", "Hello Anne-Marie and welcome!\n"),
    ("digits_only", "123", "Hello 123 and welcome!\n"),
    ("alphanumeric", "A1", "Hello A1 and welcome!\n"),
    ("punctuation", "!", "Hello ! and welcome!\n"),
    ("latin_accented", "Éva", "Hello Éva and welcome!\n"),
    ("cjk_character", "李", "Hello 李 and welcome!\n"),
    ("emoji", "🙂", "Hello 🙂 and welcome!\n"),
    ("embedded_tab", "A\tB", "Hello A\tB and welcome!\n"),
)


def run_greeter_isolated(raw_input: str) -> tuple[str, dict[str, object]]:
    """Execute greeter.py in isolation with fresh stdin and stdout streams."""
    stdin_stream = io.StringIO(raw_input + "\n")
    stdout_stream = io.StringIO()
    original_stdin = sys.stdin
    original_stdout = sys.stdout
    try:
        sys.stdin = stdin_stream
        sys.stdout = stdout_stream
        namespace = runpy.run_path(str(GREETER_PATH), run_name="__main__")
    finally:
        sys.stdin = original_stdin
        sys.stdout = original_stdout
    return stdout_stream.getvalue(), namespace


class TestGreeterReferenceComparison(unittest.TestCase):
    """Compare greeter.py output against an independent literal oracle."""

    def test_repeated_execution_has_no_state_leakage(self) -> None:
        """Verify consecutive isolated runs do not leak state or stream data."""
        first_stdout, first_ns = run_greeter_isolated("Alice")
        second_stdout, second_ns = run_greeter_isolated("Bob")

        self.assertEqual(
            first_stdout, "Please enter your name: Hello Alice and welcome!\n"
        )
        self.assertEqual(first_ns["name"], "Alice")
        self.assertEqual(
            second_stdout, "Please enter your name: Hello Bob and welcome!\n"
        )
        self.assertEqual(second_ns["name"], "Bob")


def _make_reference_test(
    case_name: str, raw_input: str, expected_greeting: str
):
    """Create an individual unittest method for a single literal reference case."""

    def _test(self: TestGreeterReferenceComparison) -> None:
        actual_stdout, namespace = run_greeter_isolated(raw_input)
        expected_stdout = EXPECTED_PROMPT + expected_greeting
        self.assertEqual(actual_stdout, expected_stdout)
        self.assertEqual(namespace["name"], raw_input)

    _test.__doc__ = (
        f"Verify greeter.py output for reference case {case_name!r}."
    )
    return _test


for _idx, (_case_name, _raw_input, _expected_greeting) in enumerate(
    REFERENCE_CASES, 1
):
    _method_name = f"test_ref_{_idx:02d}_{_case_name}"
    setattr(
        TestGreeterReferenceComparison,
        _method_name,
        _make_reference_test(_case_name, _raw_input, _expected_greeting),
    )


if __name__ == "__main__":
    unittest.main()
