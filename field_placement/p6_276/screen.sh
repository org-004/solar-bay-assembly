#!/bin/bash
# screen.sh NAME [lever args...]: --mix on the zero-error draw at 300 and the binding draws.
name=$1; shift
cd /root/scratch/rf1/_main
cases="300:z 500:34 500:37 500:82 150:25 150:27 150:79"
for c in $cases; do echo $c; done | xargs -P ${P:-3} -I{} bash -c '
  k=${1%%:*}; d=${1##*:}; out=/root/scratch/scr/'"$name"'_${k}_${d}.txt
  if [ "$d" = z ]; then ../../ps1 --mix --tyre-k $k '"$*"' > $out 2>&1; else ../../ps1 --mix --tyre-k $k --draw $d '"$*"' > $out 2>&1; fi' _ {}
