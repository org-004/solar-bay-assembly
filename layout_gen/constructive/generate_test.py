"""R6 (run 103): without the checker, the constructive generator's layout for
each of the 6 anchors and the 8 loose sets keeps every figure its set fixes
(conform.py), and its sidecar says 0 dollars and 0 checker calls. Also R2:
a set it cannot answer gets verdict.json and no layout.json, "infeasible" with
the rule when a proven rule holds, else "open" with its rows."""

import copy
import json
import os
import subprocess
import sys
import tempfile
import traceback

ROOT = os.getcwd()
sys.path.insert(0, os.path.join(ROOT, "layout_gen", "bench"))
sys.path.insert(0, os.path.join(ROOT, "layout_gen", "constructive"))

import conform  # noqa: E402
import construct  # noqa: E402

GEN = os.path.join(ROOT, "layout_gen", "constructive", "generate.py")
SETS = os.path.join(ROOT, "layout_gen", "bench", "sets")
R3 = ["cs_%03d" % i for i in range(14)]


def tmpdir():
    return tempfile.mkdtemp(dir=os.environ.get("TEST_TMPDIR"))


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def run(set_path, *extra):
    out = os.path.join(tmpdir(), "out")
    p = subprocess.run([sys.executable or "python3", "-B", GEN, "--set", set_path, "--out", out,
                        *extra], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    assert p.returncode == 0, p.stderr
    return out


def test_the_14_sets_get_a_conforming_layout_without_the_checker():
    for sid in R3:
        path = os.path.join(SETS, sid + ".json")
        out = run(path, "--no-check")
        assert not os.path.exists(os.path.join(out, "verdict.json")), sid
        lay = load(os.path.join(out, "layout.json"))
        diffs = conform.differences(load(path), lay)
        assert diffs == [], (sid, diffs)
        side = load(os.path.join(out, "generator.json"))
        assert side["dollars"] == 0 and side["checker_calls"] == 0, (sid, side)
        assert lay["name"] == "lg_constructive_" + sid, (sid, lay["name"])


def test_every_conforming_candidate_conforms_and_templates_are_ours():
    for sid in R3:
        cs = load(os.path.join(SETS, sid + ".json"))
        good = [(label, lay) for label, lay, d in construct.candidates(cs) if not d]
        assert good, sid
        for label, lay in good:
            assert conform.differences(cs, lay) == [], (sid, label)
    for t in construct.catalogue():
        assert os.path.exists(os.path.join(construct.TEMPLATES_DIR, t["name"] + ".json")), t


def test_the_generator_is_deterministic():
    path = os.path.join(SETS, "cs_010.json")
    a = load(os.path.join(run(path, "--no-check"), "layout.json"))
    b = load(os.path.join(run(path, "--no-check"), "layout.json"))
    assert a == b


def test_infeasible_rules_write_a_verdict_and_no_layout():
    cs = load(os.path.join(SETS, "cs_006.json"))
    for edit, rule in ((lambda c: c["arms"].update(models=["kr20_r1810_2", "kr10_r1100_2"]),
                        "no_kr210"),
                       (lambda c: c["margins"].update(clearance_m=0.03), "clearance_29_6")):
        c = copy.deepcopy(cs)
        edit(c)
        path = os.path.join(tmpdir(), "set.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(c, f)
        out = run(path)
        assert not os.path.exists(os.path.join(out, "layout.json")), rule
        v = load(os.path.join(out, "verdict.json"))
        assert v["verdict"] == "infeasible" and v["rule"] == rule, v
        assert load(os.path.join(out, "generator.json"))["checker_calls"] == 0


def test_a_set_no_template_conforms_to_is_open_with_its_rows():
    # cs_023 (rails -X) conforms since run 132; cs_026 asks staging off.
    out = run(os.path.join(SETS, "cs_026.json"))
    assert not os.path.exists(os.path.join(out, "layout.json"))
    v = load(os.path.join(out, "verdict.json"))
    assert v["verdict"] == "open" and v["rows"], v
    assert all(set(r) >= {"kind", "name", "least_margin"} for r in v["rows"]), v
    assert any(r["kind"] == "conform" and "staging" in r["name"] for r in v["rows"]), v


def main():
    failed = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("PASS", name)
            except Exception:  # noqa: BLE001
                failed += 1
                print("FAIL", name)
                traceback.print_exc()
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
