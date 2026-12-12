#!/usr/bin/env python3
"""What the owner last approved of the public page (C18, task 495), and the test that holds the page to it.

    python3 tools/landing/approved.py            # the test (//tools/landing:approved_test): exit 1 when a film,
                                                 # poster, picture, the template, the styling, the drawings or
                                                 # the fonts differ from docs/landing/approved.json
    python3 tools/landing/approved.py record --words "THE OWNER'S WORDS" [--date YYYY-MM-DD] [PATH ...]
                                                 # records an approved change: the sha256 of PATH (default:
                                                 # every file that differs) with the date and the owner's words

C18 (the owner, 2026-12-10): the page's films, pictures, animations, layout and styling change only on the
owner's word; its figures follow main. docs/landing/approved.json holds the sha256 of each of those files as the
owner last approved them, and each approval: its date, the owner's words and the files it covered.
tools/video/landing_films.sh records it when given OWNER_WORDS. Standard library only.
"""

import datetime
import glob
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.dirname(os.path.dirname(HERE))
RECORD = "docs/landing/approved.json"
# The page's material: its films and posters, its pictures, template, styling, drawings and fonts.
PATTERNS = (
    "docs/landing/*.mp4",
    "docs/landing/*.jpg",
    "tools/landing/page.html",
    "tools/landing/style.css",
    "tools/landing/drawing.py",
    "tools/landing/fonts/*",
    "tools/landing/favicon.svg",
    "tools/landing/favicon.png",
    "tools/landing/apple-touch-icon.png",
)
RULE = (
    "The public page's films, pictures, animations, layout and styling change only on the owner's word "
    "(C18, the owner, 2026-12-10); its figures follow main."
)
HOW = (
    "If the owner approved this change, record their words with it: python3 tools/landing/approved.py record "
    '--words "<the owner\'s words>" [--date YYYY-MM-DD] PATH... (tools/video/landing_films.sh does this when '
    "given OWNER_WORDS), and commit docs/landing/approved.json with the change. Otherwise put the file back: "
    "git checkout origin/main -- PATH."
)


def sha256(tree, rel):
    with open(os.path.join(tree, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def present(tree):
    """The page's material in the tree: {path: sha256}."""
    out = {}
    for pat in PATTERNS:
        for path in glob.glob(os.path.join(tree, pat)):
            rel = os.path.relpath(path, tree).replace(os.sep, "/")
            if os.path.isfile(path):
                out[rel] = sha256(tree, rel)
    return out


def load(tree):
    with open(os.path.join(tree, RECORD), encoding="utf-8") as f:
        return json.load(f)


def differs(tree):
    """[(path, why)] where the tree's material is not what the owner last approved."""
    want, have = load(tree)["files"], present(tree)
    out = []
    for rel in sorted(set(want) | set(have)):
        if rel not in have:
            out.append((rel, "missing"))
        elif rel not in want:
            out.append((rel, "not approved (new)"))
        elif want[rel] != have[rel]:
            out.append((rel, "changed: sha256 %s, approved %s" % (have[rel][:12], want[rel][:12])))
    return out


def check(tree=TREE):
    bad = differs(tree)
    if not bad:
        doc = load(tree)
        last = doc["approvals"][-1]
        print(
            "approved: the page's %d films, pictures, template, styling, drawings and fonts are those the owner "
            "approved on %s" % (len(doc["files"]), last["date"])
        )
        return 0
    for rel, why in bad:
        print("FAIL: %s: %s" % (rel, why))
    print("FAIL: %s They differ from what the owner last approved (%s). %s" % (RULE, RECORD, HOW))
    return 1


def record(tree, words, date, paths):
    if not words.strip():
        sys.exit(
            "approved: no owner's words given; the page's films and design change only on the owner's word (C18)"
        )
    doc = load(tree)
    have = present(tree)
    paths = [p.replace(os.sep, "/") for p in paths] or [rel for rel, _ in differs(tree)]
    for rel in paths:
        if rel in have:
            doc["files"][rel] = have[rel]
        elif rel in doc["files"] and not os.path.exists(os.path.join(tree, rel)):
            del doc["files"][rel]
        else:
            sys.exit(
                "approved: %s is not one of the page's films, pictures or design files (%s)"
                % (rel, PATTERNS)
            )
    doc["approvals"].append({"date": date, "words": words, "files": sorted(paths)})
    with open(os.path.join(tree, RECORD), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(doc, indent=2, sort_keys=True) + "\n")
    print("approved: recorded %d file(s) approved on %s" % (len(paths), date))
    return 0


def main(argv):
    if not argv:
        return check()
    if argv[0] != "record":
        sys.exit(__doc__.strip().split("\n\n")[0])
    words, date, paths, i = None, datetime.date.today().isoformat(), [], 1
    while i < len(argv):
        if argv[i] in ("--words", "--date") and i + 1 < len(argv):
            if argv[i] == "--words":
                words = argv[i + 1]
            else:
                date = argv[i + 1]
            i += 2
        else:
            paths.append(argv[i])
            i += 1
    return record(TREE, words or "", date, paths)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
