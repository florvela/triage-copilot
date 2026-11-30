"""Child process that runs agent-generated code under hard limits (invoked by sandbox.py).

Launched as ``python -I -B -S _sandbox_child.py`` so it inherits no env, no user site and no
site customizations. It reads one JSON payload ``{code, context, limits}`` from stdin, applies
POSIX resource limits, executes ``code`` with a restricted builtins set over ``context`` only
(no imports, no file/network access), and prints a single JSON line with the ``result`` variable
the code is expected to assign. This file is never imported by the package; it is a script.
"""

import builtins
import json
import sys

try:
    import resource  # POSIX only
except ImportError:  # pragma: no cover - Windows fallback (limits become no-ops)
    resource = None

# Builtins the sandboxed code may use: pure computation over already-retrieved data. No
# __import__/open/eval/exec/compile/input/getattr-style escape hatches are exposed.
_ALLOWED = (
    "abs min max sum len range enumerate sorted reversed list dict set frozenset tuple "
    "str int float bool round any all zip map filter divmod pow repr isinstance "
    "True False None"
).split()


def _apply_limits(limits):
    if resource is None:
        return

    def _set(res, soft):
        try:
            _, hard = resource.getrlimit(res)
            if hard != resource.RLIM_INFINITY:
                soft = min(soft, hard)
            resource.setrlimit(res, (soft, hard))
        except (ValueError, OSError):
            pass

    cpu_s = int(limits.get("cpu_s") or 0)
    if cpu_s > 0:
        _set(resource.RLIMIT_CPU, cpu_s)
    mem_mb = int(limits.get("mem_mb") or 0)
    if mem_mb > 0 and hasattr(resource, "RLIMIT_AS"):
        # Enforced on Linux; macOS/darwin does not reliably honour RLIMIT_AS (documented).
        _set(resource.RLIMIT_AS, mem_mb * 1024 * 1024)
    # No new files may be created by the sandboxed code.
    if hasattr(resource, "RLIMIT_FSIZE"):
        _set(resource.RLIMIT_FSIZE, 0)


def main():
    payload = json.loads(sys.stdin.read() or "{}")
    _apply_limits(payload.get("limits") or {})

    safe_builtins = {name: getattr(builtins, name) for name in _ALLOWED if hasattr(builtins, name)}
    namespace = {
        "__builtins__": safe_builtins,
        "context": payload.get("context") or {},
        "result": None,
    }
    try:
        exec(payload.get("code") or "", namespace)  # noqa: S102 - confined namespace, no builtins
        value = namespace.get("result")
        json.dumps(value)  # ensure the result is serialisable before claiming success
        sys.stdout.write(json.dumps({"status": "ok", "value": value}))
    except Exception as exc:  # noqa: BLE001 - any failure is reported, never propagated
        sys.stdout.write(json.dumps({"status": "error", "reason": f"{type(exc).__name__}: {exc}"}))


if __name__ == "__main__":
    main()
