#!/usr/bin/env python3
# Runs clang-tidy, appends "unit cpu wall" to $TIDY_LOG; extra args from $TIDY_EXTRA.
import os, resource, subprocess, sys, time, shlex
args = sys.argv[1:]
extra = shlex.split(os.environ.get("TIDY_EXTRA", ""))
t = time.time()
p = subprocess.run(["clang-tidy-18"] + extra + args)
r = resource.getrusage(resource.RUSAGE_CHILDREN)
with open(os.environ["TIDY_LOG"], "a") as f:
    f.write("%s %.2f %.2f %d\n" % (args[-1], r.ru_utime + r.ru_stime, time.time() - t, r.ru_maxrss))
sys.exit(p.returncode)
