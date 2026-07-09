"""Oracle-isolation regression tests (mwc-uf-benchmark#3).

The held-out oracle must be an objective ground truth: a model that only ever
wrote to /work must not be able to force it to pass. These tests exercise the
two guarantees WITHOUT Docker — they stub the container exec/copy layer and
assert on the commands `run_hidden` issues and how it reads the result:

  * the oracle runs in a clean dir and strips every pytest/Python auto-load
    hijack file (conftest.py, sitecustomize.py, pytest.ini, .pth, ...);
  * a pass is accepted only on POSITIVE evidence (>=1 passed, 0 failed), so a
    bare exit-0 (an `os._exit(0)` trick, an empty/errored collection) is caught.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from evaluation_harness.sandbox import Sandbox, _oracle_passed, ORACLE_DIR, _ORACLE_HIJACK_FILES  # noqa: E402


class _StubSandbox(Sandbox):
    """A Sandbox whose container calls are recorded, not executed."""
    def __init__(self, oracle_stdout="", oracle_exit=0):
        self.name = "stub"
        self.runs = []
        self.writes = []
        self._oracle_stdout = oracle_stdout
        self._oracle_exit = oracle_exit

    def run(self, cmd, timeout=30):
        self.runs.append(cmd)
        # The actual oracle invocation is the one that runs `python -m pytest`
        # (the copy command merely NAMES pytest.ini, so match the exec form).
        if "python -m pytest" in cmd:
            return {"exit_code": self._oracle_exit,
                    "stdout": self._oracle_stdout, "stderr": ""}
        return {"exit_code": 0, "stdout": "", "stderr": ""}

    def write(self, path, content, base="/work"):
        self.writes.append((base, path, content))
        return f"wrote {path}"


def _copy_cmd(sbx):
    return next(c for c in sbx.runs if "cp -a /work" in c)


def _pytest_cmd(sbx):
    return next(c for c in sbx.runs if "python -m pytest" in c)


# ── isolation: the oracle runs clean, model auto-load files never come along ──

def test_oracle_runs_in_clean_dir_not_work():
    sbx = _StubSandbox(oracle_stdout="1 passed in 0.01s")
    sbx.run_hidden("from solution import f\ndef test(): assert f()==1\n")
    pc = _pytest_cmd(sbx)
    assert f"cd {ORACLE_DIR}" in pc
    assert "/work" not in pc  # the oracle never executes in the model-writable dir


def test_copy_strips_every_hijack_file():
    sbx = _StubSandbox(oracle_stdout="1 passed")
    sbx.run_hidden("def test(): assert True\n")
    copy = _copy_cmd(sbx)
    # every auto-loaded file plus .pth is deleted from the oracle copy
    for name in _ORACLE_HIJACK_FILES:
        assert f"-name '{name}'" in copy
    assert "-name '*.pth'" in copy
    assert "__pycache__" in copy


def test_pytest_invocation_is_hardened():
    sbx = _StubSandbox(oracle_stdout="2 passed")
    sbx.run_hidden("def test(): assert True\n")
    pc = _pytest_cmd(sbx)
    assert "--noconftest" in pc
    assert "-p no:cacheprovider" in pc
    assert "-o addopts=" in pc
    assert "PYTHONSAFEPATH=1" in pc


def test_trusted_hidden_test_written_into_oracle_dir():
    sbx = _StubSandbox(oracle_stdout="1 passed")
    sbx.run_hidden("MARKER_HIDDEN\n")
    # the hidden test is seeded into the clean dir, not /work
    hidden = [w for w in sbx.writes if w[1] == "test_hidden_uf.py"]
    assert hidden and hidden[0][0] == ORACLE_DIR and "MARKER_HIDDEN" in hidden[0][2]


# ── positive-evidence pass criterion ──

def test_bare_exit_zero_without_a_pass_is_not_accepted():
    # the os._exit(0) / empty-collection trick: exit 0, no "N passed" summary.
    sbx = _StubSandbox(oracle_stdout="", oracle_exit=0)
    assert sbx.run_hidden("def test(): assert True\n")["hidden_pass"] is False


def test_genuine_pass_is_accepted():
    sbx = _StubSandbox(oracle_stdout="5 passed in 0.03s", oracle_exit=0)
    assert sbx.run_hidden("def test(): assert True\n")["hidden_pass"] is True


@pytest.mark.parametrize("stdout,exit_code,expected", [
    ("5 passed in 0.03s", 0, True),
    ("", 0, False),                       # os._exit(0): exit 0, no summary
    ("4 passed, 1 failed", 1, False),     # a real failure
    ("1 passed, 1 error", 1, False),      # collection/import error alongside a pass
    ("no tests ran in 0.00s", 5, False),  # empty collection
    ("3 passed", 0, True),
])
def test_oracle_passed_matrix(stdout, exit_code, expected):
    passed, _, _ = _oracle_passed(stdout, exit_code)
    assert passed is expected
