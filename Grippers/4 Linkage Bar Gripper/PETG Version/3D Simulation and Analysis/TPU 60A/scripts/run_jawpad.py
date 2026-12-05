"""Driver: the jaw with its bonded TPU pad (fea_jawpad) for the three side grips.
TPU 95A (the gripper's pad material): pass 1 (pins held, joint reactions) and pass 2 (stress pass).
TPU 85A, 80A, 60A: pass 1 only, for the pad's squeeze, strains and the bond stresses.
Needs the 2D pad contact results of fea_pad (run_all) and the mesh written by gmsh from jawpad4.geo."""
import sys, os, json, time, gc
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import fea_pad as FP
import fea_jawpad as JPm


def main(mesh=JPm.MESH_FILE, grades=JPm.GRADES, cases=None, logfile=None):
    lf = open(logfile, 'a') if logfile else None

    def log(msg):
        import resource
        msg = msg + '  [peak RSS %.2f GB]' % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6)
        print(msg, flush=True)
        if lf:
            lf.write(msg + '\n'); lf.flush()
    t0 = time.time()
    X, T, mat = JPm.load_mesh(mesh)
    P = JPm.JawPad(X, T, mat, FP.GRADES[grades[0]]['E'])
    log('mesh %s: %d tets (jaw %d, pad %d), %d dofs, interface %d facets' % (mesh, len(T), (mat == 1).sum(), (mat == 2).sum(), P.ndof, len(P.if_facets)))
    out = {}
    for g in grades:
        P.set_tpu(FP.GRADES[g]['E'])
        for case, c in FP.side_cases_with_contact(g, 'strain').items():
            if cases and case not in cases:
                continue
            CL = JPm.ContactLoad(case, g)
            s1, u = JPm.solve_pass1(P, case, c, CL, log=log); del u; gc.collect()
            out[(case, g, 1)] = s1
            if g == '95A':
                s2, u = JPm.solve_pass2(P, case, c, CL, s1, log=log); del u; gc.collect()
                out[(case, g, 2)] = s2
    log('all done in %.0f s' % (time.time() - t0))
    return out


if __name__ == '__main__':
    main(logfile=str(JPm.JP / 'run_jawpad.log'))
