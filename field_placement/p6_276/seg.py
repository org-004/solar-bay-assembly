import sys
names=["approach","accel","v_free","v_entry","v_junction","v_cruise","v_preseat","v_seat","brake_entry","brake_preseat","brake_seat","brake_cam","force_scaled","touched","stall_confirm"]
rows=[l.split() for l in open(sys.argv[1])][1:]
rows=[[float(x) for x in r] for r in rows]
seg=[];cur=None
for r in rows:
    p=int(r[1])
    if cur is None or cur[0]!=p:
        if cur: seg.append(cur)
        cur=[p,r[0],r[0],r[2],r[2],r[3],r[3],r[9],r[9],r[8],r[8],r[7]]
    cur[2]=r[0];cur[4]=r[2];cur[6]=r[3];cur[8]=r[9];cur[10]=r[8];cur[11]=max(cur[11],r[7])
seg.append(cur)
tip,end=rows[0][12],rows[0][13]
print("tip %.4f end %.4f t0 %.4f"%(tip,end,rows[0][0]))
for s in seg:
    if s[2]-s[1]<0.002 and len(seg)>12: continue
    print("%-13s t %.4f-%.4f (%.3f) s %.2f-%.2f mm v %.1f-%.1f mm/s q0 %.2f-%.2f mm gap %.2f-%.2f fmax %.0f"%(names[s[0]],s[1],s[2],s[2]-s[1],1e3*s[3],1e3*s[4],1e3*s[5],1e3*s[6],1e3*s[7],1e3*s[8],1e3*min(s[9],1),1e3*min(s[10],1),s[11]))
