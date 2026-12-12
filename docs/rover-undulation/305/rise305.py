"""Task 305: the 8-module bay's placed neck rise by an exact Euler-Bernoulli FE (stdlib).

Row (run 301's form): the previous bay pinned on its two piles 9.472 m apart, the placed bay joined
to its neck end 0.5 m past its pile, pinned on pile A 0.5 m before its own end; the joint a hinge,
the clearance's spring (109: 5.79e4 N m/rad) or rigid. "Scene" rows: the scene's earlier support,
the placed bay pinned at its plain end. Each set twice: pile A a point at its centre (301), and
the support at the rear edge of the scene's 0.3 m V-block saddle (0.15 m back), where a tube that
rises toward its neck bears. Uniform load of the finished bay (365.3 kg over 9.472 m).
Run: python3 -I docs/rover-undulation/305/rise305.py
"""

import math

EI, L = 4.18e5, 9.472
W = 365.3 * 9.81 / L


def solve(nodes, supports, hinges):
    xs = sorted(set(round(x, 9) for x in nodes))
    idx, d = {}, 0
    for i, x in enumerate(xs):
        idx[(i, "v")] = d
        d += 1
        idx[(i, "tl")] = d
        d += 1
        if x in hinges:
            idx[(i, "tr")] = d
            d += 1
        else:
            idx[(i, "tr")] = idx[(i, "tl")]
    K = [[0.0] * d for _ in range(d)]
    F = [0.0] * d
    for e in range(len(xs) - 1):
        l = xs[e + 1] - xs[e]
        k = [
            [12, 6 * l, -12, 6 * l],
            [6 * l, 4 * l * l, -6 * l, 2 * l * l],
            [-12, -6 * l, 12, -6 * l],
            [6 * l, 2 * l * l, -6 * l, 4 * l * l],
        ]
        dd = [idx[(e, "v")], idx[(e, "tr")], idx[(e + 1, "v")], idx[(e + 1, "tl")]]
        f = [-W * l / 2, -W * l * l / 12, -W * l / 2, W * l * l / 12]
        for a in range(4):
            F[dd[a]] += f[a]
            for b in range(4):
                K[dd[a]][dd[b]] += EI / l**3 * k[a][b]
    for x, kh in hinges.items():
        i = xs.index(x)
        a, b = idx[(i, "tl")], idx[(i, "tr")]
        K[a][a] += kh
        K[b][b] += kh
        K[a][b] -= kh
        K[b][a] -= kh
    fixed = {idx[(xs.index(round(x, 9)), "v")] for x in supports}
    free = [i for i in range(d) if i not in fixed]
    A = [[K[i][j] for j in free] + [F[i]] for i in free]
    n = len(free)
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(A[r][c]))
        A[c], A[p] = A[p], A[c]
        for r in range(c + 1, n):
            m = A[r][c] / A[c][c]
            if m:
                for j in range(c, n + 1):
                    A[r][j] -= m * A[c][j]
    u = [0.0] * n
    for r in range(n - 1, -1, -1):
        u[r] = (A[r][n] - sum(A[r][j] * u[j] for j in range(r + 1, n))) / A[r][r]
    full = [0.0] * d
    for k_, i in enumerate(free):
        full[i] = u[k_]
    return math.degrees(full[idx[(len(xs) - 1, "tl")]])


def mesh(a, b, m=30):
    return [a + (b - a) * i / m for i in range(m + 1)]


for back, label in (
    (0.0, "pile A a point (301)"),
    (0.15, "pile A at the saddle's rear edge (scene)"),
):
    print(label)
    a = 2 * L - back
    for name, kh in (("hinge", 1e-3), ("k 5.79e4", 5.79e4), ("rigid", None)):
        nodes = mesh(0, L) + mesh(L, L + 0.5, 5) + mesh(L + 0.5, a) + mesh(a, 2 * L + 0.5, 5)
        print(
            "  row, joint %-9s rise %.3f deg"
            % (name, solve(nodes, [0, L, a], {} if kh is None else {round(L + 0.5, 9): kh}))
        )
    nodes = mesh(0, L - 0.5 - back) + mesh(L - 0.5 - back, L, 5)
    print(
        "  plain end pinned (the scene's u = 0)  rise %.3f deg"
        % solve(nodes, [0, L - 0.5 - back], {})
    )
