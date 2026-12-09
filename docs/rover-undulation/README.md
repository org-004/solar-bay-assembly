# Crests and dips at the joint (task 285)

Which crests and dips at pile A (the pile behind the joint) the rover places, and why the others fail.

- `undulation285.py` (stdlib, `python3 -I docs/rover-undulation/undulation285.py`; output in
  `undulation285_output.txt`): run 169's geometry (branch `org/169-the-rover-on-sloped-and`, 45ab1d2)
  with today's envelope (pitch +-4.2 deg) and the 8-module bay at hold_2/hold_6, plus the check 169
  lacked: at engage the carried bay lies on the placed neck's axis, so its far part passes over pile B's
  open saddle. A dip larger than about the placed neck's own rise puts that axis below saddle B's floor:
  the far end lands on saddle B before the plain end reaches the neck (the scene's "jammed on the neck"
  and P6 timeouts). Crests bind on the masts' pitch at engage (9 modules 1.50 deg worst case).
- `sweeps/`: 20 draws a point (seed 1, 300 kN/m, `--each`) at acad3f8, both bays, pile tops 1.21 and
  1.47 m; the first line of each file is its command.
- `r5/`: run 254's dropped corners at 150 and 500 kN/m, 50 draws each at acad3f8.
- `fix/`: the same points for the 9-module bay's crests with P7's turn pivoting toward the face's rim
  (task 285, `field_placement/placement_control.cc`), and `--mix --sweep 100` on it.
- `296/`: task 296's landed tree (the pivot, P2's acceleration scale on long turns, the entry's ZV on soft sites): the twelve design-case points and the four just past the neck's rise (`und_*`, 20 draws, seed 1), 285's R5 corner at 150 kN/m (`r5_*`, 50 draws), and the ten standard sweeps (`mix100` for 300 kN/m; `b*_k150`, `b*_k200` here, `b*_k400`, `b*_k500` rerun after the entry's last change); the first line of each file is its command.
- `305/`: task 305's placed bay on the row's support (`--support row`, the default: the previous bay's neck end on its own pile 0.5 m back, the joint rigid or `--joint-k`) and the pitch offset at engage (`field_placement/engage_offset.h`). `rise305.py` (stdlib; output `rise305_output.txt`) is the exact Euler-Bernoulli rise of the 8-module bay, pile A a point (301) and at the scene's saddle edge. `r3/`: the 8's dip points, 20 draws each at 300 kN/m (`off_*` without the offset, `cN_*` with it at c = N mm, `r2_k` the 5.79e4 joint, 30 draws). `sweeps/`: the ten standard sweeps (`mix_300` for 300 kN/m) and `--mix`. The first line of each file is its command.
- `353/`: task 353's joint clearance for the 8's dip limit (0.65 / 0.70 / 0.75 / 0.80 deg at c = 1.0 / 1.1 / 1.2 / 1.3 mm, so c* = 1.2 mm), the 9's dip limit (0.70 deg at both c: its draw 4 jams on the neck whatever c), the ten standard sweeps at 1.2 mm (8 @ 500 98/100, Z6 3,001 / 3,000 N, so the default stays 1 mm) beside 330's at 1.0, and the design case at both c. `summarize353.py` prints its README's tables. The first line of each file is its command.
