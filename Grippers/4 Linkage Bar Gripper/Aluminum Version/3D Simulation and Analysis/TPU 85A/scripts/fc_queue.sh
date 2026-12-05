#!/bin/bash
# Run FreeCAD checks one grip at a time (one freecadcmd per grade and grip, so a crash costs one grip at most);
# rows already in the csv are skipped.
# usage: fc_queue.sh PARTS CSVNAME GRADE1 [GRADE2 ...]      e.g. fc_queue.sh gear_arms check_arms.csv 95A 85A
# env: MSOLVER (CalculiX matrix solver, default 'default')
echo 1000 > /proc/self/oom_score_adj
B=/root/.claude-science/cc/042486f3ed904967/compute.envs/gen/21cec4b5906526dc9226a7a825dfc937125dbe233db095fe00b4d7dee533fd06/bin
T=/home/claude/work/alu/freecad_test
PARTS=$1; NAME=$2; shift 2
cd $T
for G in "$@"; do
  GG=${G:0:2}
  for C in Can355_Side OliveOil1L_Side Chartreuse700_Side; do
    bash /home/claude/work/alu/tools/peakmem.sh $T/g$GG/log_${PARTS}_$C.txt $B/freecadcmd $T/run_check_items.py -- $T/g$GG $T/g$GG/$NAME $T/g$GG/ccx_items $PARTS $C ${MSOLVER:-default} | sed "s/^/$G $C: /"
    grep "^FAILED\|^ROW" $T/g$GG/log_${PARTS}_$C.txt | sed "s/^/  /"
  done
done
