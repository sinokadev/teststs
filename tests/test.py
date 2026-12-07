import io
import math
import unittest
from contextlib import redirect_stdout

from teststs import _run_test, action_test, teststs


def add(a, b):
    return a + b


def divide(a, b):
    return a / b


def get_constant():
    return 42


class TestTeststs(unittest.TestCase):
    # ==========================================
    # 1. Unit tests for internal function (_run_test)
    # ==========================================
    def test_run_test_pass(self):
        ok, args, expected, result, error = _run_test((2, 3, 5), add, lambda a, b: a == b)
        self.assertTrue(ok)
        self.assertEqual(args, [2, 3])
        self.assertEqual(expected, 5)
        self.assertEqual(result, 5)
        self.assertIsNone(error)

    def test_run_test_zero_args(self):
        ok, args, expected, result, error = _run_test((42,), get_constant, lambda a, b: a == b)
        self.assertTrue(ok)
        self.assertEqual(args, [])
        self.assertEqual(result, 42)
        self.assertIsNone(error)

    def test_run_test_value_mismatch(self):
        ok, args, expected, result, error = _run_test((2, 3, 99), add, lambda a, b: a == b)
        self.assertFalse(ok)
        self.assertEqual(args, [2, 3])
        self.assertEqual(expected, 99)
        self.assertEqual(result, 5)
        self.assertIsNone(error)

    def test_run_test_exception(self):
        ok, args, expected, result, error = _run_test((10, 0, 0), divide, lambda a, b: a == b)
        self.assertFalse(ok)
        self.assertEqual(args, [10, 0])
        self.assertEqual(expected, 0)
        self.assertIsNone(result)
        self.assertIsInstance(error, ZeroDivisionError)

    # ==========================================
    # 2. Core behavior and stdout tests for main function (teststs)
    # ==========================================
    def test_all_pass_default_log(self):
        cases = ((1, 2, 3), (-1, 1, 0), (0, 0, 0))
        buf = io.StringIO()
        with redirect_stdout(buf):
            faileds = teststs(cases, add)

        self.assertEqual(faileds, [])
        self.assertEqual(buf.getvalue().strip(), "OK!")

    def test_empty_cases(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            faileds = teststs((), add)

        self.assertEqual(faileds, [])
        self.assertEqual(buf.getvalue().strip(), "OK!")

    def test_ok_log_prints_actual_values(self):
        # Regression test: ensure actual args and return values are printed instead of None
        cases = ((2, 3, 5), (4, 6, 10))
        buf = io.StringIO()
        with redirect_stdout(buf):
            faileds = teststs(cases, add, ok_log=True)

        output = buf.getvalue().splitlines()
        self.assertEqual(faileds, [])
        self.assertEqual(output, [
            "Test success: [2, 3] 5",
            "Test success: [4, 6] 10",
            "OK!",
        ])

    def test_log_false_suppresses_all_output(self):
        # Regression test: ensure zero output across pass, fail, and ok_log combinations when log=False
        pass_cases = ((1, 2, 3),)
        fail_cases = ((1, 2, 99), (10, 0, 0))

        buf_pass = io.StringIO()
        with redirect_stdout(buf_pass):
            teststs(pass_cases, add, log=False, ok_log=True)
        self.assertEqual(buf_pass.getvalue(), "")

        buf_fail = io.StringIO()
        with redirect_stdout(buf_fail):
            faileds = teststs(fail_cases, divide, log=False, detail=True, failed_stop=False)
        self.assertEqual(buf_fail.getvalue(), "")
        self.assertEqual(len(faileds), 2)

    # ==========================================
    # 3. Failure control (failed_stop) and detailed logging (detail)
    # ==========================================
    def test_failed_stop_true_stops_early(self):
        cases = (
            (1, 1, 2),   # Pass
            (2, 2, 99),  # First failure -> should stop here
            (3, 3, 99),  # Second failure -> should not execute
        )
        buf = io.StringIO()
        with redirect_stdout(buf):
            faileds = teststs(cases, add, failed_stop=True)

        self.assertEqual(len(faileds), 1)
        self.assertEqual(faileds[0], ([2, 2], 99, 4, None))
        self.assertEqual(buf.getvalue().strip(), "Test failed: [2, 2] 4")

    def test_failed_stop_false_collects_all_failures(self):
        cases = (
            (2, 1, 2),   # Pass (2 / 1 == 2.0)
            (2, 2, 99),  # Failure 1 (value mismatch)
            (5, 0, 1),   # Failure 2 (exception raised)
        )
        buf = io.StringIO()
        with redirect_stdout(buf):
            faileds = teststs(cases, divide, failed_stop=False)

        self.assertEqual(len(faileds), 2)
        self.assertEqual(faileds[0], ([2, 2], 99, 1.0, None))
        self.assertEqual(faileds[1][:3], ([5, 0], 1, None))
        self.assertIsInstance(faileds[1][3], ZeroDivisionError)

    def test_detail_true_output_with_value_and_error(self):
        cases = (
            (10, 2, 999),  # Value mismatch
            (10, 0, 0),    # Exception raised
        )
        buf = io.StringIO()
        with redirect_stdout(buf):
            teststs(cases, divide, detail=True, failed_stop=False)

        output = buf.getvalue()
        self.assertIn("Test failed\ninput: [10, 2]\nexpected: 999\nactual: 5.0", output)
        self.assertIn("Test failed\ninput: [10, 0]\nexpected: 0\nactual: None\nerror: division by zero", output)

    # ==========================================
    # 4. Custom equality comparator (eq) tests
    # ==========================================
    def test_custom_eq_comparator(self):
        cases = ((0.1, 0.2, 0.3),)
        # Default == comparison should fail due to floating-point precision
        self.assertEqual(len(teststs(cases, add, log=False)), 1)

        # Passing math.isclose should succeed
        faileds = teststs(cases, add, log=False, eq=math.isclose)
        self.assertEqual(faileds, [])

    # ==========================================
    # 5. CI wrapper function (action_test) tests
    # ==========================================
    def test_action_test_all_pass(self):
        cases = ((1, 2, 3), (10, 20, 30))
        buf = io.StringIO()
        with redirect_stdout(buf):
            action_test(cases, add)

        output = buf.getvalue()
        self.assertIn("OK!", output)
        self.assertIn("[CI] All tests passed!", output)

    def test_action_test_failure_exits_with_code_1(self):
        cases = ((1, 2, 999), (3, 4, 888))
        buf = io.StringIO()
        with redirect_stdout(buf), self.assertRaises(SystemExit) as cm:
            # Pass failed_stop=False to also verify the total failure count summary
            action_test(cases, add, failed_stop=False)

        self.assertEqual(cm.exception.code, 1)
        output = buf.getvalue()
        # Verify that action_test enables detail=True by default
        self.assertIn("input: [1, 2]", output)
        self.assertIn("expected: 999", output)
        self.assertIn("[CI] Test Failed: A total of 2 cases failed.", output)

    def test_action_test_respects_custom_kwargs(self):
        cases = ((1, 2, 999),)
        buf = io.StringIO()
        with redirect_stdout(buf), self.assertRaises(SystemExit) as cm:
            # Verify single-line output when overriding with detail=False
            action_test(cases, add, detail=False)

        self.assertEqual(cm.exception.code, 1)
        output = buf.getvalue()
        self.assertIn("Test failed: [1, 2] 3", output)
        self.assertNotIn("expected:", output)


if __name__ == "__main__":
    unittest.main()