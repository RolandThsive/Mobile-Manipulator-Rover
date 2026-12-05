"""Driver: the per-part solves (fea_solve) for the three side grips with one pad grade's contact: the jaw's joint forces
(earlier jaw model, pad force on its pad seat), then the links, gear arms, worm wheels, worm and frame plates.
The results of a grade other than 95A go to their own cache folder (environment variable FEA3D_CACHE, set before
fea_setup is imported), so that they do not overwrite the 95A results, which have the same file names."""
import os, sys, time
GRADE = sys.argv[1] if len(sys.argv) > 1 else '85A'
if GRADE != '95A' and not os.environ.get('FEA3D_CACHE'):
    raise SystemExit('set FEA3D_CACHE to the cache folder for TPU %s first' % GRADE)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fea_pad as FP
import fea_solve as FS
from fea_setup import FC


def main(grade=GRADE):
    t0 = time.time()
    cases = FP.side_cases_with_contact(grade, 'strain')
    print('TPU %s, results in %s' % (grade, FC), flush=True)
    steps = (FS.solve_jaw, FS.solve_jaw_stress, FS.solve_links, FS.solve_arms, FS.solve_wheels, FS.solve_worm, FS.solve_plates)
    only = os.environ.get('STEPS')                     # e.g. STEPS=wheels,worm,plates: run only these steps (each reads the
    if only:                                           # earlier steps' results from the cache folder)
        steps = [s for s in steps if s.__name__.replace('solve_', '') in only.split(',')]
    for step in steps:
        t1 = time.time(); step(cases); print('%s done in %.0f s' % (step.__name__, time.time() - t1), flush=True)
    print('all parts done in %.0f s' % (time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
