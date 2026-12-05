"""FreeCAD check of one aluminium grade, chosen grips and parts, one analysis at a time: each analysis is meshed, solved
and written to the results csv (appended) before the next is built, and then removed from the document, so that the
memory stays at one analysis and a crash keeps every row already written.
usage: freecadcmd run_check_items.py -- <macro dir> <results csv> <work dir> <parts, comma-separated> <cases, comma-separated> [matrix solver]"""
import time, sys, os
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[-6:]
D, CSV, WD, PARTS, CASES = args[:5]
MSOLVER = args[5] if len(args) > 5 else 'default'
STEPS = '/home/claude/rolandthsive/mobile-manipulator-rover/Grippers/4 Linkage Bar Gripper/Aluminum Version/CAD/Step Files'
src = open(D + '/GripperV5d6_FEM.FCMacro').read()
rep = {"STEPS_DIR = ''": "STEPS_DIR = %r" % STEPS,
       "WORK_DIR = ''": "WORK_DIR = %r" % WD}
if os.environ.get('CHECK_MESH'):                    # test runs only: coarser mesh 'max,fine,pad' (mm)
    mx, fi, pa = os.environ['CHECK_MESH'].split(',')
    rep.update({'MESH_MAX = 2.0': 'MESH_MAX = %s' % mx, 'MESH_FINE = 0.6': 'MESH_FINE = %s' % fi, 'MESH_PAD = 1.2': 'MESH_PAD = %s' % pa})
for a, b in rep.items():
    assert a in src, a
    src = src.replace(a, b)
g = {'__name__': 'check_items', '__file__': D + '/GripperV5d6_FEM.FCMacro'}
exec(compile(src, 'GripperV5d6_FEM.FCMacro', 'exec'), g)
import FreeCAD
if g['FAST_LOOKUP']:
    g['install_fast_lookup']()
KEYS = ['part', 'case', 'nodes', 'seconds', 'vm', 'ref_vm', 's1', 'ref_s1', 'vm_far', 'ref_vm_far', 's1_far', 'ref_s1_far',
        'vm_far_edge', 'ref_vm_far_edge', 's1_far_edge', 'ref_s1_far_edge', 'disp', 'ref_disp', 'squeeze', 'ref_squeeze', 'mesh_seconds', 'vm_at', 'vm_far_edge_at']
if not os.path.exists(CSV):
    open(CSV, 'w').write(','.join(KEYS) + '\n')
import csv as _csv
DONE = {(r['part'], r['case']) for r in _csv.DictReader(open(CSV))}     # rows already written: skipped (resume after a crash)
NAMES = {'jaw': ['jaw'], 'links': ['Link_R_Front', 'Link_R_Back'], 'gear_arms': None}
doc = FreeCAD.newDocument('GripperV5d6_FEM_check')
t_all = time.time()
for case in CASES.split(','):
    builders = []
    if 'jaw' in PARTS.split(',') and ('jaw', case) not in DONE:
        builders.append(lambda c=case: g['build_jaw'](doc, c))
    if 'links' in PARTS.split(','):
        builders += [lambda c=case, w=w: g['build_link'](doc, c, w) for w in ('Link_R_Front', 'Link_R_Back') if (w, case) not in DONE]
    if 'gear_arms' in PARTS.split(','):
        builders += [lambda c=case, w=w: g['build_arm'](doc, c, w) for w in g['ARM_FILES'] if (w, case) not in DONE]
    for b in builders:
        t0 = time.time()
        it = b(); doc.recompute()
        if MSOLVER != 'default':
            it['solver'].MatrixSolverType = MSOLVER
        g['mesh_now'](it)
        tm = time.time() - t0
        try:
            r = g['run'](it)
        except Exception as e:                       # keep going with the other analyses
            print('FAILED %s %s: %s' % (it['part'], case, e), flush=True)
            r = None
        if r:
            r['mesh_seconds'] = tm                   # building and meshing; 'seconds' is the macro's own: input file, CalculiX and results
            with open(CSV, 'a') as f:
                f.write(','.join(('%.4g' % r[k]) if isinstance(r.get(k), float) else str(r.get(k, '')) for k in KEYS) + '\n')
            print('ROW %s %s written (build and mesh %.0f s, solve %.0f s)' % (it['part'], case, tm, r['seconds']), flush=True)
        an = it['analysis']                          # free the analysis before the next one
        for o in list(an.Group) + [an]:
            try:
                doc.removeObject(o.Name)
            except Exception:
                pass
        for o in list(doc.Objects):                  # the part's geometry features too
            try:
                doc.removeObject(o.Name)
            except Exception:
                pass
print('total %.0f s' % (time.time() - t_all), flush=True)
