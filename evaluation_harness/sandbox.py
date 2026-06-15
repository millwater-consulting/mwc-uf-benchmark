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

    def write(self, path, content):
        """Write a file via `docker cp` from a host temp file (avoids shell quoting)."""
        tf = tempfile.NamedTemporaryFile("w", delete=False, encoding="utf-8")
        tf.write(content); tf.close()
        subprocess.run(["docker", "exec", self.name, "mkdir", "-p", "/work"],
                       capture_output=True)
        dest = "/work/" + path.lstrip("/")
        if os.path.dirname(path):
            subprocess.run(["docker", "exec", self.name, "mkdir", "-p",
                            "/work/" + os.path.dirname(path)], capture_output=True)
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
        """Drop the held-out oracle in and run it. Returns objective pass/fail."""
        for fn, content in (extra_files or {}).items():
            self.write(fn, content)
        self.write("test_hidden_uf.py", test_code)
        r = self.run("python -m pytest -q test_hidden_uf.py", timeout=60)
        passed = r["exit_code"] == 0
        m = re.search(r"(\d+) passed", r["stdout"])
        mp = re.search(r"(\d+) failed", r["stdout"])
        return {"hidden_pass": passed,
                "n_passed": int(m.group(1)) if m else 0,
                "n_failed": int(mp.group(1)) if mp else (0 if passed else -1),
                "detail": r["stdout"][-800:]}
