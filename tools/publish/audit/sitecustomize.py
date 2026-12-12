"""Task 453: loaded only by tools/publish/publish.py audit (this directory on PYTHONPATH). Records, in the file
$PUBLISH_AUDIT_LOG, every file a generator's Python process opens or lists and every command it starts, so
that the audit can hold them to the generator's declared inputs (tools/publish/README.md). Standard library."""

import json
import os
import sys

_LOG = os.environ.get("PUBLISH_AUDIT_LOG")


def _hook(event, args):
    try:
        _record(event, args)
    except Exception:  # noqa: BLE001  (the hook never changes what the generator does)
        pass


def _record(event, args):
    if event == "open":
        path, mode = args[0], args[1]
        if isinstance(path, int) or path is None:
            return
        rec = ("w" if mode and any(c in str(mode) for c in "wax+") else "r", os.fsdecode(path))
    elif event in ("os.listdir", "os.scandir"):
        if isinstance(args[0], int):
            return
        rec = ("r", os.fsdecode(args[0] if args[0] is not None else "."))
    elif event == "subprocess.Popen":
        rec = (
            "x",
            [os.fsdecode(a) for a in (args[1] or [])],
            os.fsdecode(args[2]) if args[2] else None,
        )
    else:
        return
    _OUT.write(json.dumps([rec[0], rec[1], os.getcwd()] + list(rec[2:])) + "\n")
    _OUT.flush()


if _LOG:
    _OUT = open(
        _LOG, "a", encoding="utf-8"
    )  # opened before the hook, so its own writes are not recorded
    sys.addaudithook(_hook)
