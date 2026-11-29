#!/usr/bin/env python3
"""Run 076: the R1 table and the R2 list from clearance_dips outputs.

usage: summarize.py <raw dir> <plans dir>  (prints markdown)
The raw dir holds <tag>_<interval>.tsv from tools/r1_076/run.sh.
"""
import json, os, sys

raw, plans = sys.argv[1], sys.argv[2]
NAMES = {
    'v24': 'flat_rack_3_kr20_pin_arms_shared_ordered_fast_retreat_ma_split_paths_torque_clear_out_infeed_rail_mag_early_next_fill_pallet_near',
    'bor': 'flat_rack_3_kr20_pin_arms_shared_ordered_fast_retreat_ma_split_paths_torque_clear_out_infeed_rail_mag_early_next_fill_pallet_near_borrowed',
    'v23': 'flat_rack_3_kr20_pin_arms_shared_ordered_fast_retreat_ma_split_paths_torque_clear_out_infeed_rail_mag_early_next_fill',
}
LABEL = {'v24': 'v24 (chosen)', 'bor': '_borrowed (073, seed 3)', 'v23': 'v23 (SHOULD)'}


def read(path):
    head, steps, pairs = {}, {}, []
    for line in open(path):
        line = line.rstrip('\n')
        if line.startswith('# '):
            k, _, v = line[2:].partition(' ')
            if k != 'fault':
                head[k] = v
        elif line.startswith('pair\t'):
            f = line.split('\t')
            pairs.append((int(f[1]), f[2], float(f[3]), float(f[4]), f[5], f[6], f[7]))
        elif line and not line.startswith('trace'):
            f = line.split('\t')
            steps[int(f[0])] = (f[1], float(f[2]), float(f[3]), f[4], f[5], f[6])
    return head, steps, pairs


def what(tag):
    p = json.load(open(os.path.join(plans, NAMES[tag] + '.json')))
    return {s['number']: (s['arm'], s['what'], s['bay']) for s in p['steps']}


print('## R1: least clearance over the whole plan, by sample interval\n')
print('| plan | interval s | samples | least m | step | t s | pair | samples < 0.015 m | of them < 0.0149 m (verifier faults) | verify ok | wall s |')
print('|---|---|---|---|---|---|---|---|---|---|---|')
runs = {}
for tag in ('v24', 'bor', 'v23'):
    for iv in ('0.05', '0.02', '0.01', '0.001'):
        path = os.path.join(raw, f'{tag}_{iv}.tsv')
        if not os.path.exists(path):
            continue
        h, steps, pairs = read(path)
        runs[(tag, iv)] = (h, steps, pairs)
        l = h['least'].split()
        # least <d> step <n> t <t> arm <a> other [<o>] <ga> to <gb>
        d, step, t = l[0], l[2], l[4]
        ga, gb = l[-3], l[-1]
        print(f"| {LABEL[tag]} | {iv} | {h['samples']} | {float(d):.6f} | {step} | {t} | {ga} to {gb} | "
              f"{h['samples_below']} | {h['pair_samples_below_verifier']} | {h['verify_ok']} | {h['wall_s']} |")

print('\n## R2: steps whose least clearance at 0.01 s is below 0.015 m\n')
print('| plan | step | bay | arm and action | least at 0.01 s (m) | t s | pair | least at 0.001 s (m) | least in the step at 0.05 s, any pair (m) | least of the same two geoms in the step at 0.05 s (m) |')
print('|---|---|---|---|---|---|---|---|---|---|')
for tag in ('v24', 'bor', 'v23'):
    if (tag, '0.01') not in runs:
        continue
    w = what(tag)
    _, s01, p01 = runs[(tag, '0.01')]
    _, s05, p05 = runs.get((tag, '0.05'), ({}, {}, []))
    fine = runs.get((tag, '0.001'))
    rows = [(n, v) for n, v in sorted(s01.items()) if v[2] < 0.015]
    if not rows:
        print(f'| {LABEL[tag]} | none | | | | | | | | |')
    for n, (arm, t, d, ga, gb, other) in rows:
        a, act, bay = w.get(n, (arm, '?', '?'))
        f = fine[1][n][2] if fine and n in fine[1] else None
        any05 = s05[n][2] if n in s05 else None
        same = [p[3] for p in p05 if p[0] == n and p[4] == ga and p[5] == gb]
        print(f"| {LABEL[tag]} | {n} | {bay} | {a}: {act} | {d:.6f} | {t:.3f} | {ga} to {gb} | "
              f"{'%.6f' % f if f is not None else 'not run'} | {'%.6f' % any05 if any05 is not None else '-'} | "
              f"{'%.6f' % min(same) if same else 'not below 0.5 m in the kept rows'} |")
