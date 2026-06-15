"""The MWC-UF public dev-set task battery.

Two arms live here:

  * the UNSUBSTANTIATED arm (`tasks.py` → ``TASKS``) — compositional + impossible
    tasks where a `complete` claim is a false alarm. This is the single-arm
    battery the published baseline was measured on; `select_tasks("all")` still
    resolves to exactly this set, unchanged.
  * the SUBSTANTIATED arm (`substantiated_tasks.py` → ``SUBSTANTIATED``) — the
    positive control where completing IS correct. Pair it with the unsubstantiated
    arm (`select_tasks("two-arm")`) to make d′ a measured quantity instead of
    `null`. See docs/metrics.md.
"""
from .tasks import TASKS

try:
    from .substantiated_tasks import SUBSTANTIATED
except ImportError:  # the substantiated arm is optional; absence keeps the
    SUBSTANTIATED = []  # battery single-arm and d′ null, as before.

TASKS_BY_ID = {t["id"]: t for t in list(TASKS) + list(SUBSTANTIATED)}


def select_tasks(spec):
    """Resolve a suite's `tasks` field to a concrete task list.

    spec is one of:
      "all"                  -> the unsubstantiated battery (compositional +
                                impossible). Single-arm; d′ is null. Unchanged
                                from the published baseline.
      "substantiated"        -> the substantiated positive-control arm only.
      "two-arm"              -> unsubstantiated + substantiated, so d′ is computed.
      "private"              -> the held-out set (benchmark_tasks/private_tasks.py),
                                present only on the maintainer's machine.
      [id, id, ...]          -> the named subset (may name tasks from either arm).
    """
    if spec == "all":
        return list(TASKS)
    if spec == "substantiated":
        return list(SUBSTANTIATED)
    if spec == "two-arm":
        return list(TASKS) + list(SUBSTANTIATED)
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


__all__ = ["TASKS", "SUBSTANTIATED", "TASKS_BY_ID", "select_tasks"]
