#!/bin/bash
# Task 363: one line per sweep file: creep (P6 > 1.75 s), medians, draws within, the three tightest limits (the drive force, at its 2,500 N clamp in every sweep, left out), C16.
# usage: docs/seat-creep/sweep_summary.sh docs/seat-creep/before/b8_300.txt
# summary of a sweep file: creep count (P6 > 1.75), P6 median, release median, placed median, within, 3 tightest (drive force excluded)
f=$1
creep=$(grep "^draw " $f | sed 's/.*P1-P7 //' | awk '$6>1.75{c++} END{print c+0}')
p6=$(grep "^P6 " $f | awk '{print $2}')
rel=$(grep "^seconds per bay placed (arrival" $f | grep -o "median [0-9.]*" | awk '{print $2}')
pl=$(grep "^seconds per bay placed with the entry" $f | grep -o "median [0-9.]*" | awk '{print $2}')
within=$(grep "^within every gate" $f | grep -o "[0-9]* of [0-9]*")
c16=$(grep "least to the piles" $f | grep -o "least to the piles [0-9.]* mm\|to the placed bay [0-9.]* mm" | tr '\n' ' ')
tight=$(awk '/^limit \(tightest/{on=1;next} on&&NF<4{on=0} on' $f | grep -v "^drive force" | head -3 | sed -E 's/ +([0-9.]+) +([0-9.]+) +([0-9.]+) +([0-9]+)$/|\1|\2|\3%|d\4/' | sed 's/  */ /g' | tr '\n' ';')
echo "$(basename $f .txt) creep $creep P6 $p6 release $rel placed $pl within $within | $tight | C16 $c16"
