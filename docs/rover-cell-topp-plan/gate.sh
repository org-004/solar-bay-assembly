#!/bin/bash
# gate.sh NAME TAG: torque gate over every bay of the plan (worst per arm, against the model gate)
R=/root/work/240-v41-s-moves-timed-torque-r1/solar-bay-assembly
mkdir -p /root/work/pd_$2; cp /root/work/plans/$2.json /root/work/pd_$2/$1.json
cd $R/bazel-bin/layout/torque_steps.runfiles/_main && LAYOUT_DIR=/root/work/lay PLAN_DIR=/root/work/pd_$2 ../../torque_steps $1 > /root/work/plans/tsall_$2.jsonl
python3 - /root/work/plans/tsall_$2.jsonl <<'PY'
import json,sys
G={"module_arm":0.88,"module_arm_a":0.88,"pin_arm_a":0.90,"pin_arm_b":0.90,"pin_arm_c":0.90,"bolt_arm":0.93}
mx={}
for l in open(sys.argv[1]):
    s=json.loads(l); w=max(s['ratio']); a=s['arm']
    if a not in mx or w>mx[a][0]: mx[a]=(w,s['step'],s['ratio'].index(w)+1)
worst=min(((G[a]-v[0]),a) for a,v in mx.items())
print(" ".join("%s %.4f(j%d)"%(a,v[0],v[2]) for a,v in sorted(mx.items())), "| tightest margin %.4f %s"%worst, "PASS" if worst[0]>=0 else "FAIL")
PY
