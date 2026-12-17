import json
import subprocess
import sys
import unittest


def run(*args, data=b"", status=0):
    proc = subprocess.run([sys.executable, "tokenlite.py", "--json", *args],
                          input=data, capture_output=True)
    if proc.returncode != status:
        raise AssertionError(proc.stderr)
    return json.loads(proc.stdout) if status != 2 else None


class TokenTests(unittest.TestCase):
    def test_usage(self):
        result = run("--input", "1000", "--output", "500",
                     "--input-rate", "2", "--output-rate", "8")
        self.assertEqual(result["cost_usd"], "0.006")
        self.assertEqual(result["total_tokens"], 1500)
        self.assertFalse(result["estimated"])

    def test_prompt(self):
        result = run("--file", "-", data="абвгд".encode())
        self.assertEqual(result["input_tokens"], 2)
        self.assertTrue(result["estimated"])

    def test_empty(self):
        self.assertEqual(run("--file", "-")["input_tokens"], 0)

    def test_budget(self):
        args = ["--input", "10", "--input-rate", "0.1", "--output-rate", "0", "--budget"]
        self.assertFalse(run(*args, "0.000001")["over_budget"])
        self.assertTrue(run(*args, "0", status=1)["over_budget"])

    def test_bad_input(self):
        for value in ("-1", "3.5", "nan"):
            run("--input", value, status=2)
        run("--file", "-", data=b"\xff", status=2)

    def test_bad_rates(self):
        run("--input", "10", "--input-rate", "1", status=2)
        for value in ("-1", "NaN", "Infinity"):
            run("--input", "10", "--input-rate", value, "--output-rate", "0", status=2)

    def test_file(self):
        self.assertGreater(run("--file", "README.md")["input_tokens"], 0)
