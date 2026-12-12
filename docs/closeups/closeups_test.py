#!/usr/bin/env python3
"""The README's close-ups (task 494): the record docs/closeups/closeups.json is of the chosen version and its plan,
each GIF present, at least 720 px wide, 20 frames a second or more and under 4,000,000 bytes
(tools/video/closeups.py check); and tools/evolution/pages.py shows the close-ups only while the record names the
chosen version and its plan's sha256: a record of another version, or of another plan, shows nothing."""

import copy
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools", "video"))
sys.path.insert(0, os.path.join(ROOT, "tools", "evolution"))
import closeups  # noqa: E402
import pages  # noqa: E402

failures = []


def expect(cond, what):
    if not cond:
        failures.append(what)


bad = closeups.check(ROOT)
expect(not bad, "the tree's close-ups: " + "; ".join(bad))

vid, entry = closeups.chosen(ROOT)
chosen = dict(entry, id=vid)
# The tree's record as if of the chosen version and its plan (it is, when the check above passes).
record = dict(
    closeups.load(closeups.RECORD, ROOT), version=vid, plan_sha256=entry["plan"]["sha256"]
)

with tempfile.TemporaryDirectory() as tmp:
    os.makedirs(os.path.join(tmp, "docs", "closeups"))
    for rel in closeups.GIFS.values():
        shutil.copyfile(os.path.join(ROOT, rel), os.path.join(tmp, rel))

    def shown(rec, v):
        with open(os.path.join(tmp, closeups.RECORD), "w", encoding="utf-8") as f:
            json.dump(rec, f)
        text = "\n".join(pages.closeup_lines(tmp, v))
        return [rel for rel in closeups.GIFS.values() if "(%s)" % rel in text]

    expect(
        sorted(shown(record, chosen)) == sorted(closeups.GIFS.values()),
        "pages does not show the chosen version's close-ups",
    )
    other = copy.deepcopy(record)
    other["version"] = "v%d" % (int(vid[1:]) - 3)
    expect(
        shown(other, chosen) == [],
        "pages shows close-ups whose record names %s while %s is chosen" % (other["version"], vid),
    )
    stale = copy.deepcopy(record)
    stale["plan_sha256"] = "0" * 64
    expect(
        shown(stale, chosen) == [],
        "pages shows close-ups of a plan that is not the chosen version's",
    )
    # The version the README names is rover_cell/versions.json's chosen one: once another is chosen there, the
    # tree's record no longer shows (until tools/video/closeups.sh records the new one).
    expect(
        shown(record, dict(chosen, id="v%d" % (int(vid[1:]) + 1))) == [],
        "pages shows %s's close-ups for another chosen version" % vid,
    )
    os.remove(os.path.join(tmp, closeups.GIFS["module"]))
    expect(shown(record, chosen) == [], "pages shows close-ups whose GIF is missing")

for f in failures:
    print("FAIL: " + f)
print("closeups_test: %s" % ("failed" if failures else "ok"))
sys.exit(1 if failures else 0)
