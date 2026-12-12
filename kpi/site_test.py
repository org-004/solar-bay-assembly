"""kpi/site.py on the current tree and on a tree without a site model: the line it prints
keeps the interface of kpi/README.md (a JSON object with kpi, series, value and a note under
120 characters, the kpi and series of kpi/kpis.json) and is one number, the reference case of
the site model (fleet 10); a tree with no site model prints nothing and exits 0.

Run by Bazel (//kpi:site_test) in the runfiles tree, or by hand from the repository's root:
python3 kpi/site_test.py.
"""

import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.getcwd()
PLUMBING = re.compile(
    r"/|\.(?:json|py|cc|h|txt|md)\b|\w_\w|\b(?:task|run|turn)s? \d+|\b[0-9a-f]{7,40}\b",
    re.IGNORECASE,
)
failures = []


def check(ok, what):
    if not ok:
        failures.append(what)
        print("FAIL: " + what)


def main():
    with open(os.path.join(ROOT, "kpi", "kpis.json"), encoding="utf-8") as f:
        entries = [k for k in json.load(f)["kpis"] if k["program"] == "site"]
    check(
        len(entries) == 1 and entries[0]["id"] == "modules_per_day", "one site KPI, modules_per_day"
    )
    k = entries[0]
    check(k["better"] == "higher" and k["tier"] == "P0", "higher is better, P0")
    check(k["command"] == ["python3", "kpi/site.py", "--kpi", "modules_per_day"], "the command")
    check(
        len(k["name"]) <= 60
        and len(k["description"]) <= 600
        and not PLUMBING.search(k["name"] + k["description"]),
        "name and description in plain words: %r"
        % PLUMBING.findall(k["name"] + k["description"])[:3],
    )
    series = {s["id"] for s in k["series"]}

    out = subprocess.run(
        [
            sys.executable,
            "-B",
            os.path.join(ROOT, "kpi", "site.py"),
            "--kpi",
            "modules_per_day",
            ROOT,
        ],
        stdout=subprocess.PIPE,
        text=True,
    )
    check(out.returncode == 0, "exit 0 on the current tree")
    got = [json.loads(s) for s in out.stdout.splitlines() if s.strip()]
    check(len(got) == 1, "one line on the current tree: %r" % out.stdout)
    if got:
        g = got[0]
        check(
            set(g) == {"kpi", "series", "value", "note"}
            and g["kpi"] == "modules_per_day"
            and g["series"] in series,
            "the line's fields: %r" % g,
        )
        check(
            isinstance(g["value"], (int, float)) and g["value"] > 0 and len(g["note"]) < 120,
            "value and note",
        )
        check(
            g["note"].startswith("v") and "fleet 10" in g["note"],
            "the note names the cell and the fleet",
        )
        if os.path.isfile(
            os.path.join(ROOT, "docs", "site-layout", "bomen_as_built.json")
        ):  # not in Bazel's runfiles
            check(
                re.search(r", \+[0-9.]+ ha land$", g["note"]),
                "the note names the layout's extra land (task 491)",
            )

    with tempfile.TemporaryDirectory() as d:
        out = subprocess.run(
            [sys.executable, "-B", os.path.join(ROOT, "kpi", "site.py"), d],
            stdout=subprocess.PIPE,
            text=True,
        )
        check(
            out.returncode == 0 and out.stdout == "", "a tree without a site model prints nothing"
        )

    print("site_test: %s" % ("ok" if not failures else "%d failures" % len(failures)))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
