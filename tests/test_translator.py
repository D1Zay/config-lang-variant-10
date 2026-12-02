"""Tests covering all constructs and error cases for variant 10."""

import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from src.cli import EXIT_ERROR, EXIT_OK, run_cli
from src.translator import (
    ConfigSyntaxError,
    translate_to_data,
    translate_to_json,
)


class TestConfigTranslator(unittest.TestCase):
    """Test suite for grammar, constants, nesting, and CLI."""

    def test_binary_numbers_and_comments(self):
        """Verify binary literals and multiline comments."""
        src = """
        =begin
        Multiline comment block
        =end
        0B1010
        """
        self.assertEqual(translate_to_data(src), 10)

    def test_nested_arrays(self):
        """Verify flat, empty, and deeply nested arrays."""
        src = "<< 0b1, << 0b10, 0b11 >>, << >> >>"
        self.assertEqual(translate_to_data(src), [1, [2, 3], []])

    def test_constants_and_nested_evaluation(self):
        """Verify constant declarations and nested constant references."""
        src = """
        BASE: 0b100
        PAIR: << ?[BASE], ? [BASE] >>
        << ?[PAIR], 0b111 >>
        """
        self.assertEqual(translate_to_data(src), [[4, 4], 7])

    def test_only_constant_declarations(self):
        """Verify output when only constant declarations are present."""
        src = "A: 0b11\nB: << ?[A], 0b100 >>"
        self.assertEqual(translate_to_data(src), {"A": 3, "B": [3, 4]})

    def test_syntax_and_undefined_constant_errors(self):
        """Verify syntax and undefined constant errors are raised."""
        with self.assertRaises(ConfigSyntaxError):
            translate_to_data("invalid_name: 0b10")
        with self.assertRaises(ConfigSyntaxError):
            translate_to_data("<< 0b123 >>")
        with self.assertRaises(ConfigSyntaxError):
            translate_to_data("<< ?[MISSING] >>")

    def test_domain_examples_and_cli(self):
        """Verify CLI execution on all three domain configuration files."""
        expected_outputs = {
            "examples/network_acl.cfg": [
                [80, 443],
                [22, 8584],
                [255, 0],
            ],
            "examples/embedded_gpio.cfg": [[1, 1], [4, 0]],
            "examples/rbac_permissions.cfg": [[4, 0], [6, 4], [7, 7]],
        }
        for path, expected in expected_outputs.items():
            out_buf = io.StringIO()
            with redirect_stdout(out_buf):
                code = run_cli(["-i", path])
            self.assertEqual(code, EXIT_OK)
            self.assertEqual(json.loads(out_buf.getvalue()), expected)

    def test_cli_error_output(self):
        """Verify CLI reports error to stderr and returns error code."""
        err_buf = io.StringIO()
        with redirect_stderr(err_buf):
            code = run_cli(["-i", "examples/nonexistent.cfg"])
        self.assertEqual(code, EXIT_ERROR)
        self.assertIn("Error:", err_buf.getvalue())

    def test_json_string_output(self):
        """Verify JSON string formatting helper."""
        result = translate_to_json("<< 0b1, 0b10 >>")
        self.assertEqual(json.loads(result), [1, 2])


if __name__ == "__main__":
    unittest.main()