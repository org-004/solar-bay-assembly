#!/usr/bin/env python3
"""Task 197 R1: registering a rover-cell version as chosen needs both types of bay.

On a scratch copy of the registry, the chosen layout and its 8-module twin
(their layouts, plans and scores), tools/evolution/pages.py:
  1. `add --status chosen` of a copy of the chosen layout without its _m8 files
     is refused, naming the missing type;
  2. `add-m8` of the chosen version is refused when the twin's scorecard fails a
     gate, and when the twin has a station moved (not one cell);
  3. `add-m8` of the chosen version with the committed files passes and writes
     the "m8" entry the committed registry holds; when a committed card fails
     its motor_torque_ratio gate (since task 220: the chosen version's pin and
     bolt arms are gated and above the limit), it is refused for that gate,
     and accepted with that gate marked passing in the scratch copy;
  4. `add --status candidate` of the copy is not refused for the missing type.
Exit 0 when all hold.
"""
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile

PAGES = "tools/evolution/pages.py"
fails = []


def check(ok, what):
    if not ok:
        fails.append(what)
        print("FAIL: " + what)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dump(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        f.write(json.dumps(obj, indent=2) + "\n")


def pages(root, *args):
    p = subprocess.run([sys.executable, "-I", "-B", PAGES, *args, "--root", root],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return p.returncode, p.stdout + p.stderr


def scratch(versions, name):
    root = tempfile.mkdtemp(prefix="register_test_")
    for d in ("layouts", "plans", "scores"):
        os.makedirs(os.path.join(root, "rover_cell", d))
    shutil.copytree("rover_cell/bay_count", os.path.join(root, "rover_cell", "bay_count"))
    for n in (name, name + "_m8"):
        for d in ("layouts", "plans", "scores"):
            shutil.copy(os.path.join("rover_cell", d, n + ".json"), os.path.join(root, "rover_cell", d))
    dump(os.path.join(root, "rover_cell", "versions.json"), versions)
    return root


def main():
    versions = load("rover_cell/versions.json")
    chosen = [v for v in versions["versions"] if v["direction"] == "rover-cell" and v["status"] == "chosen"][-1]
    name = os.path.splitext(os.path.basename(chosen["layout"]["path"]))[0]
    committed_m8 = chosen.get("m8")
    check(committed_m8 is not None, "the chosen version %s has no m8" % chosen["id"])
    bare = copy.deepcopy(versions)
    for v in bare["versions"]:
        v.pop("m8", None)

    # 1. A copy of the chosen layout without its _m8 files, as chosen: refused.
    root = scratch(bare, name)
    copy_name = name + "_copy"
    lay = load(os.path.join(root, "rover_cell", "layouts", name + ".json"))
    lay["name"] = copy_name
    dump(os.path.join(root, "rover_cell", "layouts", copy_name + ".json"), lay)
    with open(os.path.join(root, "rover_cell", "plans", name + ".json"), "rb") as f:
        plan = f.read()
    with open(os.path.join(root, "rover_cell", "plans", copy_name + ".json"), "wb") as f:
        f.write(plan + b"\n")   # Not the registered plan's bytes.
    shutil.copy(os.path.join(root, "rover_cell", "scores", name + ".json"),
                os.path.join(root, "rover_cell", "scores", copy_name + ".json"))
    args = ("add", "--layout", copy_name, "--title", "t", "--changed", "c", "--why", "w",
            "--recording", "docs/evolution/x.gif")
    code, out = pages(root, *args, "--status", "chosen")
    print("1. chosen copy without _m8: exit %d: %s" % (code, out.strip()[:300]))
    check(code == 2 and "no 8-module type" in out and copy_name + "_m8" in out,
          "a chosen copy without its _m8 files was not refused: %d %s" % (code, out))
    check(load(os.path.join(root, "rover_cell", "versions.json")) == bare, "the refused add changed the registry")
    # 4. The same as a candidate: not refused for the type.
    code, out = pages(root, *args, "--status", "candidate")
    check(code == 0, "a candidate without _m8 was refused: %s" % out)
    shutil.rmtree(root)

    # 2. The twin fails a gate; the twin has a station moved.
    for what in ("gate", "moved"):
        root = scratch(bare, name)
        if what == "gate":
            p = os.path.join(root, "rover_cell", "scores", name + "_m8.json")
            card = load(p)
            card["gates"][1]["pass"] = False
            dump(p, card)
            want = "fails a gate"
        else:
            p = os.path.join(root, "rover_cell", "layouts", name + "_m8.json")
            l8 = load(p)
            l8["arms"][0]["base_pos"][1] += 0.1
            dump(p, l8)
            want = "not one cell"
        code, out = pages(root, "add-m8", chosen["id"])
        print("2. twin with %s: exit %d: %s" % (what, code, out.strip()[:300]))
        check(code == 2 and want in out, "add-m8 with the twin's %s was not refused: %d %s" % (what, code, out))
        shutil.rmtree(root)

    # 3. The committed files: accepted, the committed entry; refused for the
    # torque gate when a committed card fails it (task 220), then accepted
    # with that gate marked passing.
    root = scratch(bare, name)
    torque_fails = []
    for n in (name, name + "_m8"):
        p = os.path.join(root, "rover_cell", "scores", n + ".json")
        card = load(p)
        for g in card["gates"]:
            if g["name"] == "motor_torque_ratio" and not g["pass"]:
                torque_fails.append(n)
    if torque_fails:
        code, out = pages(root, "add-m8", chosen["id"])
        print("3. committed files, %s failing the torque gate: exit %d: %s" % (
            ", ".join(torque_fails), code, out.strip()[:200]))
        check(code == 2 and "fails a gate: motor_torque_ratio" in out,
              "add-m8 with a failing torque gate was not refused: %d %s" % (code, out))
        for n in torque_fails:
            p = os.path.join(root, "rover_cell", "scores", n + ".json")
            card = load(p)
            for g in card["gates"]:
                if g["name"] == "motor_torque_ratio":
                    g["pass"] = True
            card.get("mix", {}).get("torque_m8", {})["pass"] = True
            dump(p, card)
    code, out = pages(root, "add-m8", chosen["id"])
    print("3. committed files: exit %d: %s" % (code, out.strip()[:200]))
    check(code == 0, "add-m8 refused the committed files: %s" % out)
    got = [v for v in load(os.path.join(root, "rover_cell", "versions.json"))["versions"]
           if v["id"] == chosen["id"]][0]
    check(got.get("m8") == committed_m8, "add-m8 wrote %r, the registry holds %r" % (got.get("m8"), committed_m8))
    shutil.rmtree(root)

    print("%d fault(s)" % len(fails))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
