#!/usr/bin/env python3
"""format: one formatter for each language, at one pinned version, over every tracked file.

    python3 tools/format.py            rewrite the files that are not formatted
    python3 tools/format.py --check    name them and exit 1 (tools/check.sh and CI)
    python3 tools/format.py PATH...    only these files or directories

C++ (*.cc, *.h) is formatted by clang-format with .clang-format, Bazel files
(BUILD.bazel, MODULE.bazel, *.bzl) by buildifier, Python (*.py) by ruff with
ruff.toml. Formatting is never a choice made in a change: whatever these tools
write is the format.

The tools are not the machine's. TOOLS names each one's release file for
Linux on arm64 and x86-64 with its SHA-256; the file is downloaded once into
the cache ($XDG_CACHE_HOME or ~/.cache, under sba-format/), checked against
the digest and run from there, so every machine and CI format alike. To move
to a new version, change its URLs and digests here and run this file: the
change that results is that version's.
"""

import argparse
import concurrent.futures
import hashlib
import os
import pathlib
import platform
import stat
import subprocess
import sys
import urllib.request
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent

PYPI = "https://files.pythonhosted.org/packages/"
BUILDTOOLS = "https://github.com/bazelbuild/buildtools/releases/download/"

# tool: (version, the executable inside a wheel or None for a bare binary, {machine: (url, sha256)}).
TOOLS = {
    "clang-format": (
        "23.1.5",
        "clang_format/data/bin/clang-format",
        {
            "aarch64": (
                PYPI
                + "24/6c/ecb0739fb3f1798098f4b63c0e22aa0fd5a1d639f3ae4235f8155935a1ef/"
                + "clang_format-23.1.5-py2.py3-none-manylinux_2_26_aarch64.manylinux_2_28_aarch64.whl",
                "e8037e12eae19a9779e01ca6719b8d7f6a939ade8869b061912551c9748a27ad",
            ),
            "x86_64": (
                PYPI
                + "0e/cc/06adcfb7dfaea4d2c1929202021d4afcdc26915dc75fc0c72d63855da553/"
                + "clang_format-23.1.5-py2.py3-none-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl",
                "d97ce49911ba8c89ef3f3c0735a9c7818e4780ab4812c67d1c5fcd829d16ae52",
            ),
        },
    ),
    "ruff": (
        "0.17.6",
        "ruff-0.17.6.data/scripts/ruff",
        {
            "aarch64": (
                PYPI
                + "eb/11/f3032684dcb3a676d7924545153d76fb56f76753e038f2ea650b99c71bdf/"
                + "ruff-0.17.6-py3-none-manylinux_2_17_aarch64.manylinux2014_aarch64.whl",
                "435241c61af5909a022f76219d3d1bf24730dc1bf0acabb5ddf4b569ab3cbb30",
            ),
            "x86_64": (
                PYPI
                + "be/48/3df7d81249fd69ee6a49519b149fb5d11e13118fd7d0e8d65329a237087b/"
                + "ruff-0.17.6-py3-none-manylinux_2_17_x86_64.manylinux2014_x86_64.whl",
                "aa3b08254a732acba246891089a152c47c5733dc36b8ecb76ce8602f8326e5e4",
            ),
        },
    ),
    "buildifier": (
        "10.3.0",
        None,
        {
            "aarch64": (
                BUILDTOOLS + "v10.3.0/buildifier-linux-arm64",
                "fd1aac1714bd0beb9a905b780151e305ec550f0acf2e039677015f06703dea25",
            ),
            "x86_64": (
                BUILDTOOLS + "v10.3.0/buildifier-linux-amd64",
                "5593d3228f4b1d81a43d6f9672dccd9c09bb760352e5c990250475f03f541e0a",
            ),
        },
    ),
}


def cache_dir():
    base = os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache")
    return pathlib.Path(base) / "sba-format"


def tool(name):
    """The path of the pinned executable, downloaded and verified on first use."""
    _, member, files = TOOLS[name]
    machine = platform.machine()
    if platform.system() != "Linux" or machine not in files:
        sys.exit(
            f"format: no pinned {name} for {platform.system()} {machine} (tools/format.py, TOOLS)"
        )
    url, digest = files[machine]
    path = cache_dir() / digest / name
    if path.exists():
        return path
    with urllib.request.urlopen(url, timeout=120) as response:
        blob = response.read()
    found = hashlib.sha256(blob).hexdigest()
    if found != digest:
        sys.exit(f"format: {url} has SHA-256 {found}, not the pinned {digest}")
    path.parent.mkdir(parents=True, exist_ok=True)
    scratch = path.with_name(f"{name}.{os.getpid()}")
    if member is None:
        scratch.write_bytes(blob)
    else:
        download = scratch.with_suffix(".whl")
        download.write_bytes(blob)
        with zipfile.ZipFile(download) as wheel:
            scratch.write_bytes(wheel.read(member))
        download.unlink()
    scratch.chmod(scratch.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    scratch.replace(path)  # Atomic: two runs at once both end with a whole file.
    return path


def language(path):
    name = os.path.basename(path)
    if name.endswith((".cc", ".h")):
        return "c++"
    if name.endswith(".bzl") or name in ("BUILD.bazel", "MODULE.bazel"):
        return "bazel"
    if name.endswith(".py"):
        return "python"
    return None


def tracked(paths):
    """The tracked files under paths (the whole tree when none is given), by language."""
    out = subprocess.run(
        ["git", "ls-files", "-z", "--", *paths],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    by_language = {"c++": [], "bazel": [], "python": []}
    for path in out.split("\0"):
        # A tracked file that is gone from the working tree is the change's to remove.
        if path and language(path) and (ROOT / path).is_file():
            by_language[language(path)].append(path)
    return by_language


def batches(files, size):
    return [files[i : i + size] for i in range(0, len(files), size)]


def run(command):
    return subprocess.run(command, cwd=ROOT, capture_output=True, text=True)


def clang_format(files, check):
    """The files clang-format would change (check) or an empty list after rewriting them."""
    binary = str(tool("clang-format"))
    mode = ["--dry-run", "--Werror"] if check else ["-i"]
    unformatted = []

    def one(batch):
        if not check:
            done = run([binary, "--style=file", *mode, *batch])
            if done.returncode:
                sys.exit(f"format: clang-format failed:\n{done.stderr}")
            return []
        # --dry-run names a file once for each place it would change.
        done = run([binary, "--style=file", *mode, "--ferror-limit=1", *batch])
        return sorted(
            {line.split(":", 1)[0] for line in done.stderr.splitlines() if ": error:" in line}
        )

    with concurrent.futures.ThreadPoolExecutor(max_workers=os.cpu_count() or 1) as pool:
        for found in pool.map(one, batches(files, 16)):
            unformatted += found
    return unformatted


def buildifier(files, check):
    binary = str(tool("buildifier"))
    done = run([binary, "-lint=off", "-mode=check" if check else "-mode=fix", *files])
    if not check:
        if done.returncode:
            sys.exit(f"format: buildifier failed:\n{done.stderr}")
        return []
    # "path # reformat" for each file it would change; exit 4 when there is one.
    if done.returncode not in (0, 4):
        sys.exit(f"format: buildifier failed:\n{done.stderr}")
    return [line.split(" # ", 1)[0] for line in done.stderr.splitlines() if " # " in line]


def ruff(files, check):
    binary = str(tool("ruff"))
    unformatted = []
    for batch in batches(files, 200):
        done = run([binary, "format", "--no-cache", *(["--check"] if check else []), *batch])
        if done.returncode not in ((0, 1) if check else (0,)):
            sys.exit(f"format: ruff failed:\n{done.stderr}")
        unformatted += [
            line[len("Would reformat: ") :]
            for line in done.stdout.splitlines()
            if line.startswith("Would reformat: ")
        ]
    return unformatted


def main():
    parser = argparse.ArgumentParser(
        description="Format C++, Bazel and Python files with the pinned formatters."
    )
    parser.add_argument(
        "--check", action="store_true", help="name the unformatted files and exit 1"
    )
    parser.add_argument(
        "paths", nargs="*", help="files or directories (default: every tracked file)"
    )
    args = parser.parse_args()

    files = tracked(args.paths)
    unformatted = []
    for name, formatter in (("c++", clang_format), ("bazel", buildifier), ("python", ruff)):
        if files[name]:
            unformatted += formatter(files[name], args.check)
    count = sum(len(v) for v in files.values())
    if unformatted:
        for path in sorted(unformatted):
            print(f"format: not formatted: {path}")
        print(f"format: {len(unformatted)} of {count} files; fix with: python3 tools/format.py")
        return 1
    print(f"format: ok ({count} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
