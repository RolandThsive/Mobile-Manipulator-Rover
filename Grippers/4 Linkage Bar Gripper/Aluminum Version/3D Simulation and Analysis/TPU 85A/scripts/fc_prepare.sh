#!/bin/bash
# FreeCAD set-up of one aluminium grade for checking: load_sheet.json from the grade's results and the macro built from it.
# usage: fc_prepare.sh 85A        (writes /home/claude/work/alu/freecad_test/g85/)
set -e
G=$1; GG=${G:0:2}
FEA=/home/claude/work/alu/fea
T=/home/claude/work/alu/freecad_test/g$GG
mkdir -p $T
export GRIP_GRADE=$G FEA3D_CACHE=/home/claude/work/alu/fc$GG
cd $FEA/freecad
python -I make_load_sheet_json.py $T/load_sheet.json
cp GripperV5d6_FEM_template.py $T/
python -I build_macro.py $T
