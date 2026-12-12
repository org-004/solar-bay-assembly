#!/usr/bin/env python3
"""summary_test.py (task 403): README.md's summary blocks ("summary", "What the figures say"; task 404:
the award's figures in "Cost a watt: how it is counted" and the rovers' total in "What it does not settle") are what
site_cost.py --write gives from the README's committed copy of the output. Runs no model (under 1 s);
`site_cost.py --check` (tools/check.sh) ties that copy to a run at the tree."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import site_cost  # noqa: E402


def main():
    readme = open(os.path.join(HERE, "README.md")).read()
    bad = []
    for name in (
        "summary",
        "what the figures say",
        "award",
        "rover total",
    ):  # the last two: task 404
        if readme.count(site_cost.begin(name)) != 1 or readme.count(site_cost.end(name)) != 1:
            bad.append("README.md's markers for %s, once each" % name)
    bad += site_cost.stale(readme)
    for b in bad:
        print("FAIL " + b)
    print("summary_test: %s" % ("ok" if not bad else "%d failures" % len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
