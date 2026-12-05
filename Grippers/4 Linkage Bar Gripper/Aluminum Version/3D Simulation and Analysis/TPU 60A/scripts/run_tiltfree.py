"""Driver: the stress pass of the jaw with its bonded pad for TPU 95A with the pressure gradient over the pad height that
keeps the pad face straight against the rigid, upright container (post_jawpad.ramp_analysis). The joint reactions of
that load are the first-pass reactions combined by superposition: uniform + a x ramp."""
import sys, os, json, gc
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fea_pad as FP
import fea_jawpad as JPm
import post_jawpad as PJ


def main(grade='95A', logfile=None):
    lf = open(logfile, 'a') if logfile else None

    def log(msg):
        import resource
        msg = msg + '  [peak RSS %.2f GB]' % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6)
        print(msg, flush=True)
        if lf:
            lf.write(msg + '\n'); lf.flush()
    X, T, mat = JPm.load_mesh()
    P = JPm.JawPad(X, T, mat, FP.GRADES[grade]['E'])
    out = {}
    for case, c in FP.side_cases_with_contact(grade, 'strain').items():
        r = PJ.ramp_analysis(case, grade)
        CL = JPm.ContactLoad(case, grade)
        CL.set_gradient(r['a_used'], json.load(open(JPm.JP / f'res_ramp1__{case}__TPU{grade}.json'))['M'])
        j1 = dict(r['reactions_after'])
        s, u = JPm.solve_pass2(P, case, c, CL, j1, log=log, tag='pass2t'); del u; gc.collect()
        out[case] = s
    return out


if __name__ == '__main__':
    main(logfile=str(JPm.JP / 'run_jawpad.log'))
