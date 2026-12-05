"""Driver: the pressure gradient over the pad height (fea_jawpad.solve_ramp) for the three side grips, TPU 95A."""
import sys, os, time, gc
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fea_pad as FP
import fea_jawpad as JPm


def main(grades=('95A',), logfile=None):
    lf = open(logfile, 'a') if logfile else None

    def log(msg):
        import resource
        msg = msg + '  [peak RSS %.2f GB]' % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6)
        print(msg, flush=True)
        if lf:
            lf.write(msg + '\n'); lf.flush()
    X, T, mat = JPm.load_mesh()
    P = JPm.JawPad(X, T, mat, FP.GRADES[grades[0]]['E'])
    for g in grades:
        P.set_tpu(FP.GRADES[g]['E'])
        for case, c in FP.side_cases_with_contact(g, 'strain').items():
            u = JPm.solve_ramp(P, case, c, JPm.ContactLoad(case, g), log=log); del u; gc.collect()


if __name__ == '__main__':
    main(logfile=str(JPm.JP / 'run_jawpad.log'))
