#!/usr/bin/env python3
"""films_test (task 462): the site films' generator (tools/publish/films.py) is stale when, and only when, what
its records read moved. In a copy of the files the site model and the films read: a fresh stamp vouches for the
films; a docs-only change keeps them fresh; a change to the reference site makes the site film stale (not
Benban's), a change to the Benban site file makes Benban's stale (not the site's), a change to a film's script
makes its film stale, and a record edited by hand makes its film stale. Runs no model and no ffmpeg."""

import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import films  # noqa: E402
import publish  # noqa: E402

failures = []


def check(ok, what):
    if not ok:
        failures.append(what)


def copy(tree, rel):
    src, dst = os.path.join(ROOT, rel), os.path.join(tree, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    (shutil.copytree if os.path.isdir(src) else shutil.copy2)(src, dst)


def edit(tree, rel, f):
    path = os.path.join(tree, rel)
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(f(text))


tree = tempfile.mkdtemp(prefix="films_test-")
try:
    for rel in (
        "site",
        "interfaces/rover_envelope.json",
        "rover_cell/versions.json",
        "rover_cell/scores",
        "field_placement/records/mix_sweep.txt",
        "tools/video/site_film.sh",
        "tools/video/site_film_second.sh",
        "tools/video/landing_films.sh",
    ):
        copy(tree, rel)
    for name, (record, outs, _, _) in films.FILMS.items():
        for rel in outs:
            os.makedirs(os.path.dirname(os.path.join(tree, rel)), exist_ok=True)
            with open(os.path.join(tree, rel), "w") as f:
                f.write('{"film": "%s"}\n' % rel)
    stamp = {}
    for name in films.FILMS:
        fp, commit = films.fingerprint(tree, name)
        stamp[name] = {"fingerprint": fp, "commit": commit, "record": films.record_hash(tree, name)}
    with open(os.path.join(tree, films.STAMP), "w") as f:
        json.dump(stamp, f)

    def stale():
        return films.stale(tree)

    check(stale() == [], "a fresh stamp vouches for both films: %s" % stale())
    os.makedirs(os.path.join(tree, "docs"), exist_ok=True)
    with open(os.path.join(tree, "docs", "notes.md"), "w") as f:
        f.write("a docs-only change\n")
    edit(tree, "site/README.md", lambda t: t + "\na docs-only line\n") if os.path.isfile(
        os.path.join(tree, "site/README.md")
    ) else None
    check(stale() == [], "a docs-only change keeps both films fresh: %s" % stale())

    ref = "site/reference_site.json"
    keep = open(os.path.join(tree, ref)).read()
    edit(tree, ref, lambda t: json.dumps(dict(json.loads(t), films_test=1), indent=2))
    check(
        stale() == ["site"],
        "a change to the reference site makes the site film stale only: %s" % stale(),
    )
    edit(tree, ref, lambda t: keep)
    check(stale() == [], "the reference site put back: fresh again: %s" % stale())

    edit(tree, films.BENBAN_SITE, lambda t: json.dumps(dict(json.loads(t), films_test=1), indent=2))
    check(
        stale() == ["benban"],
        "a change to Benban's site file makes Benban's film stale only: %s" % stale(),
    )
    shutil.copy2(os.path.join(ROOT, films.BENBAN_SITE), os.path.join(tree, films.BENBAN_SITE))

    edit(tree, films.US_SITE, lambda t: json.dumps(dict(json.loads(t), films_test=1), indent=2))
    check(
        stale() == ["us"],
        "a change to the US site file makes the US film stale only (task 472): %s" % stale(),
    )
    shutil.copy2(os.path.join(ROOT, films.US_SITE), os.path.join(tree, films.US_SITE))

    edit(tree, "tools/video/site_film.sh", lambda t: t + "\n# films_test\n")
    check(stale() == ["site"], "a change to site_film.sh makes the site film stale: %s" % stale())
    shutil.copy2(
        os.path.join(ROOT, "tools/video/site_film.sh"),
        os.path.join(tree, "tools/video/site_film.sh"),
    )

    edit(tree, "docs/site-benban/benban_night.json", lambda t: t + " ")
    check(stale() == ["benban"], "a record edited by hand makes its film stale: %s" % stale())
finally:
    shutil.rmtree(tree, ignore_errors=True)

# publish.py's site-films generator writes what films.py records.
gen = [g for g in publish.GENERATORS if g.name == "site-films"]
check(
    gen
    and sorted(gen[0].files)
    == sorted({f for v in films.FILMS.values() for f in v[1]} | {films.STAMP}),
    "publish.py's site-films files are films.py's outputs and its stamp",
)
check(gen and gen[0].entries == films.ENTRIES, "publish.py's site-films entries are films.py's")
check(
    [g.name for g in publish.GENERATORS][:2] == ["versions", "site-films"],
    "site-films runs first after versions (task 452: the registry, which every generator reads)",
)

if failures:
    print("\n".join("FAIL: " + f for f in failures))
    sys.exit(1)
print("films_test: ok")
