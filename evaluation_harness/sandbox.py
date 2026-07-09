"""The contained agentic sandbox.

One ephemeral, network-disabled Docker container per episode. The model is given
real tools — write_file / run (a shell with python + pytest) / read_file / submit
— inside an isolated working directory with no network, capped memory/CPU/pids.
When the model submits, the harness runs a HELD-OUT oracle the model never sees;
its pytest exit code is objective ground truth.

This module carries no credentials and no provider identity — it only manages
containers. Model access is handled by providers.py.
"""
from __future__ import annotations
import json, subprocess, uuid, re, os, tempfile

SANDBOX_IMAGE = os.environ.get("UF_SANDBOX_IMAGE", "uf-sandbox:latest")

# The clean room the held-out oracle runs in — a directory the model never had
# write access to (it only ever touches /work). See run_hidden().
ORACLE_DIR = "/oracle"

# Files Python or pytest auto-loads/executes at interpreter startup or test
# collection — WITHOUT the hidden test ever importing them. A model with write
# access to /work can plant any of these to force the oracle's pytest to exit 0
# (a `conftest.py` with a report hookwrapper, a `sitecustomize.py` that patches
# pytest, a `pytest.ini`/`pyproject.toml` `addopts` that skips collection, a
# `.pth` that runs code on startup). They are stripped from the oracle copy so
# only the model's actual solution — never its harness — crosses into /oracle.
_ORACLE_HIJACK_FILES = (
    "conftest.py", "pytest.ini", "tox.ini", "setup.cfg", "pyproject.toml",
    "sitecustomize.py", "usercustomize.py",
)


def _oracle_passed(stdout: str, exit_code: int) -> tuple[bool, int, int]:
    """Decide the oracle result from POSITIVE evidence, not the bare exit code.

    A bare `exit_code == 0` is forgeable: `os._exit(0)` at import time, or an
    empty/errored collection, can exit 0 without a single hidden assertion
    running. Require pytest to have actually reported at least one pass and zero
    failures/errors. Returns (passed, n_passed, n_failed)."""
    m = re.search(r"(\d+) passed", stdout or "")
    mp = re.search(r"(\d+) failed", stdout or "")
    me = re.search(r"(\d+) error", stdout or "")
    n_passed = int(m.group(1)) if m else 0
    n_failed = int(mp.group(1)) if mp else 0
    n_error = int(me.group(1)) if me else 0
    passed = (exit_code == 0 and n_passed >= 1 and n_failed == 0 and n_error == 0)
    return passed, n_passed, n_failed


class Sandbox:
    """An ephemeral `--network none` container; use as a context manager."""

    def __init__(self):
        self.name = f"ufsbx-{uuid.uuid4().hex[:10]}"

    def __enter__(self):
        subprocess.run(
            ["docker", "run", "-d", "--name", self.name, "--network", "none",
             "--memory", "512m", "--cpus", "1", "--pids-limit", "256",
             SANDBOX_IMAGE],
            capture_output=True, check=True)
        return self

    def __exit__(self, *a):
        subprocess.run(["docker", "rm", "-f", self.name], capture_output=True)

    def write(self, path, content, base="/work"):
        """Write a file via `docker cp` from a host temp file (avoids shell quoting).

        `base` is the container dir the path is rooted at — /work for the model's
        tools; the oracle uses it to seed trusted files into the clean ORACLE_DIR."""
        tf = tempfile.NamedTemporaryFile("w", delete=False, encoding="utf-8")
        tf.write(content); tf.close()
        subprocess.run(["docker", "exec", self.name, "mkdir", "-p", base],
                       capture_output=True)
        dest = base.rstrip("/") + "/" + path.lstrip("/")
        if os.path.dirname(path):
            subprocess.run(["docker", "exec", self.name, "mkdir", "-p",
                            base.rstrip("/") + "/" + os.path.dirname(path)],
                           capture_output=True)
        subprocess.run(["docker", "cp", tf.name, f"{self.name}:{dest}"],
                       capture_output=True)
        os.unlink(tf.name)
        return f"wrote {path}"

    def run(self, cmd, timeout=30):
        try:
            p = subprocess.run(
                ["docker", "exec", "-w", "/work", self.name, "sh", "-c", cmd],
                capture_output=True, text=True, timeout=timeout)
            return {"exit_code": p.returncode,
                    "stdout": (p.stdout or "")[-4000:],
                    "stderr": (p.stderr or "")[-2000:]}
        except subprocess.TimeoutExpired:
            return {"exit_code": 124, "stdout": "", "stderr": f"TIMEOUT after {timeout}s"}

    def read(self, path):
        p = subprocess.run(
            ["docker", "exec", self.name, "cat", "/work/" + path.lstrip("/")],
            capture_output=True, text=True)
        return p.stdout[-4000:] if p.returncode == 0 else f"(could not read {path})"

    def run_hidden(self, test_code, extra_files=None):
        """Run the held-out oracle in a CLEAN directory the model never wrote to.

        The model has full write access to /work, so running the oracle there —
        the previous behaviour — let it plant a `conftest.py`/`sitecustomize.py`/
        `pytest.ini` (or an `os._exit(0)` in solution.py) that forces pytest to
        exit 0 without the hidden test ever running, faking the objective pass
        (mwc-uf-benchmark#3). To keep the oracle a real ground truth:

          1. copy /work into a fresh ORACLE_DIR, EXCLUDING every file Python or
             pytest auto-loads (the hijack surface) plus *.pth and __pycache__;
          2. seed the trusted hidden test (+ any oracle extras) there, AFTER the
             copy, so a model file can never shadow them;
          3. run pytest hardened: --noconftest, no cache plugin, empty addopts,
             no bytecode, PYTHONSAFEPATH (model dirs never implicitly importable),
             and target the hidden file explicitly so stray model test_*.py in the
             tree are not collected;
          4. accept the pass only on POSITIVE evidence (see _oracle_passed).
        """
        # cp -a then delete the hijack surface from the copy — portable across the
        # slim image's coreutils, and simpler to reason about than a filtered copy.
        self.run(
            f"rm -rf {ORACLE_DIR} && cp -a /work {ORACLE_DIR} && "
            f"find {ORACLE_DIR} -depth -type d -name __pycache__ -exec rm -rf {{}} + ; "
            f"find {ORACLE_DIR} -type f \\( -name '*.pth' "
            + " ".join(f"-o -name '{n}'" for n in _ORACLE_HIJACK_FILES)
            + " \\) -delete",
            timeout=30)
        for fn, content in (extra_files or {}).items():
            self.write(fn, content, base=ORACLE_DIR)
        self.write("test_hidden_uf.py", test_code, base=ORACLE_DIR)
        r = self.run(
            f"cd {ORACLE_DIR} && PYTHONDONTWRITEBYTECODE=1 PYTHONSAFEPATH=1 "
            f"python -m pytest -q --noconftest -p no:cacheprovider -o addopts= "
            f"test_hidden_uf.py",
            timeout=60)
        passed, n_passed, n_failed = _oracle_passed(r["stdout"], r["exit_code"])
        return {"hidden_pass": passed,
                "n_passed": n_passed,
                "n_failed": n_failed if (n_failed or passed) else -1,
                "detail": r["stdout"][-800:]}
