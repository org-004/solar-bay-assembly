import sys, glob, math, numpy as np
# Seat estimates in the slide's command coordinate, at the brake's start, vs truth.
LAT = 0.010; FP = 0.005
HZ = {150: 2.29, 300: 2.92, 500: 3.44}
def load(p):
    a = np.genfromtxt(p, skip_header=1, invalid_raise=False)
    return a
C = {k: i for i, k in enumerate("t ph part s v end enc fgap fstamp along_f along_a pitch q0 v0 g_true x_end x_rover x_drive".split())}
def analyse(p, hz, sign=1.0, N=8, verbose=False):
    a = load(p)
    a6 = a[a[:, C['ph']] == 6]
    if len(a6) < 50: return None
    t = a6[:, C['t']]; part = a6[:, C['part']]
    pre = (a6[:, C['g_true']] > 0.001)
    Sstar = np.median((a6[:, C['g_true']] + a6[:, C['x_end']])[pre])
    brake = np.where(np.isin(part, [8, 9, 10, 11]) & (a6[:, C['s']] > 0.02))[0]
    if len(brake) == 0: return None
    ib = brake[0] - 1
    tb = t[ib]
    row = a6[ib]
    # frames delivered by tb
    fr = a6[(a6[:, C['fgap']] > -0.5) & (t <= tb + 1e-9)]
    stamps = fr[:, C['fstamp']]; gaps = fr[:, C['fgap']]
    # encoder and accel at the frames' stamps (the controller keeps its own history)
    enc_at = np.interp(stamps, t, a6[:, C['enc']])
    aref = a6[:20, C['along_a']].mean()
    w2 = (2 * math.pi * hz) ** 2
    acc_at = np.interp(stamps, t, a6[:, C['along_a']]) - aref
    xend_at = np.interp(stamps, t, a6[:, C['x_end']])
    r = {}
    r['S'] = Sstar
    r['P5'] = row[C['end']] - Sstar
    r['cam'] = row[C['s']] + gaps[-4:].mean() - row[C['v']] * (LAT + FP / 2) - Sstar
    r['enc'] = (gaps[-N:] + enc_at[-N:]).mean() - Sstar
    r['fused'] = (gaps[-N:] + enc_at[-N:] + sign * acc_at[-N:] / w2).mean() - Sstar
    # diagnostics: the frame noise, and what the end leads the encoder by
    r['fnoise'] = np.std(gaps[-40:] + xend_at[-40:] - Sstar)
    r['lead_enc'] = (xend_at[-N:] - enc_at[-N:]).mean()
    r['lead_cmd'] = row[C['x_end']] - row[C['s']]
    r['gap_b'] = row[C['g_true']]
    r['v'] = row[C['v']]
    return r
if __name__ == "__main__":
    hz = float(sys.argv[1]); sign = float(sys.argv[2]); N = int(sys.argv[3])
    res = []
    for p in sys.argv[4:]:
        r = analyse(p, hz, sign, N)
        if r is None: print(p, "no brake"); continue
        res.append(r)
        if len(sys.argv) < 12:
            print(p.split('/')[-1], " ".join(f"{k} {1e3*v:.3f}" for k, v in r.items() if k not in ('S',)))
    if res:
        for k in ['P5', 'cam', 'enc', 'fused', 'fnoise', 'lead_enc', 'lead_cmd']:
            x = np.array([1e3 * r[k] for r in res])
            print(f"{k:9s} n {len(x)} mean {x.mean():+.3f} mean|e| {np.abs(x).mean():.3f} rms {np.sqrt((x**2).mean()):.3f} max|e| {np.abs(x).max():.3f} mm")
