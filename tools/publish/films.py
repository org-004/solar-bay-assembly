#!/usr/bin/env python3
"""The site films as a publish job generator (task 462): re-recorded on main when what their records read moved.

    python3 tools/publish/films.py stale          # prints the films whose stamp is not the tree's ("site",
                                                  # "benban", "us"); exit 1 when any is stale, else 0
    python3 tools/publish/films.py run [NAME ...] # re-records those (default: the stale ones) and stamps them
    python3 tools/publish/films.py proof [NAME ...]  # tools/check.sh's proof: each film's record and
                                                  # site_check.py, no ffmpeg (the tree may have uncommitted changes)
    python3 tools/publish/films.py check          # exit 1 when a film is stale (the job's check after its run)

site:   tools/video/site_film.sh: docs/site/{site.gif,site_close.gif,site.json}, the README's films only. Never the
        landing page's (docs/landing/site.mp4, site.jpg, films.json): those change only on the owner's word (C18, task
        495; tools/landing/README.md), so the job neither records nor stamps them, and no film here is stale because
        of them. Its fingerprint is the site model's (site_figures.fingerprint: what
        site_inputs.read returns, the model's code, the weather tables) with the film's own code.
benban: tools/video/site_film_second.sh with CASES=0 (benban_cases.json is site-figures'):
        docs/site-benban/{benban_night.gif,benban_night_frames.png,benban_night.json}. Its fingerprint is the
        Benban cases' (site_figures.site_fingerprint: every window of the site file, the model's code, the site
        file and its weather) with the film's own code.
us:     task 472, the US case by daylight within its permit: tools/video/site_film_second.sh with CASES=0 at
        site/sites/fifth_standard.json, window permit (fifth_standard_cases.json is site-figures'):
        docs/site-us/{fifth_standard_permit.gif,fifth_standard_permit_frames.png,fifth_standard_permit.json}. Its
        fingerprint is site_figures.site_fingerprint of the US site file (its windows, the model's code, the site file
        and its weather) with the film's own code.

The stamp docs/site/films_fingerprint.json holds, a film, the fingerprint it was recorded at, the commit and a
hash of its record (site.json, benban_night.json). A film is stale when there is no stamp, the fingerprint or
the record's hash is not the tree's, or one of its files is missing. ffmpeg's bytes differ from machine to
machine, so a film is recorded only when stale, never to compare. Standard library, ffmpeg and DejaVu fonts;
on a GitHub runner without them they are installed with apt-get.
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "site"))
import site_figures as sf  # noqa: E402

STAMP = "docs/site/films_fingerprint.json"
BENBAN_SITE = "site/sites/benban_16_2.json"
US_SITE = "site/sites/fifth_standard.json"
# name: (the record its stamp hashes, every file it writes, the film's own code it reads, the command)
FILMS = {
    "site": (
        "docs/site/site.json",
        ["docs/site/site.gif", "docs/site/site_close.gif", "docs/site/site.json"],
        ("site/site_film.py", "tools/video/site_film.sh"),
        ["tools/video/site_film.sh"],
    ),
    "benban": (
        "docs/site-benban/benban_night.json",
        [
            "docs/site-benban/benban_night.gif",
            "docs/site-benban/benban_night_frames.png",
            "docs/site-benban/benban_night.json",
        ],
        ("site/site_film.py", "tools/video/site_film_second.sh"),
        ["tools/video/site_film_second.sh"],
    ),
    "us": (
        "docs/site-us/fifth_standard_permit.json",
        [
            "docs/site-us/fifth_standard_permit.gif",
            "docs/site-us/fifth_standard_permit_frames.png",
            "docs/site-us/fifth_standard_permit.json",
        ],
        ("site/site_film.py", "tools/video/site_film_second.sh"),
        [
            "tools/video/site_film_second.sh",
            US_SITE,
            "permit",
            "docs/site-us",
            "fifth_standard_permit",
        ],
    ),
}
# The second sites' files and the window each film records (task 472).
SECOND = {"benban": (BENBAN_SITE, "night"), "us": (US_SITE, "permit")}
# The entries of a JSON file the films write: none. docs/landing/films.json is the owner's (C18, task 495): until then
# the site film wrote its "site" entry and the page's film with it.
ENTRIES = []
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def files_hash(tree, files):
    h = hashlib.sha256()
    for rel in files:
        with open(os.path.join(tree, rel), "rb") as f:
            h.update(rel.encode() + b"\0" + f.read())
    return h.hexdigest()[:16]


def fingerprint(tree, name):
    """(fingerprint, commit) of what the film's record and its own code read at tree."""
    own = FILMS[name][2]
    if name == "site":
        return sf.fingerprint(tree, own)
    site, _ = SECOND[name]
    fp, commit = sf.site_fingerprint(
        tree, os.path.join(os.path.abspath(tree), site), **({"code": ()} if name == "us" else {})
    )
    return hashlib.sha256((fp + files_hash(tree, own)).encode()).hexdigest()[:16], commit


def record_hash(tree, name):
    path = os.path.join(tree, FILMS[name][0])
    return (
        hashlib.sha256(open(path, "rb").read()).hexdigest()[:16] if os.path.isfile(path) else None
    )


def load_stamp(tree):
    path = os.path.join(tree, STAMP)
    return json.load(open(path)) if os.path.isfile(path) else {}


def why_stale(tree, name, stamp=None):
    """Why the committed film is not the tree's; None when it is."""
    st = (load_stamp(tree) if stamp is None else stamp).get(name)
    if not st:
        return "no stamp in %s" % STAMP
    missing = [f for f in FILMS[name][1] if not os.path.isfile(os.path.join(tree, f))]
    if missing:
        return "missing %s" % ", ".join(missing)
    fp, _ = fingerprint(tree, name)
    if st.get("fingerprint") != fp:
        return "the inputs' fingerprint is %s, the stamp's %s (recorded at %s)" % (
            fp,
            st.get("fingerprint"),
            st.get("commit"),
        )
    if st.get("record") != record_hash(tree, name):
        return "%s is not the record the stamp's run wrote" % FILMS[name][0]
    return None


def stale(tree=ROOT):
    return [n for n in FILMS if why_stale(tree, n)]


def tools():
    """ffmpeg and DejaVu fonts; installed on a GitHub runner that lacks them."""
    if shutil.which("ffmpeg") and os.path.isfile(FONT):
        return
    if not os.environ.get("GITHUB_ACTIONS"):
        sys.exit(
            "films: needs ffmpeg and DejaVu fonts (%s): apt-get install ffmpeg fonts-dejavu-core"
            % FONT
        )
    t0 = time.time()
    for cmd in (
        ["sudo", "apt-get", "update", "-qq"],
        [
            "sudo",
            "env",
            "DEBIAN_FRONTEND=noninteractive",
            "apt-get",
            "install",
            "-y",
            "-qq",
            "--no-install-recommends",
            "ffmpeg",
            "fonts-dejavu-core",
        ],
    ):
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
    print("films: installed ffmpeg and fonts (%.0f s)" % (time.time() - t0), flush=True)


def run(names):
    names = names or stale()
    if not names:
        print("films: every film is the tree's")
        return 0
    tools()
    stamp = load_stamp(ROOT)
    work = tempfile.mkdtemp(
        prefix="films-", dir=os.environ.get("RUNNER_TEMP") or os.path.expanduser("~")
    )
    try:
        for name in names:
            t0 = time.time()
            # FILMS_IN_PUBLISH: the job's earlier generators leave derived inputs (rover_cell/versions.json) uncommitted
            env = dict(os.environ, V=os.path.join(work, name), CASES="0", FILMS_IN_PUBLISH="1")
            env.pop("OWNER_WORDS", None)  # C18: the job never records the landing page's film
            p = subprocess.run(FILMS[name][3], cwd=ROOT, env=env, stdout=subprocess.PIPE, text=True)
            sys.stderr.write(p.stdout[-3000:])
            if p.returncode != 0:
                sys.exit("films: %s exited %d" % (" ".join(FILMS[name][3]), p.returncode))
            fp, commit = fingerprint(ROOT, name)
            stamp[name] = {"fingerprint": fp, "commit": commit, "record": record_hash(ROOT, name)}
            print(
                "films: %s recorded at %s in %.0f s" % (name, commit, time.time() - t0), flush=True
            )
    finally:
        shutil.rmtree(work, ignore_errors=True)
    with open(os.path.join(ROOT, STAMP), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(stamp, indent=2, sort_keys=True) + "\n")
    return 0


def proof(names):
    """Each film's record and its check at this tree, without ffmpeg (check.sh's proof in a worktree)."""
    work = tempfile.mkdtemp(prefix="films-proof-", dir=os.path.expanduser("~"))
    py = [sys.executable, "-B"]
    try:
        for name in names or list(FILMS):
            rec = os.path.join(work, name + ".jsonl.gz")
            args = (
                ["--site", SECOND[name][0], "--window", SECOND[name][1]] if name in SECOND else []
            )
            for cmd in (
                ["site/site_run.py"] + args + ["--record", rec],
                ["site/site_check.py", rec],
            ):
                subprocess.run(py + cmd, cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return 0


def main(argv):
    cmd, names = (argv[0] if argv else ""), argv[1:]
    bad = [n for n in names if n not in FILMS]
    if cmd not in ("stale", "run", "proof", "check") or bad:
        sys.exit(__doc__.strip().split("\n\n")[1])
    if cmd in ("stale", "check"):
        out = stale()
        for n in out:
            if cmd == "check":
                print("films: %s is stale: %s" % (n, why_stale(ROOT, n)))
        if cmd == "stale":
            print(" ".join(out))
        return 1 if out else 0
    return run(names) if cmd == "run" else proof(names)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
