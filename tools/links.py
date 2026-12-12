#!/usr/bin/env python3
"""Fails when a README names a file that is not in the checkout.

    python3 tools/links.py [ROOT]

Reads README.md, AGENTS.md and every */README.md under ROOT (default: the
checkout this script is in) and prints file:line for each
  - relative Markdown link, [text](target) or [ref]: target, whose target
    (without #fragment) does not exist, from the document's directory
    (a target starting with / from ROOT); and each
  - backticked repository path, `dir/file.ext` or `dir/`, that exists neither
    from ROOT nor from the document's directory. Only a token with a / and no
    space that ends in / or in a file extension counts; tokens starting with
    //, -, $, /, ~ or http, or holding a pattern or placeholder (* ? < > { } [ ]
    : @ =) are left alone.
Fenced code blocks are skipped. Exit status 0 when all resolve, 1 otherwise.
Its test is //tools:links_test.
"""

import glob
import os
import re
import sys

LINK = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
REFDEF = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*<?(\S+?)>?(?:\s+.*)?$")
CODE = re.compile(r"`([^`\n]+)`")
FENCE = re.compile(r"^\s*(```|~~~)")
SKIP_START = ("//", "-", "$", "/", "~", "http")
SKIP_CHARS = set("*?<>{}[]:@= ")


def documents(root):
    names = ["README.md", "AGENTS.md"] + sorted(
        os.path.relpath(p, root) for p in glob.glob(os.path.join(root, "*", "README.md"))
    )
    return [n for n in names if os.path.isfile(os.path.join(root, n))]


def is_path(token):
    """A backticked token that looks like a repository path."""
    if "/" not in token or token.startswith(SKIP_START) or SKIP_CHARS & set(token):
        return False
    return (
        token.endswith("/") or re.search(r"\.[A-Za-z0-9]+$", token.rsplit("/", 1)[-1]) is not None
    )


def is_relative_link(target):
    return not (re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target) or target.startswith("#"))


def problems(root, doc):
    here = os.path.dirname(os.path.join(root, doc))
    out, fenced = [], False
    with open(os.path.join(root, doc), encoding="utf-8") as f:
        lines = f.read().splitlines()
    for n, line in enumerate(lines, 1):
        if FENCE.match(line):
            fenced = not fenced
            continue
        if fenced:
            continue
        for token in CODE.findall(line):
            if is_path(token) and not (
                os.path.exists(os.path.join(root, token))
                or os.path.exists(os.path.join(here, token))
            ):
                out.append("%s:%d: `%s` is not in the checkout" % (doc, n, token))
        targets = LINK.findall(CODE.sub("", line))
        m = REFDEF.match(line)
        if m:
            targets.append(m.group(1))
        for target in targets:
            if not is_relative_link(target):
                continue
            path = target.split("#", 1)[0].split("?", 1)[0]
            if not path:
                continue
            full = (
                os.path.join(root, path.lstrip("/"))
                if path.startswith("/")
                else os.path.join(here, path)
            )
            if not os.path.exists(full):
                out.append("%s:%d: link (%s) names nothing" % (doc, n, target))
    return out


def main(argv):
    root = (
        os.path.abspath(argv[1])
        if len(argv) > 1
        else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    )
    found = [p for doc in documents(root) for p in problems(root, doc)]
    for p in found:
        print(p)
    print("links: %s" % ("%d broken" % len(found) if found else "ok"))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
