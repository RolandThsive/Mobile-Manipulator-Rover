#!/bin/bash
# Text blocks and README of one aluminium grade report (after make_grade_outputs.sh).
# usage: grade_report.sh 85A [freecad_check.csv]
set -e
G=$1; GG=${G:0:2}; CK=$2
SA3="/home/claude/results/4 Linkage Bar Gripper/Aluminum Version/3D Simulation and Analysis/TPU $G"
export GRIP_GRADE=$G FEA3D_CACHE=/home/claude/work/alu/fc$GG
cd /home/claude/work/alu/fea/report
python -I extra_alu.py $G /home/claude/work/alu /home/claude/work /home/claude/work/alu/glue_areas.json "$CK"
cd /home/claude/work/alu/fea
python -I report_render.py report/README_alu.tmpl.md "$SA3/README.md" /home/claude/work/alu/numbers_95A.json /home/claude/work/numbers_$G.json /home/claude/work/alu/glue_areas.json
