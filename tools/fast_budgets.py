"""Ratchet the existing small+medium suite toward observed small tests."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

EXCEPTIONS = "tools/fast_budget_exceptions.txt"


def inventory(xml):
    """Use expanded rules, including macro-generated tests. Omitted sizes are errors."""
    selected, exceptions = set(), set()
    for rule in ET.fromstring(xml).findall("rule"):
        name = rule.attrib["name"]
        attrs = {x.get("name"): x.get("value") for x in rule}
        if "size" not in attrs:
            raise ValueError(f"{name}: declare size explicitly")
        if attrs["size"] in ("large", "enormous"):
            continue
        if attrs["size"] not in ("small", "medium"):
            raise ValueError(f"{name}: unknown test size")
        reasons = []
        if attrs["size"] == "medium":
            reasons.append("medium")
        if "timeout" in attrs:
            reasons.append("timeout=" + attrs["timeout"])
        if attrs["size"] == "small":
            for tag in rule.findall("./list[@name='tags']/string"):
                value = tag.attrib["value"]
                if value in ("local", "no-sandbox", "manual") or value.startswith(
                        ("resources:memory:", "cpu:", "resources:cpu:")):
                    reasons.append(value)
            if attrs.get("local") == "true":
                reasons.append("local")
        if reasons:
            exceptions.update(f"{name} {reason}" for reason in set(reasons))
        else:
            selected.add(name)
    return selected, exceptions


def entries(text):
    return {line.strip() for line in text.splitlines() if line.strip() and not line.startswith("#")}


def check(actual, allowed, previous):
    problems = []
    for label, items in [("new exception", allowed - previous),
                         ("unapproved exception", actual - allowed),
                         ("remove stale exception", allowed - actual)]:
        problems.extend(f"{label}: {item}" for item in sorted(items))
    if problems:
        raise ValueError("\n".join(problems))


def select(xml, allowed, previous):
    targets, actual = inventory(xml)
    memory = {name for name in targets if f"{name} MEMORY" in allowed}
    actual.update(f"{name} MEMORY" for name in memory)
    check(actual, allowed, previous)
    return targets - memory, memory


def verify_reports(targets, output, expected="PASS"):
    seen = set()
    for line in output.splitlines():
        if line.startswith("BUDGET {"):
            report = json.loads(line[7:])
            if report["size"] != "small" or report["outcome"] != expected:
                if expected == "MEMORY" and report["outcome"] == "PASS":
                    raise ValueError(f"remove stale exception: {report['target']} MEMORY")
                raise ValueError(line)
            seen.add(report["target"])
    if not targets or seen != targets:
        raise ValueError(f"missing reports: {sorted(targets - seen)}, unexpected: {sorted(seen - targets)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="compare exceptions with this git revision")
    parser.add_argument("--check-only", action="store_true")
    parser.add_argument("--probe-memory", action="store_true",
                        help="recheck the retained OOM cases separately")
    args = parser.parse_args()
    allowed = entries(Path(EXCEPTIONS).read_text())
    previous = allowed
    if args.base:
        tree = subprocess.check_output(["git", "ls-tree", args.base, "--", EXCEPTIONS])
        if tree:  # The initial rollout predates the exception file.
            previous = entries(subprocess.check_output(
                ["git", "show", f"{args.base}:{EXCEPTIONS}"], text=True))
    bazel = ["bazel"] if args.check_only else ["bazel", "--batch"]
    xml = subprocess.check_output([*bazel, "query", "tests(//...)", "--output=xml",
                                   "--noxml:default_values"])
    targets, memory = select(xml, allowed, previous)
    if len(targets) < 73:
        raise ValueError(f"fast budget coverage fell below 73 targets: {len(targets)}")
    exempt = {line.split()[0] for line in allowed}
    print(f"Fast budgets: {len(targets)} enforced, {len(exempt)} legacy tests run in the ordinary suite", flush=True)
    if args.check_only:
        return
    if args.probe_memory:
        targets = memory
        if not targets:
            return
    run = subprocess.run([*bazel, "test", "--config=fast-budgets", *sorted(targets)],
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if run.returncode and not (args.probe_memory and run.returncode == 3):
        print(run.stdout)
        sys.exit(run.returncode)
    verify_reports(targets, run.stdout, "MEMORY" if args.probe_memory else "PASS")
    print(f"Verified {len(targets)} observer reports")


if __name__ == "__main__":
    try:
        main()
    except ValueError as error:
        sys.exit(str(error))
