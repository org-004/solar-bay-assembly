#!/usr/bin/env python3
"""cell_window_test.py (task 393): site/README.md's labelled section "If the Secretary agreed" shows the
after-hours cases as site_cell_window.py wrote them (docs/site-cell-window/site_cell_window.txt, its
committed output), names itself a labelled case and not the reference, and its cases are 07-22 and 06-24.
It reads the committed output and does not run the model (about 0.1 s); `site_cell_window.py --check`
(tools/check.sh) ties that output to the tree."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import site_cell_window  # noqa: E402

failures = []


def check(ok, what):
    print("%s %s" % ("ok  " if ok else "FAIL", what))
    if not ok:
        failures.append(what)


def main():
    root = os.path.dirname(HERE)
    txt_path, readme_path = site_cell_window.paths(root)
    text = open(txt_path).read()
    readme = open(readme_path).read()
    block = site_cell_window.readme_block(text)
    check(
        block in readme,
        "site/README.md's figures are site_cell_window.txt's (else: site_cell_window.py --write)",
    )
    got = site_cell_window.parse(text)
    cases = sorted({c["case"] for c in got["cases"]})
    check(cases == ["cell 06-24", "cell 07-22"], "the cases are 07-22 and 06-24: %s" % cases)
    head = "## If the Secretary agreed: the cell builds after hours"
    check(readme.count(head) == 1, "the section's heading, once")
    sec = readme[readme.find(head) :]
    sec = sec[: sec.find("\n## ", 1)]
    check(
        "**A labelled case, not the reference.**" in sec,
        "the section says it is a labelled case, not the reference",
    )
    check("Lawful at Bomen? Not as consented" in sec, "the section gives the lawfulness verdict")
    check(block in sec, "the figures are inside the section")
    ref = "{:,}".format(got["reference"])
    check(ref not in sec, "the section does not set the reference's %s beside its cases" % ref)
    print("cell_window_test: %s" % ("ok" if not failures else "%d failures" % len(failures)))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
