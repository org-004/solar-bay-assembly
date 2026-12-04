from floor import *
# v2: 4 arms, bolt arm B (nutrunner only), pin arms all pin, module order per stage
ft = {"M": "grip", "P1": "pin", "P2": "pin", "B": "bolt"}
cfg = [({"P1": [4, 4, 0], "P2": [0, 0, 4]}, (0, 1, 2)),
       ({"P1": [4, 4, 0], "P2": [0, 0, 4]}, (0, 1, 2)),
       ({"P1": [4, 0, 0], "P2": [0, 4, 4]}, (1, 2, 0))]
tot = TUBE_IN + CLAMP + 2 * TRANSFER
for si, (h, o) in enumerate(cfg):
    r, m, e = stage(si, h, "B", ft, o); tot += r + m + e
    print("stage %d: rails %.1f modules %.1f end %.2f = %.1f" % (si + 1, r, m, e, r + m + e))
print("bay %.1f (checker 478.13)" % tot)
