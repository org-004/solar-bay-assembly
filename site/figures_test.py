#!/usr/bin/env python3
"""figures_test.py (task 399): site/README.md's figure tables are what site_figures.py writes from the committed
outputs in docs/site-figures/ (and the Benban table from docs/site-benban/benban_cases.json); every output was
run at the same inputs; the section "The figures at this commit" carries no figure outside its marked blocks.
Reads the committed outputs and runs no model (under 1 s); `site_figures.py --check` (tools/check.sh) ties the
outputs, the Benban cases among them (task 404), to the tree."""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import site_figures  # noqa: E402

failures = []


def check(ok, what):
    print("%s %s" % ("ok  " if ok else "FAIL", what))
    if not ok:
        failures.append(what)


def main():
    root = os.path.dirname(HERE)
    readme = open(os.path.join(root, site_figures.README)).read()
    got = site_figures.load(root)
    bs = site_figures.blocks(got)
    # Task 478: the start years are written on main by the publish job (site_figures.py --run start); a tree
    # without their output (a branch that adds them) shows no start-years block, any other block missing fails.
    optional = (set() if got["start"] else {"start years", "start years prose"}) | (
        set() if got["us start"] else {"us start years"}) | (set() if got["land"] else {"land"})   # task 482: land
    check(set(bs) == {n for n, _ in site_figures.BLOCKS} - optional, "every block has its output: %s" % sorted(bs))
    st = got["start"]
    check(st is None or (len(st.get("fingerprint", "")) == 16 and bool(st.get("commit")) and len(st["months"]) == 12
                         and all(len(m["years"]) == st["years"][1] - st["years"][0] + 1 for m in st["months"])
                         and os.path.exists(os.path.join(root, site_figures.START_SVG))),
          "the start years carry their commit, fingerprint, every month's years and their figure (task 478; "
          "site_figures.py --check ties them to the tree)")
    us = got["us start"]
    check(us is None or (len(us.get("fingerprint", "")) == 16 and bool(us.get("commit")) and len(us["months"]) == 12
                         and us.get("label") and os.path.exists(os.path.join(root, site_figures.US_START_SVG))),
          "the US case's start years carry their commit, fingerprint, label and figure (task 478, R4)")
    ld = got["land"]
    check(ld is None or (len(ld.get("fingerprint", "")) == 16 and bool(ld.get("commit"))
                         and ld.get("command") == "python3 site/site_land.py"
                         and ld["bomen"].get("drawing") and ld["reference"]["extra_m2"] > 0),
          "the land carries its commit, fingerprint and Bomen's drawing (task 482; site_figures.py --check ties it to "
          "the tree)")
    # Task 525: an assumptions table written before an input was removed names it; the label table no longer has it,
    # so that block is rewritten by the publish job's next run (site_figures.py --run assumptions, then --write), not
    # rendered again from the old table here.
    retired = sorted({r[0] for r in site_figures.assumption_rows(got["assumptions"])[1]} - set(site_figures.ASSUMPTIONS))
    if retired:
        print("note: the committed assumptions table names inputs no longer read (%s); its block waits for the "
              "publish job" % ", ".join(retired))
    for name, text in bs.items():
        if name == "assumptions" and retired:
            check(site_figures.begin(name) in readme, "site/README.md keeps the block '%s'" % name)
            continue
        check(readme.count(text) == 1, "site/README.md's block '%s' is its committed output's (else: site_figures.py --write)"
              % name)
    man = got["manifest"]["outputs"]
    names = [n for n, _, _ in site_figures.SOURCES] + ["inputs"]
    check(sorted(man) == sorted(names), "the manifest lists every output: %s" % sorted(man))
    check(len({man[n]["fingerprint"] for n in man}) == 1, "every output was run at the same inputs (one fingerprint)")
    cs = got["benban"]
    check(bool(cs) and len(cs.get("fingerprint", "")) == 16 and bool(cs.get("commit"))
          and all(c["commit"] == cs["commit"] for c in cs["cases"]),
          "the Benban cases carry their commit and fingerprint (task 404; site_figures.py --check ties them to the tree)")
    us = got["us"]
    check(bool(us) and len(us.get("fingerprint", "")) == 16 and bool(us.get("commit"))
          and all(c["commit"] == us["commit"] for c in us["cases"])
          and all(set(c[k]) == {"mid", "low", "high"} for c in us["cases"] for k in ("mud", "modules_per_day", "days")),
          "the US cases carry their commit, fingerprint and the mud's edges (task 472; site_figures.py --check ties "
          "them to the tree)")
    head = "## The figures at this commit"
    check(readme.count(head) == 1, "the section's heading, once")
    sec = readme[readme.find(head):]
    sec = sec[:sec.find("\n## ", 1)]
    for name in bs:
        b, e = site_figures.begin(name), site_figures.end(name)
        while b in sec:
            i, j = sec.find(b), sec.find(e)
            sec = sec[:i] + sec[j + len(e):]
    prose = re.sub(r"`[^`]*`", "", sec)
    digits = re.findall(r"[^\n]*\d[^\n]*", prose)
    check(not digits, "\"The figures at this commit\" has no figure outside its marked blocks: %s" % digits[:3])
    print("figures_test: %s" % ("ok" if not failures else "%d failures" % len(failures)))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
