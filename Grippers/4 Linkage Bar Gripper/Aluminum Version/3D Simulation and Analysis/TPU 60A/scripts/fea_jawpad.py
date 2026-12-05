"""Jaw with its TPU pad bonded on: one 3D finite-element model with two materials.

Aluminium Version: the pad is a separate TPU part that wraps the jaw tip (it cannot be printed onto aluminium); it is
taken as glued to the jaw. Jaw_R (aluminium 6061-T6) and TPU_Pad_Dome_R (TPU) are meshed together by gmsh (OpenCASCADE
BooleanFragments, jawpad_alu.geo), so the mesh is conforming across the interface and the two materials share their
nodes there: a perfect bond over the whole contact between pad and jaw. Quadratic tetrahedra (scikit-fem), AMG-preconditioned conjugate gradients (pyamg), as fea3d.Part.

Loads and supports follow fea_solve.solve_jaw / solve_jaw_stress, with one change: the container no longer pushes on
the jaw's pad seat. Its contact tractions from the 2D contact solution of fea_pad (pressure, the in-plane friction
that keeps the container from being squeezed out, and the vertical friction that carries the weight, both in
proportion to the pressure) act on the pad's outer face, uniform through the pad height (z 16.5 to 29.5 mm), and reach
the jaw through the pad.
  * pass 1 holds the jaw like its pins do and gives the joint reactions;
  * pass 2 (stress pass) puts every joint force on as a distributed load and floats the jaw on a 3-2-1 support.
Units: mm, N, MPa. Right jaw in its closed pose ("local" coordinates), z unchanged."""
import math, json, time, gc
import numpy as np
import meshio
from skfem import Basis, asm
from skfem.models.elasticity import linear_elasticity, lame_parameters
from fea_setup import *            # noqa: F401,F403
import fea_pad as FP
from fea_solve import rigid_free

JP = FC / 'jawpad'
MESH_FILE = 'jawpad_alu.msh'              # gmsh jawpad_alu.geo with its default sizes
MAT_JAW, MAT_TPU = 1, 2
GRADES = ('95A', '85A', '80A', '60A')


# ------------------------------------------------------------------ mesh
def load_mesh(fn=MESH_FILE):
    """Tetrahedra of the gmsh mesh with their material (1 = jaw, aluminium; 2 = pad, TPU), unused points removed."""
    m = meshio.read(str(JP / fn))
    blocks = [i for i, c in enumerate(m.cells) if c.type == 'tetra']
    T = np.vstack([m.cells[i].data for i in blocks]).astype(np.int64)
    mat = np.concatenate([m.cell_data['gmsh:geometrical'][i] for i in blocks]).astype(np.int64)
    used = np.unique(T); remap = -np.ones(len(m.points), np.int64); remap[used] = np.arange(len(used))
    X = np.asarray(m.points[used], float); T = remap[T]
    a, b, c, d = (X[T[:, k]] for k in range(4))
    vol = np.einsum('ij,ij->i', np.cross(b - a, c - a), d - a)
    neg = vol < 0
    T[neg, 0], T[neg, 1] = T[neg, 1].copy(), T[neg, 0].copy()
    v = np.abs(vol) / 6
    assert v[mat == MAT_JAW].sum() > v[mat == MAT_TPU].sum() > 0, 'unexpected volume tags'
    return X, T, mat


class JawPad(F3.Part):
    """The jaw and its pad as one part with two materials. K = K_ALU + E_TPU * K_TPU(E = 1)."""

    def __init__(self, X, T, mat, E_tpu):
        super().__init__('JawPad_R', X, T, ALU['E'], ALU['nu'])
        self.mat = mat; self.E_tpu = float(E_tpu)
        self.el = {MAT_JAW: np.where(mat == MAT_JAW)[0], MAT_TPU: np.where(mat == MAT_TPU)[0]}
        self._Kp = self._Kt = None
        t = self.m.t
        self.v_mat = {k: np.zeros(self.nv, bool) for k in self.el}
        for k, els in self.el.items():
            self.v_mat[k][np.unique(t[:, els])] = True
        self.v_if = self.v_mat[MAT_JAW] & self.v_mat[MAT_TPU]           # interface vertices
        self.f_mat = mat[self.m.f2t[0, self.bfacets]]                       # material behind each boundary facet
        f2t = self.m.f2t
        inner = f2t[1] >= 0
        self.if_facets = np.where(inner & (mat[np.maximum(f2t[1], 0)] != mat[f2t[0]]))[0]
        vol = np.abs(np.einsum('ij,ij->i', np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]), X[T[:, 3]] - X[T[:, 0]])) / 6
        self.vol = {k: float(vol[els].sum()) for k, els in self.el.items()}

    def _asm(self, els, E, nu, chunk=12000):
        form = linear_elasticity(*lame_parameters(E, nu)); K = None
        for s in range(0, len(els), chunk):
            b = Basis(self.m, self.e, elements=els[s:s + chunk], intorder=2)
            Kc = asm(form, b).tocsr()
            K = Kc if K is None else (K + Kc)
            del b, Kc; gc.collect()
        return K

    def stiffness(self):
        if self.K is None:
            if self._Kp is None:
                self._Kp = self._asm(self.el[MAT_JAW], ALU['E'], ALU['nu'])
                self._Kt = self._asm(self.el[MAT_TPU], 1.0, FP.NU_TPU)
            self.K = (self._Kp + self.E_tpu * self._Kt).tocsr()
        return self.K

    def set_tpu(self, E):
        self.E_tpu = float(E); self.K = None; gc.collect()

    def lame(self):
        lam = np.empty(len(self.mat)); mu = np.empty(len(self.mat))
        for k, (E, nu) in ((MAT_JAW, (ALU['E'], ALU['nu'])), (MAT_TPU, (self.E_tpu, FP.NU_TPU))):
            l_, m_ = lame_parameters(E, nu); lam[self.mat == k] = l_; mu[self.mat == k] = m_
        return lam, mu

    def corner_fields(self, u):
        """Strain and stress tensors at the four corners of every element, (3, 3, nel, 4).
        Exact for quadratic elements: their strain is linear in each element."""
        Xq = np.array([[0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]]); Wq = np.full(4, 1.0 / 24)
        b = Basis(self.m, self.e, quadrature=(Xq, Wq))
        G = b.interpolate(u).grad
        eps = 0.5 * (G + np.transpose(G, (1, 0, 2, 3)))
        lam, mu = self.lame()
        tr = eps[0, 0] + eps[1, 1] + eps[2, 2]
        sig = 2 * mu[None, None, :, None] * eps + (lam[:, None] * tr)[None, None] * np.eye(3)[:, :, None, None]
        return eps, sig

    def vertex_avg(self, q, k):
        """Average of corner values q (nel, 4) over the elements of material k at each vertex (NaN elsewhere)."""
        els = self.el[k]; t = self.m.t[:, els]
        s = np.zeros(self.nv); n = np.zeros(self.nv)
        np.add.at(s, t.ravel(), q[els].T.ravel()); np.add.at(n, t.ravel(), 1.0)
        out = np.full(self.nv, np.nan); ok = n > 0; out[ok] = s[ok] / n[ok]
        return out


def invariants(eps, sig):
    """Corner values (nel, 4): von Mises, principal stresses, principal strains."""
    s = np.transpose(sig, (2, 3, 0, 1)); e = np.transpose(eps, (2, 3, 0, 1))
    sev = np.linalg.eigvalsh(s); eev = np.linalg.eigvalsh(e)
    s11, s22, s33 = s[..., 0, 0], s[..., 1, 1], s[..., 2, 2]; s12, s23, s13 = s[..., 0, 1], s[..., 1, 2], s[..., 0, 2]
    vm = np.sqrt(0.5 * ((s11 - s22) ** 2 + (s22 - s33) ** 2 + (s33 - s11) ** 2) + 3 * (s12 ** 2 + s23 ** 2 + s13 ** 2))
    return dict(vm=vm, s1=sev[..., 2], s3=sev[..., 0], e1=eev[..., 2], e3=eev[..., 0])


# ------------------------------------------------------------------ contact tractions from the 2D pad solution
_PAD2D = {}


def pad2d():
    if 'pad' not in _PAD2D:
        p, t = FP.build_mesh(); _PAD2D['pad'] = FP.Pad2D(p, t)
    return _PAD2D['pad']


class ContactLoad:
    """Traction field of one converged 2D contact state (case, grade), for any point of the pad's outer face."""

    def __init__(self, case, grade, plane='strain'):
        d = np.load(FC / f'pad_{case}__{plane}__TPU{grade}.npz'); s = json.load(open(FC / f'pad_{case}__{plane}__TPU{grade}.json'))
        base = build_cases()[case]; ft = FP.first_touch(case, base); pad = pad2d()
        self.case, self.grade, self.summary = case, grade, s
        self.cn, self.yc, self.theta = base['container'], ft['yc'], s['theta_deg']
        self.R, self.t, self.phi = FP.jaw_rt(self.theta)
        cand = d['cand']; p = d['p_nodal']; pres = d['pres_cand']
        nl = self.normal(pad.xy[cand])
        eH = self.R.T @ np.array([1.0, 0.0]); q = s['H_N'] / FP.T_PAD
        Fn = (p[:, None] * nl).sum(0); fric = q * eH - Fn
        self.kappa = float(np.linalg.norm(fric) / np.linalg.norm(Fn)); self.tau = fric / np.linalg.norm(fric)
        W = nl + self.kappa * self.tangent(nl)
        self.fz = float(base['f_z']); self.psum = float(p.sum())
        self.F_target = np.r_[(p[:, None] * W).sum(0) * FP.T_PAD, self.fz]          # total force on the pad (local)
        self.Q = np.array(s['contact_centroid_local'], float); self.Q3 = np.r_[self.Q, 23.0]
        xq = pad.xy[cand] - self.Q
        self.Mz_target = float(((xq[:, 0] * W[:, 1] - xq[:, 1] * W[:, 0]) * p).sum() * FP.T_PAD)   # about Q3
        idx = -np.ones(len(pad.xy), np.int64); idx[cand] = np.arange(len(cand))
        be = pad.b_nodes; ok = np.all(idx[be] >= 0, axis=1); E = be[ok]
        self.ea, self.eb = pad.xy[E[:, 0]], pad.xy[E[:, 1]]
        self.pe = np.c_[pres[idx[E[:, 0]]], pres[idx[E[:, 1]]], pres[idx[E[:, 2]]]]
        self.H, self.nodes_in_contact = s['H_N'], int(d['active'].sum())
        self.a, self.M_ramp = 0.0, np.zeros(3)                  # pressure gradient over the height (see set_gradient)

    def set_gradient(self, a, M_ramp):
        """Pressure p(y) (1 + a (z - 23)/4.5) over the height; M_ramp: moment about Q3 of the a = 1 ramp alone (solve_ramp)."""
        self.a, self.M_ramp = float(a), np.asarray(M_ramp, float)

    def normal(self, xy):
        """Container's outward normal (pointing into the pad), in local coordinates, at pad points xy."""
        g, ng = FP.sdf(self.cn, xy @ self.R.T + self.t - [0.0, self.yc]); return ng @ self.R

    def tangent(self, nl):
        tl = np.c_[-nl[:, 1], nl[:, 0]]; return tl * np.sign(tl @ self.tau)[:, None]

    def locate(self, xy, chunk=3000):
        """Nearest point on the 2D contact candidate edges: edge, parameter xi along it, distance."""
        n = len(xy); k = np.zeros(n, np.int64); xi = np.zeros(n); dist = np.zeros(n)
        d_ = self.eb - self.ea; L2 = (d_ ** 2).sum(1)
        for s in range(0, n, chunk):
            q = xy[s:s + chunk]
            tt = np.clip(((q[:, None, :] - self.ea[None]) * d_[None]).sum(2) / L2[None], 0.0, 1.0)
            pr = self.ea[None] + tt[..., None] * d_[None]
            dd = ((q[:, None, :] - pr) ** 2).sum(2); j = np.argmin(dd, axis=1)
            k[s:s + chunk] = j; xi[s:s + chunk] = tt[np.arange(len(q)), j]; dist[s:s + chunk] = np.sqrt(dd[np.arange(len(q)), j])
        return k, xi, dist

    def pressure(self, xy):
        k, xi, dist = self.locate(xy)
        N = np.c_[(1 - xi) * (1 - 2 * xi), xi * (2 * xi - 1), 4 * xi * (1 - xi)]       # quadratic edge shape functions
        return (N * self.pe[k]).sum(1), dist

    def traction(self, x):
        """Traction (3, ...) on the pad at quadrature points x (3, ...): pressure along the container normal, friction
        along its tangent (kappa times the pressure), weight friction along z in proportion to the pressure."""
        sh = x.shape[1:]; X = x.reshape(3, -1).T
        pr, _ = self.pressure(X[:, :2]); nl = self.normal(X[:, :2])
        if self.a:
            pr = pr * (1.0 + self.a * (X[:, 2] - 0.5 * (FP.Z_LO + FP.Z_HI)) / (0.5 * (FP.Z_HI - FP.Z_LO)))
        tin = pr[:, None] * (nl + self.kappa * self.tangent(nl))
        tz = self.fz * pr / (FP.T_PAD * self.psum)
        return np.vstack([tin.T, tz[None]]).reshape(3, *sh)


def contact_facets(P, CL, dmax=0.25):
    """Boundary facets of the pad's outer face along the 2D contact candidates (side faces only)."""
    cand = np.where((P.f_mat == MAT_TPU) & (np.abs(P.f_nrm[:, 2]) < 0.3))[0]
    k, xi, dist = CL.locate(P.f_cen[cand, :2])
    keep = cand[dist < dmax]
    pr, _ = CL.pressure(P.f_cen[keep, :2])
    return P.bfacets[keep], P.bfacets[keep[pr > 1e-6]]


def contact_load(P, CL):
    """Load vector of the contact tractions, corrected to the exact 2D resultant (force, and moment about the contact
    centroid) by a small uniform-plus-linear traction on the loaded facets."""
    fac, act = contact_facets(P, CL)
    f = P.traction_load(fac, CL.traction)
    F0, M0 = P.resultant(f, about=CL.Q3)
    Mt = np.array([0.0, 0.0, CL.Mz_target]) + CL.a * CL.M_ramp
    f = f + P.resultant_load(act, CL.F_target - F0, M=Mt - M0, about=CL.Q3)
    F1, M1 = P.resultant(f, about=CL.Q3)
    info = dict(n_facets=int(len(fac)), n_loaded=int(len(act)), F_raw=F0, M_raw=M0, F=F1, M=M1, F_target=CL.F_target,
                Mz_target=CL.Mz_target, correction_pct=float(100 * np.linalg.norm(CL.F_target - F0) / np.linalg.norm(CL.F_target)))
    return f, act, info


# ------------------------------------------------------------------ supports (as fea_solve)
def selections(P):
    return dict(A_wall=np.concatenate([radial_sel(P, *A0, 5.5, 18.5, 22.5), radial_sel(P, *A0, 5.5, 23.5, 27.5)]),
                A_web=np.concatenate([annulus_sel(P, *A0, 4.2, 5.5, 22.5), annulus_sel(P, *A0, 4.2, 5.5, 23.5)]),
                C_wall=np.concatenate([radial_sel(P, *C0, 4.5, 18.5, 22.5), radial_sel(P, *C0, 4.5, 23.5, 27.5)]),
                C_web=np.concatenate([annulus_sel(P, *C0, 3.15, 4.5, 22.5), annulus_sel(P, *C0, 3.15, 4.5, 23.5)]))


# ------------------------------------------------------------------ result fields
def fields(P, u, ref_nodes):
    """Vertex fields per material and the summary numbers of one solution."""
    eps, sig = P.corner_fields(u); inv = invariants(eps, sig)
    u_rel = rigid_free(P, u, ref_nodes)                       # relative to the joint pockets
    disp = P.vertex_disp(u_rel)
    out = dict(disp=disp)
    for k, tag in ((MAT_JAW, 'jaw'), (MAT_TPU, 'tpu')):
        for q in ('vm', 's1', 's3') + (('e1', 'e3') if k == MAT_TPU else ()):
            out[f'{q}_{tag}'] = P.vertex_avg(inv[q], k)
    # pad deformation relative to the best-fit rigid motion of the bonded interface
    vif = np.where(P.v_if)[0]
    u_pad = rigid_free(P, u, vif); Upad = P.vertex_disp(u_pad)
    out['u_pad'] = Upad
    # the interface's own departure from a rigid motion (how far the jaw is from rigid where it holds the pad)
    out['if_nonrigid'] = np.linalg.norm(Upad[vif], axis=1)
    # interface tractions (TPU side): normal (tension > 0) and shear, at each interface facet
    out.update(interface_tractions(P, sig))
    return out, inv


def interface_tractions(P, sig):
    f = P.if_facets; f2t = P.m.f2t[:, f]; mat = P.mat
    et = np.where(mat[f2t[0]] == MAT_TPU, f2t[0], f2t[1]); ep = np.where(mat[f2t[0]] == MAT_TPU, f2t[1], f2t[0])
    tri = P.m.facets[:, f].T; X = P.m.p.T
    A, B, C = X[tri[:, 0]], X[tri[:, 1]], X[tri[:, 2]]
    n = np.cross(B - A, C - A); ar = 0.5 * np.linalg.norm(n, axis=1); n /= (2 * ar[:, None])
    cen = (A + B + C) / 3; ct = X[P.m.t[:, et].T].mean(1)
    n[np.einsum('ij,ij->i', n, cen - ct) < 0] *= -1             # outward from the TPU element, into the aluminium
    tE = P.m.t[:, et].T                                           # (nf, 4) vertices of the TPU element
    S = np.zeros((len(f), 3, 3))
    for j in range(3):
        k = np.argmax(tE == tri[:, j][:, None], axis=1)            # corner of the TPU element at facet vertex j
        S += np.transpose(sig[:, :, et, k], (2, 0, 1)) / 3.0
    tvec = np.einsum('fij,fj->fi', S, n)
    sn = np.einsum('fi,fi->f', tvec, n); tau = np.linalg.norm(tvec - sn[:, None] * n, axis=1)
    return dict(if_area=ar, if_cen=cen, if_n=n, if_sn=sn, if_tau=tau, if_tvec=tvec)


def area_quantile(v, a, q):
    o = np.argsort(v); c = np.cumsum(a[o]) / a.sum(); return float(v[o][np.searchsorted(c, q)])


def summarise(P, fl, case, grade, extra):
    on_face = P.v_mat[MAT_TPU] & (np.abs(P.node_xyz[:P.nv, 0]) < 2e-3)
    zf = P.node_xyz[:P.nv, 2]
    sq = fl['u_pad'][:, 0]
    mid = on_face & (np.abs(zf - 23.0) < 0.6)
    a = fl['if_area']
    s = dict(case=case, grade=grade, E_TPU_MPa=P.E_tpu,
             max_disp_mm=float(np.linalg.norm(fl['disp'][P.v_mat[MAT_JAW]], axis=1).max()),
             vm_max_MPa=float(np.nanmax(fl['vm_jaw'])), s1_max_MPa=float(np.nanmax(fl['s1_jaw'])), s3_min_MPa=float(np.nanmin(fl['s3_jaw'])),
             tpu_vm_max_MPa=float(np.nanmax(fl['vm_tpu'])), tpu_s1_max_MPa=float(np.nanmax(fl['s1_tpu'])), tpu_s3_min_MPa=float(np.nanmin(fl['s3_tpu'])),
             tpu_strain_compression_max_pct=-100 * float(np.nanmin(fl['e3_tpu'])), tpu_strain_tension_max_pct=100 * float(np.nanmax(fl['e1_tpu'])),
             squeeze_max_mm=float(sq[on_face].max()), squeeze_mid_height_mm=float(sq[mid].max()),
             interface_area_mm2=float(a.sum()), interface_tension_max_MPa=float(fl['if_sn'].max()),
             interface_tension_p99_MPa=area_quantile(fl['if_sn'], a, 0.99), interface_compression_max_MPa=float(-fl['if_sn'].min()),
             interface_shear_max_MPa=float(fl['if_tau'].max()), interface_shear_p99_MPa=area_quantile(fl['if_tau'], a, 0.99),
             interface_nonrigid_max_mm=float(fl['if_nonrigid'].max()), interface_nonrigid_rms_mm=float(np.sqrt(np.mean(fl['if_nonrigid'] ** 2))))
    s.update(extra)
    return s


def save(tag, P, fl, summ):
    keep = {k: v for k, v in fl.items() if k in ('disp', 'u_pad', 'vm_jaw', 's1_jaw', 's3_jaw', 'vm_tpu', 's1_tpu', 's3_tpu',
                                                 'e1_tpu', 'e3_tpu', 'if_cen', 'if_n', 'if_sn', 'if_tau', 'if_area')}
    np.savez_compressed(JP / f'res_{tag}.npz', **{k: np.asarray(v, np.float32) for k, v in keep.items()})
    json.dump(summ, open(JP / f'res_{tag}.json', 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else float(o))


# ------------------------------------------------------------------ the two passes
def solve_pass1(P, case, c, CL, pole_deg=7.0, log=print):
    """Jaw held like its pins hold it (fea_solve.solve_jaw); load = contact tractions on the pad face."""
    t0 = time.time(); st = c['st']; phi = st['phi']
    sel = selections(P); N = {k: P.nodes_of_facets(v) for k, v in sel.items()}
    f, act, linfo = contact_load(P, CL)
    u_loc = rot3(np.r_[st['u'], 0.0], -phi); t_loc = np.cross([0, 0, 1.0], u_loc)
    nA = N['A_wall']; rad = radial_dirs(P.node_xyz[nA], *A0)
    xcw = P.node_xyz[N['C_wall']][:, :2] - C0
    poles = N['C_wall'][np.abs(xcw @ u_loc[:2]) / np.linalg.norm(xcw, axis=1) > math.cos(math.radians(pole_deg))]
    xc = P.node_xyz[N['C_web']]
    strip = N['C_web'][np.abs((xc[:, :2] - C0) @ t_loc[:2]) < 1.0]
    ez = np.array([[0, 0, 1.0]])
    sup = [(nA, rad), (N['A_web'], ez), (poles, u_loc[None, :]), (strip, ez)]
    u, r, info = P.solve(f, sup)
    nA_all = np.unique(np.r_[nA, N['A_web']]); nC_all = np.unique(np.r_[poles, strip])
    RA, MA = P.resultant(r, nA_all, about=(A0[0], A0[1], 23.0)); RC, MC = P.resultant(r, nC_all, about=(C0[0], C0[1], 23.0))
    ref = np.unique(np.r_[N['A_wall'], N['C_wall']])
    fl, _ = fields(P, u, ref)
    FA_loc = rot3(np.r_[st['FA'], 0], -phi)
    summ = summarise(P, fl, case, c['pad_grade'], dict(pass_='1 (pins held)', RA=RA, MA=MA, RC=RC, MC=MC, phi=phi, u_loc=u_loc,
                     F_pad_local=linfo['F'], load=linfo, FA_statics_local=FA_loc, fC_statics=st['fC'], cg_iters=info['iters'],
                     cg_relres=info['relres'], theta=c['theta'], H=c['F'], Q3=c['Q3'], ndof=P.ndof, kappa=CL.kappa,
                     time_s=time.time() - t0))
    save(f'pass1__{case}__TPU{c["pad_grade"]}', P, fl, summ)
    log('  pass 1 %-20s TPU %s  %5.1f s  CG %d  Al vm %.2f s1 %.2f | TPU vm %.2f, strain %.1f %% | squeeze %.3f mm | R_A %s (statics %s) | load corr. %.2f %%' % (
        case, c['pad_grade'], time.time() - t0, info['iters'], summ['vm_max_MPa'], summ['s1_max_MPa'], summ['tpu_vm_max_MPa'],
        summ['tpu_strain_compression_max_pct'], summ['squeeze_max_mm'], RA[:2].round(1), FA_loc[:2].round(1), linfo['correction_pct']))
    return summ, u


def solve_pass2(P, case, c, CL, j1, log=print, tag='pass2'):
    """Stress pass (fea_solve.solve_jaw_stress): joint forces as distributed loads, 3-2-1 point supports."""
    t0 = time.time(); st = c['st']; phi = st['phi']
    sel = selections(P)
    nAw, nCw = P.nodes_of_facets(sel['A_wall']), P.nodes_of_facets(sel['C_wall'])
    x = P.node_xyz
    ia = int(nAw[np.argmax(x[nAw, 0])]); ic = int(nCw[np.argmin(x[nCw, 1])])
    vp = np.where(P.v_mat[MAT_JAW])[0]; tip = int(vp[np.argmin(x[vp, 1])])
    sup = [(np.array([ia]), 'all'), (np.array([ic]), np.array([[1.0, 0, 0], [0, 0, 1.0]])), (np.array([tip]), np.array([[0, 0, 1.0]]))]
    u_loc = rot3(np.r_[st['u'], 0.0], -phi)
    f, act, linfo = contact_load(P, CL)
    # in-plane joint forces that balance the applied pad load (four-bar statics in the jaw's frame)
    Fpad, Mpad = P.resultant(f, about=np.r_[A0, 23.0])
    fC = -Mpad[2] / cross2(C0 - A0, u_loc[:2]); FA = -(Fpad[:2] + fC * u_loc[:2])
    MA = np.array([j1['MA'][0], j1['MA'][1], 0.0]); MC = np.array([j1['MC'][0], j1['MC'][1], 0.0])
    f = f + P.bearing_load(sel['A_wall'], A0, FA) + P.bearing_load(sel['C_wall'], C0, fC * u_loc[:2])
    f += P.resultant_load(sel['A_web'], np.array([0, 0, j1['RA'][2]])) + P.resultant_load(sel['C_web'], np.array([0, 0, j1['RC'][2]]))
    if np.linalg.norm(MA) > 1e-9:
        f += P.resultant_load(sel['A_wall'], np.zeros(3), M=MA, about=np.r_[A0, 23.0])
    if np.linalg.norm(MC) > 1e-9:
        f += P.resultant_load(sel['C_wall'], np.zeros(3), M=MC, about=np.r_[C0, 23.0])
    dF, dM = P.resultant(f, about=P0L)
    f += P.resultant_load(act, -dF, M=-dM, about=P0L)
    rF, rM = P.resultant(f, about=P0L)
    u, r, info = P.solve(f, sup)
    ref = np.unique(np.r_[nAw, nCw])
    fl, _ = fields(P, u, ref)
    summ = summarise(P, fl, case, c['pad_grade'], dict(pass_='2 (stress pass)', FA_local=FA, fC=fC, FA_statics_local=rot3(np.r_[st['FA'], 0], -phi)[:2],
                     fC_statics=st['fC'], RA_z=j1['RA'][2], RC_z=j1['RC'][2], MA=MA, MC=MC, imbalance_before_fix_N=float(np.linalg.norm(dF)),
                     imbalance_before_fix_Nmm=float(np.linalg.norm(dM)), residual_force=rF, residual_moment=rM,
                     support_reaction_max=float(np.abs(r).max()), cg_iters=info['iters'], cg_relres=info['relres'], load=linfo,
                     theta=c['theta'], H=c['F'], Q3=c['Q3'], ndof=P.ndof, time_s=time.time() - t0))
    summ['pressure_gradient_a'] = CL.a
    save(f'{tag}__{case}__TPU{c["pad_grade"]}', P, fl, summ)
    log('  ' + tag.ljust(6) + ' %-20s TPU %s  %5.1f s  CG %d  Al vm %.2f s1 %.2f, disp %.3f | TPU vm %.2f, strain %.1f %% | squeeze %.3f mm | f_C %.1f (statics %.1f) | max point reaction %.1e N' % (
        case, c['pad_grade'], time.time() - t0, info['iters'], summ['vm_max_MPa'], summ['s1_max_MPa'], summ['max_disp_mm'],
        summ['tpu_vm_max_MPa'], summ['tpu_strain_compression_max_pct'], summ['squeeze_max_mm'], fC, st['fC'], np.abs(r).max()))
    return summ, u


# ------------------------------------------------------------------ pressure that varies over the pad's height
def solve_ramp(P, case, c, CL, log=print):
    """First pass with the contact tractions weighted by (z - 23)/4.5 (zero at mid-height, +1 at the top face, -1 at the
    bottom face): no net force, only the moments of a pressure that grows toward the top. With the uniform solution it
    gives, by superposition, the pressure gradient over the height that keeps the pad face straight against a rigid,
    upright container. Saves the vertex displacements (relative to the bonded interface and to the joint pockets)."""
    t0 = time.time(); st = c['st']; phi = st['phi']
    sel = selections(P); N = {k: P.nodes_of_facets(v) for k, v in sel.items()}
    fac, act = contact_facets(P, CL)
    zc, hz = 0.5 * (FP.Z_LO + FP.Z_HI), 0.5 * (FP.Z_HI - FP.Z_LO)
    f = P.traction_load(fac, lambda x: CL.traction(x) * ((x[2] - zc) / hz)[None])
    u_loc = rot3(np.r_[st['u'], 0.0], -phi); t_loc = np.cross([0, 0, 1.0], u_loc)
    nA = N['A_wall']; rad = radial_dirs(P.node_xyz[nA], *A0)
    xcw = P.node_xyz[N['C_wall']][:, :2] - C0
    poles = N['C_wall'][np.abs(xcw @ u_loc[:2]) / np.linalg.norm(xcw, axis=1) > math.cos(math.radians(7.0))]
    xc = P.node_xyz[N['C_web']]
    strip = N['C_web'][np.abs((xc[:, :2] - C0) @ t_loc[:2]) < 1.0]
    ez = np.array([[0, 0, 1.0]])
    u, r, info = P.solve(f, [(nA, rad), (N['A_web'], ez), (poles, u_loc[None, :]), (strip, ez)])
    ref = np.unique(np.r_[N['A_wall'], N['C_wall']])
    vif = np.where(P.v_if)[0]
    F, M = P.resultant(f, about=CL.Q3)
    nA_all = np.unique(np.r_[nA, N['A_web']]); nC_all = np.unique(np.r_[poles, strip])
    RA, MA = P.resultant(r, nA_all, about=(A0[0], A0[1], 23.0)); RC, MC = P.resultant(r, nC_all, about=(C0[0], C0[1], 23.0))
    np.savez_compressed(JP / f'res_ramp1__{case}__TPU{c["pad_grade"]}.npz', disp=P.vertex_disp(rigid_free(P, u, ref)).astype(np.float32),
                        u_pad=P.vertex_disp(rigid_free(P, u, vif)).astype(np.float32))
    json.dump(dict(case=case, grade=c['pad_grade'], F=F, M=M, RA=RA, MA=MA, RC=RC, MC=MC, cg_iters=info['iters'], time_s=time.time() - t0),
              open(JP / f'res_ramp1__{case}__TPU{c["pad_grade"]}.json', 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else float(o))
    log('  ramp   %-20s TPU %s  %5.1f s  CG %d  net force %s N, moment about the contact centroid %s N.mm' % (
        case, c['pad_grade'], time.time() - t0, info['iters'], np.round(F, 4), np.round(M, 2)))
    return u
