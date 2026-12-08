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
