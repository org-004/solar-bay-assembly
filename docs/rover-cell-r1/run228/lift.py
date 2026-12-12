"""Every arm's servos lifted: a copy of models/ with each <position> actuator's
forcerange four times the committed one (task 228, R3; task 220 lifted only the
KR 20 and KR 10, docs/rover-cell-r1/run220/lift.diff).

    python3 -I docs/rover-cell-r1/run228/lift.py MODELS_COPY

MODELS_COPY is a copy of the runfiles' models/ tree (cp -rL); run_physics then
runs with MODELS_DIR=MODELS_COPY, and offset.py --lifted 4 --all-arms reads it.
"""

import glob
import re
import sys

PATTERN = r'forcerange="([-0-9.e]+) ([-0-9.e]+)"'


def lift(m):
    return 'forcerange="%r %r"' % (float(m.group(1)) * 4, float(m.group(2)) * 4)


for path in glob.glob(sys.argv[1] + "/*.xml"):
    with open(path) as f:
        text = f.read()
    with open(path, "w") as f:
        f.write(re.sub(PATTERN, lift, text))
