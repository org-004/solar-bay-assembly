#!/usr/bin/env python3
"""Registering a candidate and promoting it (task 452; task 197 R1: a chosen version needs both bay types).

On scratch copies of the registry's files (rover_cell/versions/, the chosen layout and its 8-module twin with
their plans, scores and physics records, and summaries of the seed-2 plans and mixed runs written here):
  1. tools/evolution/registry.py add writes rover_cell/versions/NAME.json, a candidate with no number, and
     changes no other file; a second add of the same layout is refused; write numbers the new versions after
     the last one, keeps every given number (v26-v59's carried in their files), and refuses a source that
     would change a number rover_cell/versions.json gives;
  2. tools/evolution/promote.py refuses a candidate, naming the gate: without its _m8 files ("bay types":
     "no 8-module type"); with the twin's card failing a gate ("fails a gate") or a station of the twin moved
     ("not one cell"); with a physics record that clips; with a mixed run that did not exit 0; with seed 2's
     mix at 18.0 s a module; and one not numbered yet ("landed");
  3. promote.py flip of the chosen layout made a candidate again, with another version chosen, passes every
     gate and changes two files only: the candidate's (status "chosen" and the "m8" entry the committed
     registry holds) and the other's (status "superseded"). When a committed card fails its motor torque gate
     the promotion is refused for that gate, and is checked with that gate marked passing. A chosen layout
     that carries a canopy (v61) is refused for the "no canopy" gate alone, naming the canopy and the owner's
     rule (task 493); the flip is then checked on the newest version with an 8-module twin and no canopy.
Exit 0 when all hold.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile

REGISTRY = "tools/evolution/registry.py"
PROMOTE = "tools/evolution/promote.py"
fails = []


def check(ok, what):
    if not ok:
        fails.append(what)
        print("FAIL: " + what)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def run(tool, root, *args):
    p = subprocess.run(
        [sys.executable, "-I", "-B", tool, *args, "--root", root],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    return p.returncode, p.stdout + p.stderr


def summary(path, layout, exit_code=0, cycle_s=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(
            "layout: %s\nbays: 3\n" % layout
            + ("cycle_s: %.2f\n" % cycle_s if cycle_s else "")
            + "complete: true\nexit: %d\n" % exit_code
        )


def has_canopy(name):
    return "canopy" in load(os.path.join("rover_cell", "layouts", name + ".json"))


def scratch(name, other):
    """A tree where NAME (with its twin and records) is a numbered candidate and OTHER is chosen."""
    root = tempfile.mkdtemp(prefix="register_test_")
    shutil.copytree("rover_cell/bay_count", os.path.join(root, "rover_cell", "bay_count"))
    shutil.copytree("rover_cell/physics_check", os.path.join(root, "rover_cell", "physics_check"))
    shutil.copytree("rover_cell/versions", os.path.join(root, "rover_cell", "versions"))
    os.makedirs(os.path.join(root, "layout"))
    shutil.copy(
        "layout/gate_rules.json", os.path.join(root, "layout")
    )  # the gates' rules (task 453)
    for n in (name, name + "_m8"):
        for d in ("layouts", "plans", "scores", "physics"):
            os.makedirs(os.path.join(root, "rover_cell", d), exist_ok=True)
            shutil.copy(
                os.path.join("rover_cell", d, n + ".json"), os.path.join(root, "rover_cell", d)
            )
    src = os.path.join(root, "rover_cell", "versions")
    for n, status in ((name, "candidate"), (other, "chosen")):
        e = load(os.path.join(src, n + ".json"))
        e["status"] = status
        e.pop("m8", None)
        dump(os.path.join(src, n + ".json"), e)
    for f in os.listdir(src):
        e = load(os.path.join(src, f))
        if (
            f.endswith(".json")
            and f != "directions.json"
            and f[:-5] not in (name, other)
            and e["status"] == "chosen"
        ):
            e["status"] = "superseded"
            dump(os.path.join(src, f), e)
    reg = load("rover_cell/versions.json")
    by = {
        e["layout"]["path"]: load(os.path.join(src, os.path.basename(e["layout"]["path"])))
        for e in reg["versions"]
    }
    reg["versions"] = [dict(v, status=by[v["layout"]["path"]]["status"]) for v in reg["versions"]]
    for v in reg["versions"]:
        v.pop("m8", None)
    dump(os.path.join(root, "rover_cell", "versions.json"), reg)
    cyc = [
        load(os.path.join(root, "rover_cell", "scores", n + ".json"))["mix"]["cycle_s_m%d" % k]
        for n, k in ((name, 9), (name, 8))
    ]
    for n, c in ((name, cyc[0]), (name + "_m8", cyc[1])):
        summary(os.path.join(root, "docs", "study", "seed2_%s.txt" % n), n, cycle_s=c)
    for order in ("999888", "888999"):
        summary(
            os.path.join(root, "docs", "rover-cell-line-mixed", "%s_%s.txt" % (name, order)), name
        )
    return root


def main():
    versions = load("rover_cell/versions.json")
    rc = [v for v in versions["versions"] if v["direction"] == "rover-cell"]
    chosen = [v for v in rc if v["status"] == "chosen"][-1]
    name = os.path.splitext(os.path.basename(chosen["layout"]["path"]))[0]
    other = os.path.splitext(
        os.path.basename([v for v in rc if v is not chosen and v.get("m8")][-1]["layout"]["path"])
    )[0]
    # The source file, not the derived registry: a rehash (task 464) reaches versions.json on main.
    committed_m8 = load(os.path.join("rover_cell", "versions", name + ".json")).get("m8")
    check(committed_m8 is not None, "the chosen version %s has no m8" % chosen["id"])

    # 1. add: a candidate's own file, no number; write numbers it next and keeps every given number.
    root = scratch(name, other)
    copy_name = name + "_copy"
    for d in ("layouts", "plans", "scores"):
        src = os.path.join(root, "rover_cell", d, name + ".json")
        data = open(src, "rb").read() + (
            b"\n" if d != "scores" else b""
        )  # not the registered bytes
        open(os.path.join(root, "rover_cell", d, copy_name + ".json"), "wb").write(data)
    before = {
        f: open(os.path.join(root, "rover_cell", "versions", f), "rb").read()
        for f in os.listdir(os.path.join(root, "rover_cell", "versions"))
    }
    args = (
        "add",
        "--layout",
        copy_name,
        "--title",
        "t",
        "--changed",
        "c",
        "--why",
        "w",
        "--competed-with",
        name,
    )
    code, out = run(REGISTRY, root, *args)
    check(code == 0, "registry.py add refused a candidate: %s" % out)
    got = load(os.path.join(root, "rover_cell", "versions", copy_name + ".json"))
    check(
        got.get("status") == "candidate" and "id" not in got and "recording" not in got,
        "add wrote %r" % {k: got.get(k) for k in ("status", "id", "recording")},
    )
    after = {
        f: open(os.path.join(root, "rover_cell", "versions", f), "rb").read()
        for f in os.listdir(os.path.join(root, "rover_cell", "versions"))
    }
    check(
        set(after) - set(before) == {copy_name + ".json"}
        and all(after[f] == before[f] for f in before),
        "add changed a file other than its own",
    )
    code, out = run(REGISTRY, root, *args)
    check(code == 2 and "registered" in out, "a second add was not refused: %d %s" % (code, out))
    with open(os.path.join(root, "rover_cell", "versions", copy_name + ".gif"), "wb") as f:
        f.write(b"GIF89a")  # Its uncaptioned recording (add.sh); only its being there is read here.
    reg = load(os.path.join(root, "rover_cell", "versions.json"))
    top = max(int(v["id"][1:]) for v in reg["versions"])
    # A branch's own candidates, registered and not yet numbered (task 490), are numbered beside it.
    given = {v["layout"]["path"] for v in reg["versions"]}
    vdir = os.path.join(root, "rover_cell", "versions")
    pending = sum(
        1
        for f in os.listdir(vdir)
        if f.endswith(".json")
        and f not in ("directions.json", copy_name + ".json")
        and load(os.path.join(vdir, f)).get("layout", {}).get("path") not in given
    )
    code, out = run(REGISTRY, root, "list")
    line = [x for x in out.splitlines() if copy_name in x]
    print("1. list: %s" % (line[0] if line else out.strip()[:200]))
    number = (
        int(line[0][1 : line[0].index("\t")])
        if line and line[0].startswith("v") and "\t" in line[0]
        else -1
    )
    check(
        code == 0 and line and "\tcandidate" in line[0] and top + 1 <= number <= top + 1 + pending,
        "the new candidate is not numbered v%02d..v%02d: %s"
        % (top + 1, top + 1 + pending, out[-300:]),
    )
    reg2 = json.loads(json.dumps(reg))
    reg2["versions"][-1]["layout"]["path"] = (
        "rover_cell/layouts/elsewhere.json"  # a number given to another
    )
    dump(os.path.join(root, "rover_cell", "versions.json"), reg2)
    code, out = run(REGISTRY, root, "list")
    check(
        code == 2 and "never changes" in out,
        "a changed number was not refused: %d %s" % (code, out),
    )
    shutil.rmtree(root)

    # 2. Refusals, each naming its gate.
    cases = (
        "no twin",
        "twin gate",
        "twin moved",
        "clip",
        "mixed exit",
        "seed 2 mix",
        "not numbered",
    )
    for what in cases:
        root = scratch(name, other)
        r = os.path.join(root, "rover_cell")
        gate, want = "bay types", None
        if what == "no twin":
            for d in ("layouts", "plans", "scores"):
                os.remove(os.path.join(r, d, name + "_m8.json"))
            want = "no 8-module type"
        elif what == "twin gate":
            p = os.path.join(r, "scores", name + "_m8.json")
            card = load(p)
            card["gates"][1]["pass"] = False
            dump(p, card)
            want = "fails a gate"
        elif what == "twin moved":
            p = os.path.join(r, "layouts", name + "_m8.json")
            l8 = load(p)
            l8["arms"][0]["base_pos"][1] += 0.1
            dump(p, l8)
            want = "not one cell"
        elif what == "clip":
            p = os.path.join(r, "physics", name + ".json")
            rec = load(p)
            rec["arm_steps"][0]["torque_ratio"][1] = 1.0
            dump(p, rec)
            gate, want = "physics", "a clip"
        elif what == "mixed exit":
            summary(
                os.path.join(root, "docs", "rover-cell-line-mixed", name + "_888999.txt"),
                name,
                exit_code=1,
            )
            gate, want = "mixed runs", "exit 1"
        elif what == "seed 2 mix":
            limit = json.load(open("layout/gate_rules.json"))["gates"]["s_per_module"][
                "limit"
            ]  # task 453
            summary(
                os.path.join(root, "docs", "study", "seed2_%s.txt" % name),
                name,
                cycle_s=limit * 17 - 100.0,
            )
            summary(
                os.path.join(root, "docs", "study", "seed2_%s_m8.txt" % name),
                name + "_m8",
                cycle_s=100.0,
            )
            gate, want = "seed 2", "not under %.1f" % limit
        else:
            p = os.path.join(r, "versions.json")
            reg = load(p)
            reg["versions"] = [
                v for v in reg["versions"] if not v["layout"]["path"].endswith("/%s.json" % name)
            ]
            dump(p, reg)
            gate, want = "landed", "no number"
        code, out = run(PROMOTE, root, "flip", name)
        print("2. %s: exit %d: %s" % (what, code, out.strip().splitlines()[-1][:200]))
        check(
            code == 1 and "fails %s" % gate in out.splitlines()[-1] and want in out,
            "promote with %s was not refused for %s (%s): %d %s" % (what, gate, want, code, out),
        )
        check(
            load(os.path.join(r, "versions", name + ".json"))["status"] == "candidate",
            "a refused promotion changed the candidate (%s)" % what,
        )
        shutil.rmtree(root)

    # 3a. Task 493: a layout with a canopy (the chosen one, and v61 line Q with SAXM cups), a candidate on a tree
    # where another version is chosen, is refused for that gate alone, naming the canopy and the owner's rule.
    names = [
        n
        for n in dict.fromkeys((name, "rover_cell_line_q_saxm"))
        if os.path.isfile(os.path.join("rover_cell", "versions", n + ".json")) and has_canopy(n)
    ]
    for n in names:
        root = scratch(n, other if n == name else name)
        code, out = run(PROMOTE, root, "gates", n)
        last = out.strip().splitlines()[-1]
        print("3a. %s with its canopy: exit %d: %s" % (n, code, last[:200]))
        check(
            code == 1
            and last.endswith("fails no canopy")
            and "carr" in out
            and "a canopy" in out
            and "the owner's rule" in out,
            "%s with a canopy was not refused for it alone: %s" % (n, out),
        )
        shutil.rmtree(root)
    if has_canopy(name):
        other = name
        name = os.path.splitext(
            os.path.basename(
                [
                    v
                    for v in rc
                    if v.get("m8")
                    and not has_canopy(os.path.splitext(os.path.basename(v["layout"]["path"]))[0])
                ][-1]["layout"]["path"]
            )
        )[0]
        committed_m8 = load(os.path.join("rover_cell", "versions", name + ".json")).get("m8")

    # 3. The committed files: every gate passes; the flip changes two files.
    root = scratch(name, other)
    for n in (name, name + "_m8"):
        p = os.path.join(root, "rover_cell", "scores", n + ".json")
        card = load(p)
        if any(g["name"] == "motor_torque_ratio" and not g["pass"] for g in card["gates"]):
            code, out = run(PROMOTE, root, "gates", name)
            check(
                code == 1 and "motor_torque_ratio" in out,
                "a failing torque gate was not refused: %s" % out,
            )
            for g in card["gates"]:
                g["pass"] = True if g["name"] == "motor_torque_ratio" else g["pass"]
            card.get("mix", {}).get("torque_m8", {})["pass"] = True
            dump(p, card)
    src = os.path.join(root, "rover_cell", "versions")
    before = {f: open(os.path.join(src, f), "rb").read() for f in os.listdir(src)}
    code, out = run(PROMOTE, root, "flip", name)
    print("3. %s, %s chosen: exit %d: %s" % (name, other, code, " ".join(out.split())[:300]))
    check(code == 0, "promote refused the committed files: %s" % out)
    after = {f: open(os.path.join(src, f), "rb").read() for f in os.listdir(src)}
    moved = sorted(f for f in after if after[f] != before.get(f))
    check(moved == sorted([name + ".json", other + ".json"]), "the flip changed %s" % moved)
    got, old = load(os.path.join(src, name + ".json")), load(os.path.join(src, other + ".json"))
    check(
        got["status"] == "chosen" and old["status"] == "superseded",
        "statuses %s / %s" % (got["status"], old["status"]),
    )
    check(
        got.get("m8") == committed_m8,
        "the flip wrote m8 %r, the registry holds %r" % (got.get("m8"), committed_m8),
    )
    shutil.rmtree(root)

    print("%d fault(s)" % len(fails))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
