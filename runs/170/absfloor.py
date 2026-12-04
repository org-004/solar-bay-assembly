"""Process-only bound: every move 0 (a move with no change takes nothing,
layout_check.cc TimeModelText), process_s from the sets; fixed rover terms kept."""
import sys, floor as f
f.TC = float(sys.argv[1])
f.RAIL_LEAD = [[5.0] * 4, [5.0] * 3, [5.0] * 3]; f.MOD_LEAD = [[5.0] * 3] * 3
f.BOLT_FIRST = [6.0] * 3; f.BOLT = 6.0; f.LOC_FIRST = f.MOVE = 0.0; f.MAG = 4.0
f.BACK_M = f.BACK_P = 0.0
for name, (h, b, ft) in f.SPLITS.items():
    print("%-50s bay %.1f" % (name, f.best(h, b, ft)[0]))
