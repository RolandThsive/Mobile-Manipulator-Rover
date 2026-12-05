#!/bin/bash
# The freecad/ folder of one aluminium grade report: macro, load sheet (md, csv, json), check table and README.
# usage: fc_finish.sh 85A EXPECT.md BULLETS.md CHECK1.csv [CHECK2.csv ...]
set -e
G=$1; GG=${G:0:2}; EXPECT=$2; BULLETS=$3; shift 3
FEA=/home/claude/work/alu/fea
T=/home/claude/work/alu/freecad_test/g$GG
FCD="/home/claude/results/4 Linkage Bar Gripper/Aluminum Version/3D Simulation and Analysis/TPU $G/freecad"
mkdir -p "$FCD"
python -I /home/claude/work/alu/tools/merge_checks.py $T/freecad_check.csv "$@"
cp $T/load_sheet.json $T/GripperV5d6_FEM.FCMacro $T/freecad_check.csv "$FCD/"
cd $FEA/freecad
python -I make_load_sheet.py "$FCD/load_sheet.json" "$FCD" "$EXPECT"
python -I make_freecad_readme.py "$FCD/freecad_check.csv" "$FCD/README.md" $G "$BULLETS"
ls -la "$FCD"
