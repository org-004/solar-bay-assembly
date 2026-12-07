#!/bin/bash
# phase.sh NAME cmd... : prints NAME wall cpu(container, s)
name=$1; shift
c0=$(awk '/usage_usec/{print $2}' /sys/fs/cgroup/cpu.stat); t0=$(date +%s.%N)
"$@"; rc=$?
c1=$(awk '/usage_usec/{print $2}' /sys/fs/cgroup/cpu.stat); t1=$(date +%s.%N)
python3 -c "print('PHASE $name wall %.1f cpu %.1f rc $rc' % ($t1-$t0, ($c1-$c0)/1e6))"
