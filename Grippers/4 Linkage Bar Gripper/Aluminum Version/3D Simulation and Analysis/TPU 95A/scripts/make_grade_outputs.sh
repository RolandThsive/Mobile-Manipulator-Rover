#!/bin/bash
# Everything of one aluminium grade report folder and ParaView package that comes from the solves:
# the ParaView export (with the renders of figure 1), the data tables, the numbers file, the figures and the scripts copy.
# usage: make_grade_outputs.sh 95A
set -e
G=$1; GG=${G:0:2}
FEA=/home/claude/work/alu/fea
FIGS=/home/claude/work/alu/figs
SA3="/home/claude/results/4 Linkage Bar Gripper/Aluminum Version/3D Simulation and Analysis/TPU $G"
PKG="/home/claude/results/Aluminum_Gripper_3D_FEA_ParaView/TPU $G"
export GRIP_GRADE=$G FEA3D_CACHE=/home/claude/work/alu/fc$GG GRIP_SA3="$SA3" GRIP_PKG="$PKG"
mkdir -p "$SA3/data" "$SA3/pictures" "$SA3/scripts" "$PKG"
# context surfaces are the same for every grade: reuse the first grade's
for g in 95 85 60; do [ -f /home/claude/work/alu/fc$g/surfaces_ctx.npz ] && [ ! -f $FEA3D_CACHE/surfaces_ctx.npz ] && cp /home/claude/work/alu/fc$g/surfaces_ctx.npz $FEA3D_CACHE/; done
cd $FEA
if [ -z "$SKIP_EXPORT" ]; then echo "== export $G"; python -I run_export_jawpad.py; fi
echo "== tables $G"; python -I post_jawpad.py
python -I - <<'EOF'
import csv, os, sys
sys.path.insert(0, '/home/claude/work/alu/fea')
import report_numbers as RN
cols, rows = RN.load_case_rows()
with open(os.path.join(os.environ['GRIP_SA3'], 'data', 'fea3d_load_cases.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(cols); w.writerows(rows)
print('fea3d_load_cases.csv', len(rows), 'rows')
EOF
echo "== numbers $G"; python -I report_numbers.py /home/claude/work/alu/numbers_$G.json
# ParaView package: model folder and helper scripts
rm -rf "$PKG/model" "$PKG/scripts"; cp -r /home/claude/work/alu/pv_model "$PKG/model"; cp -r /home/claude/work/alu/pv_scripts "$PKG/scripts"
echo "== figures $G"
cd $FIGS
python grade_figs.py $G "$SA3/pictures"
python fig01_compose.py $G "$SA3/pictures" "$CS_WORKDIR/.cache/alu_fea3d_renders_TPU$G"
cp "/home/claude/results/4 Linkage Bar Gripper/Aluminum Version/3D Simulation and Analysis/TPU 95A/pictures/05_pad_wraparound_glue.png" "$SA3/pictures/" 2>/dev/null || true
echo "== done $G"
# scripts copy (the same in every grade folder)
rm -rf "$SA3/scripts"; mkdir -p "$SA3/scripts/freecad" "$SA3/scripts/report" "$SA3/scripts/figures"
cd $FEA
cp *.py jawpad_alu.geo README.md "$SA3/scripts/"
rm -f "$SA3/scripts/jawpad4.geo"
cp freecad/*.py "$SA3/scripts/freecad/"
cp report/*.py report/*.tmpl.md "$SA3/scripts/report/"
cp $FIGS/*.py "$SA3/scripts/figures/"
cp /home/claude/work/alu/scripts/build_alu_cache.py "$SA3/scripts/"
cp /home/claude/work/alu/make_grade_outputs.sh "$SA3/scripts/"
cp /home/claude/work/alu/freecad_test/run_check_items.py /home/claude/work/alu/tools/merge_checks.py /home/claude/work/alu/tools/fc_text.py "$SA3/scripts/freecad/"
cp /home/claude/work/alu/tools/fc_prepare.sh /home/claude/work/alu/tools/fc_queue.sh /home/claude/work/alu/tools/fc_finish.sh /home/claude/work/alu/tools/grade_report.sh /home/claude/work/alu/tools/peakmem.sh "$SA3/scripts/"
find "$SA3/scripts" -name "__pycache__" -prune -exec rm -rf {} \;
echo "== scripts copied"
