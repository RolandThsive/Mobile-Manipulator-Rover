"""Driver: every pass of the jaw with its bonded TPU pad for one pad grade (default 85A), the three side grips.
For each grip: the first pass (pins held; reused when its result exists), the stress pass with the pressure even over the
pad height, the pressure ramp over the height, and the stress pass with the gradient that keeps the pad face straight
against the upright container (post_jawpad.ramp_analysis), the grade's main result. Same steps as run_jawpad.py,
run_ramp.py and run_tiltfree.py together for TPU 95A."""
import sys, os, json, time, gc
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fea_pad as FP
import fea_jawpad as JPm
import post_jawpad as PJ


def main(grade='85A', cases=None, logfile=None):
    lf = open(logfile, 'a') if logfile else None

    def log(msg):
        import resource
        msg = msg + '  [peak RSS %.2f GB]' % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6)
        print(msg, flush=True)
        if lf:
            lf.write(msg + '\n'); lf.flush()
    t0 = time.time()
    X, T, mat = JPm.load_mesh()
    P = JPm.JawPad(X, T, mat, FP.GRADES[grade]['E'])
    log('TPU %s (E %.2f MPa): mesh %d tets, %d dofs' % (grade, FP.GRADES[grade]['E'], len(T), P.ndof))
    for case, c in FP.side_cases_with_contact(grade, 'strain').items():
        if cases and case not in cases:
            continue
        f1 = JPm.JP / f'res_pass1__{case}__TPU{grade}.json'
        if f1.exists():
            s1 = json.load(open(f1)); log('  pass 1 %-20s TPU %s  reused (%s)' % (case, grade, f1.name))
        else:
            s1, u = JPm.solve_pass1(P, case, c, JPm.ContactLoad(case, grade), log=log); del u; gc.collect()
        s2, u = JPm.solve_pass2(P, case, c, JPm.ContactLoad(case, grade), s1, log=log); del u; gc.collect()
        u = JPm.solve_ramp(P, case, c, JPm.ContactLoad(case, grade), log=log); del u; gc.collect()
        r = PJ.ramp_analysis(case, grade)
        CL = JPm.ContactLoad(case, grade)
        CL.set_gradient(r['a_used'], json.load(open(JPm.JP / f'res_ramp1__{case}__TPU{grade}.json'))['M'])
        s, u = JPm.solve_pass2(P, case, c, CL, dict(r['reactions_after']), log=log, tag='pass2t'); del u; gc.collect()
        log('  %-20s TPU %s: gradient a = %.3f (a* = %.3f), squeeze at mid-height %.3f mm' % (case, grade, r['a_used'], r['a_star'], s['squeeze_mid_height_mm']))
    log('TPU %s all done in %.0f s' % (grade, time.time() - t0))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '85A', logfile=str(JPm.JP / 'run_jawpad.log'))
