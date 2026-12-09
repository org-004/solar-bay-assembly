#!/bin/bash
# Task 363: P6's last second from a P6_TRACE file (placement_control.cc's trace, task 276), every 10 ms:
#   P6_TRACE=/tmp/p6 placement_sweep --bay 8 --tyre-k 300 --draw K   (writes /tmp/p6_8)
#   docs/seat-creep/p6_table.sh /tmp/p6_8 [summary]
# cmd_v: the command's speed along the neck; gap: the camera's rim gap (20 ms of frames);
# end-cmd: the command's travel plus the gap, less 102.5 mm (the end's lag behind its command);
# ring: end-cmd less 16.1 ms x cmd_v (the lag at a steady speed, from the cruise); F: the load
# cell's force along the slide (insert_force); drive_v: the drive's encoder speed.
f=$1
names="approach accel v_free v_entry v_junction v_cruise v_preseat v_seat brake_entry brake_preseat brake_seat brake_cam force_scaled touched stall_confirm"
if [ "$2" = summary ]; then
  awk -v names="$names" 'BEGIN{split(names,N," ")} NR==1{next} {t=$1; if(!t0) t0=t}
    $2==7 && !on {on=1; ton=t; gon=$9; rg=1e3*($3+$9)-102.5-16.1*$4}
    on && $9>gmax {gmax=$9}
    {last=t; seat+=($2==7)*0.0005}
    $2!=14 {lv=$4; lg=$9}
    END{if (!on) {printf "seat speed not reached: the camera ends the slide braking at %.1f mm/s, gap %.3f mm a step before; v_seat 0.000 s; P6 slide ends at P6+%.3f s\n", 1e3*lv, 1e3*lg, last-t0; exit}
        printf "seat speed reached at P6+%.3f s: gap %.3f mm, ring %+.2f mm; gap max after %.3f mm; v_seat %.3f s; P6 slide ends at P6+%.3f s\n", ton-t0, 1e3*gon, rg, 1e3*gmax, seat, last-t0}' $f
  exit 0
fi
n=$(wc -l < $f)
echo "t_s part cmd_v_mm/s gap_mm end-cmd_mm ring_mm F_N drive_v_mm/s"
awk -v n=$n -v names="$names" 'BEGIN{split(names,N," ")} NR>1 && NR>n-2000 && (NR%20==0 || NR==n) {
  printf "%s %s %.1f %.3f %.3f %+.2f %.0f %.1f\n", $1, N[$2+1], 1e3*$4, 1e3*$9, 1e3*($3+$9)-102.5, 1e3*($3+$9)-102.5-16.1*$4, $8, -1e3*$11}' $f
