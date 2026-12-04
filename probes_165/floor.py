"""Best duty split of a three-arm rover cell under the b9927f6 time model
(PhaseTime re-implemented in model.py, checked against the checker to 0.02 s).
Move models: 'settle' = every move between distinct poses 0.3 s (kSettleS, the
least ModelMoveSeconds of any pose change); 'measured' = category means of the
checker's own moves on the built mirrored cell (v2s_tc0 steps)."""
import itertools, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from model import phase_time
LOC, SWG = (0, 2, 3, 1), (1, 3, 2, 0)
PROC = dict(rail_take=2, rail_set=3, bolt=6, module_take=2, module_set=3, mag=4, locate=3, pin=2, swage=3)
MOVES = {
 'settle': dict(rail_take=.3, rail_set=.3, bolt=.3, module_take=.3, module_set=.3, mag=.3, hole=.3,
                back_M=.3, back_P=.3, M_hole=.3),
 'measured': dict(rail_take=2.37, rail_set=2.64, bolt=2.06, module_take=2.95, module_set=2.96, mag=2.87,
                  hole=1.51, back_M=3.55, back_P=2.80, M_hole=1.51 * 1.6),
}
ROVER = {3: dict(tube=15.66 + 5.0, transfer=7.62, out=8.42), 2: dict(tube=15.5 + 5.0, transfer=8.21, out=8.42)}
STAGES = {3: [([0, 1, 2, 3], [0, 1, 2]), ([4, 5, 6], [3, 4, 5]), ([7, 8, 9], [6, 7, 8])],
          2: [([0, 1, 2, 3, 4], [0, 1, 2, 3]), ([5, 6, 7, 8, 9], [4, 5, 6, 7, 8])]}

def stage(rails, mods, bolts, holes, mv, tc, first, mag_arms, rover, last):
    tool = {'M': 'grip', 'P': 'pin', 'Q': 'pin'}
    at = {'M': None, 'P': None, 'Q': None}   # last hole worked (None = elsewhere)
    def change(a, t):
        if tool[a] == t: return 0.0
        tool[a] = t; return tc[a]
    rp = []
    for u, k in enumerate(rails):
        rp.append(dict(arm='M', unit=u, lead=True, set=False, magazine=False, t=PROC['rail_take'] + mv['rail_take']))
        rp.append(dict(arm='M', unit=u, lead=True, set=True, magazine=False, t=PROC['rail_set'] + mv['rail_set']))
    for u, k in enumerate(rails):
        a = bolts[k]
        rp.append(dict(arm=a, unit=u, lead=False, set=False, magazine=False, t=change(a, 'nut') + PROC['bolt'] + mv['bolt']))
        at[a] = None
    R = phase_time(rp, len(rails), 3)
    mp = []; mags = set(mag_arms)
    for u, m in enumerate(mods):
        mp.append(dict(arm='M', unit=u, lead=True, set=False, magazine=False, t=change('M', 'grip') + PROC['module_take'] + mv['module_take']))
        mp.append(dict(arm='M', unit=u, lead=True, set=True, magazine=False, t=PROC['module_set'] + mv['module_set']))
        at['M'] = None
        def hole(kind, i):
            a = holes[(m, i)]
            t = change(a, 'pin')
            if a in mags:
                mags.discard(a)
                mp.append(dict(arm=a, unit=u, lead=False, set=False, magazine=True, t=t + PROC['mag'] + mv['mag'])); t = 0.0
                at[a] = None
            move = 0.0 if at[a] == (m, i) else (mv['M_hole'] if a == 'M' else mv['hole'])
            at[a] = (m, i)
            mp.append(dict(arm=a, unit=u, lead=False, set=False, magazine=False, t=t + PROC[kind] + move))
        for i in LOC: hole('locate', i); hole('pin', i)
        for i in SWG: hole('swage', i)
    M = phase_time(mp, len(mods), 3)
    back = max(mv['back_' + ('M' if a == 'M' else 'P')] + (tc[a] if tool[a] != first[a] else 0.0) for a in 'MPQ')
    end = max(rover['out'], back) if last else back
    return R, M, end

def bay(S, bolts, holes, mvname, tc, first=None):
    mv = MOVES[mvname]; rover = ROVER[S]; first = first or {'M': 'grip', 'P': 'pin', 'Q': 'pin'}
    tot = rover['tube'] + (S - 1) * rover['transfer']; parts = []
    for s, (rails, mods) in enumerate(STAGES[S]):
        mag_arms = sorted({holes[(m, i)] for m in range(9) for i in range(4)} - {'M'}) if s == 0 else []
        r = stage(rails, mods, bolts, holes, mv, tc, first, mag_arms, rover, s == S - 1)
        parts.append(r); tot += sum(r)
    return tot, parts

PATTERNS = {  # one module's holes
 'P': 'PPPP', 'Q': 'QQQQ', 'PQ': 'PPQQ', 'QP': 'QQPP',          # i=0,1 rail m ; i=2,3 rail m+1
 'MPQ': 'MPQQ', 'PMQ': 'PPMQ', 'MQ': 'MMQQ', 'PM': 'PPMM', 'M': 'MMMM'}

def holes_of(pats):
    return {(m, i): PATTERNS[pats[m]][i] for m in range(9) for i in range(4)}

def best(S, mvname, tc, allowed, bolt_opts):
    bestv = None
    stage_mods = [mods for _, mods in STAGES[S]]
    for bname, bolts in bolt_opts.items():
        # stages are independent given tools reset at each stage end: optimise per stage
        chosen = {}
        for mods in stage_mods:
            cand = None
            for combo in itertools.product(allowed, repeat=len(mods)):
                pats = dict(chosen); pats.update(zip(mods, combo))
                full = {m: pats.get(m, 'PQ') for m in range(9)}
                t, parts = bay(S, bolts, holes_of(full), mvname, tc)
                si = stage_mods.index(mods)
                v = sum(parts[si])
                if cand is None or v < cand[0] - 1e-9: cand = (v, combo)
            chosen.update(zip(mods, cand[1]))
        full = {m: chosen[m] for m in range(9)}
        t, parts = bay(S, bolts, holes_of(full), mvname, tc)
        if bestv is None or t < bestv[0]: bestv = (t, bname, [full[m] for m in range(9)], parts)
    return bestv

if __name__ == '__main__':
    B = {'all P': {k: 'P' for k in range(10)}, 'all Q': {k: 'Q' for k in range(10)},
         'alternate': {k: 'PQ'[k % 2] for k in range(10)}}
    splits = {
      'S1 one pin arm (P all holes, Q all bolts)': (['P'], {'all Q': B['all Q']}),
      'S2a holes by module (P/Q), bolts shared': (['P', 'Q'], B),
      'S2b holes 2+2 by rail in each module, bolts shared': (['P', 'Q', 'PQ', 'QP'], B),
      'S3 module arm takes a share (M holes allowed)': (['P', 'Q', 'PQ', 'QP', 'MPQ', 'PMQ', 'MQ', 'PM', 'M'], B),
    }
    for S in (3, 2):
        for mvname in ('measured', 'settle'):
            for tcv in (8.0, 0.0):
                for name, (allowed, bopts) in splits.items():
                    tc = {'M': tcv, 'P': tcv, 'Q': tcv}
                    if name.startswith('S1'):
                        tc = {'M': tcv, 'P': 0.0, 'Q': 0.0}   # one tool each, no change
                    t, bn, pats, parts = best(S, mvname, tc, allowed, bopts)
                    print('S=%d %-8s tc=%g  %-52s %6.1f  bolts %-9s holes %s  stages %s' % (
                        S, mvname, tcv, name, t, bn, ''.join(p if len(p) == 1 else '(' + p + ')' for p in pats),
                        ' | '.join('R%.1f M%.1f E%.1f' % p for p in parts)))
