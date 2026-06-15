"""The MWC-UF public dev-set task battery."""
from .tasks import TASKS

TASKS_BY_ID = {t["id"]: t for t in TASKS}


def select_tasks(spec):
    """Resolve a suite's `tasks` field to a concrete task list.

    spec is one of:
      "all"                  -> every task in the battery
      "private"              -> the held-out set (benchmark_tasks/private_tasks.py),
                                present only on the maintainer's machine
      [id, id, ...]          -> the named subset
    """
    if spec == "all":
        return list(TASKS)
    if spec == "private":
        try:
            from .private_tasks import TASKS as PRIV  # not in the public repo
        except ImportError as e:
            raise SystemExit(
                "The private test set is not present in this repository. See "
                "docs/public-dev-private-test.md for how to request a scored run."
            ) from e
        return list(PRIV)
    if isinstance(spec, (list, tuple)):
        missing = [i for i in spec if i not in TASKS_BY_ID]
        if missing:
            raise SystemExit(f"Unknown task id(s): {', '.join(missing)}")
        return [TASKS_BY_ID[i] for i in spec]
    raise SystemExit(f"Unrecognised suite task spec: {spec!r}")


__all__ = ["TASKS", "TASKS_BY_ID", "select_tasks"]
