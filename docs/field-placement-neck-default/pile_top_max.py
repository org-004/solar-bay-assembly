"""Task 464, R1: the envelope's pile_top_max for the 8-module bay gripped at hold_3/hold_7 from its plain
end (hold_2/hold_6 from its neck), placed neck first. Run 174's question with run 285's geometry
(docs/rover-undulation/undulation285.py: run 169's stages, cradle 0.85-2.20 m, pitch +-4.2 deg, the
0.10 m band, both sags, both ends of the placed end's rise), on flat ground: the highest pile top
(to the centimetre, rounded down) at which no stage passes a limit, the worst end of every range.
The stages count the cradles from the end that is inserted; neck first that is the neck, so the
cradles stand at length - hold_y(7) and length - hold_y(3) from it.
  python3 -I docs/field-placement-neck-default/pile_top_max.py     (stdlib, < 10 s)
"""

import os, sys

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rover-undulation")
)
import undulation285 as u  # noqa: E402

hold_y = lambda k: 1.144 * k - 0.412


def cap(b, lo=1.21, hi=2.5):
    ok = lambda P: not u.binds(b, 0.0, P, False)[0]
    assert ok(lo) and not ok(hi)
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if ok(mid) else (lo, mid)
    return lo, u.binds(b, 0.0, lo + 0.005, False)[0]


def bay(n, y3, y7, rise=None):
    d = dict(u.BAYS[n])
    d.update(y3=y3, y7=y7)
    if rise:
        d["rise"] = rise
    u.BAYS["x"] = d
    b = u.Bay("x")
    b.n = n
    return b


cases = [
    ("9, hold_3/hold_7, plain end first (the envelope's 1.47 m)", bay(9, 3.020, 7.596)),
    (
        "8, hold_2/hold_6 from the plain end, plain end first (run 174's 1.66 m)",
        bay(8, hold_y(2), hold_y(6)),
    ),
    (
        "8, hold_3/hold_7 from the plain end, neck first (task 464)",
        bay(8, 9.472 - hold_y(7), 9.472 - hold_y(3)),
    ),
    (
        "8, hold_3/hold_7 from the plain end, plain end first (not placed: task 418)",
        bay(8, hold_y(3), hold_y(7)),
    ),
]
for what, b in cases:
    P, why = cap(b)
    print(
        f"{what}: cradles {b.y3:.3f} / {b.y7:.3f} m from the inserted end; pile top at most {P:.4f} m"
        f" -> {int(P * 100) / 100:.2f} m; past it: "
        + "; ".join(w for _, w in sorted(why, reverse=True))
    )
