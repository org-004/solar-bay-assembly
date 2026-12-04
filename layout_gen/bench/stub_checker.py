r"""stub_checker.py: a stand-in for check_layout in the harness's tests.

    LAYOUT_DIR=DIR python3 stub_checker.py <name> --report-out PATH

Writes a report in check_layout's --report-out form (layout/layout_report_file.h:
layout, layout_sha256, report.rows, bay_time_s, pass, error) without the
simulation: one "maker" row per arm, the two platforms' mass rows from MASS_KG
(rows "rack a mass" and "rack b mass", as check_layout names them; stand-in
figures), and the bay time BAY_TIME_S (rover_cell_v2's, witnesses_1.json). It
keeps a name-keyed exception as the checker had one
until run 085 (MakerUnlimited, layout/layout_rows.cc at b0533a8): an arm whose
model is not KUKA's passes its maker row only when the layout's name is in
NAME_EXCEPTIONS. So a layout's verdict here depends on its name, and the tests
show that the harness's renaming takes that away. Exit 2 when the layout is
not in LAYOUT_DIR, as check_layout.
"""

import hashlib
import json
import os
import sys

NAME_EXCEPTIONS = {"rover_cell_v2"}
KUKA = {"kr210_r2700_2", "kr20_r1810_2", "kr10_r1100_2"}
MASS_KG = {"a": 681.0, "b": 2713.0}
BAY_TIME_S = 478.1


def main(argv):
    name, out = argv[0], argv[argv.index("--report-out") + 1]
    path = os.path.join(os.environ.get("LAYOUT_DIR", "rover_cell/layouts"), name + ".json")
    if not os.path.exists(path):
        print("no layout %s in %s" % (name, os.path.dirname(path)), file=sys.stderr)
        return 2
    with open(path, "rb") as f:
        data = f.read()
    layout = json.loads(data)
    rows = []
    for arm in layout["arms"]:
        ok = arm["model"] in KUKA or layout["name"] in NAME_EXCEPTIONS
        rows.append({"check": "allowed", "item": "maker " + arm["name"], "arm": arm["name"],
                     "tool": "", "figure": 0, "unit": "", "limit": 0, "pass": ok, "detail": ""})
    for rack, kg in MASS_KG.items():
        rows.append({"check": "transport", "item": "rack %s mass" % rack, "arm": "", "tool": "",
                     "figure": kg, "unit": "kg", "limit": 13608.0, "pass": True, "detail": ""})
    report = {"rows": rows, "bay_time_s": BAY_TIME_S, "pass": all(r["pass"] for r in rows),
              "error": ""}
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"layout": os.environ.get("STUB_REPORT_NAME", name),
                   "layout_sha256": hashlib.sha256(data).hexdigest(), "report": report}, f)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
