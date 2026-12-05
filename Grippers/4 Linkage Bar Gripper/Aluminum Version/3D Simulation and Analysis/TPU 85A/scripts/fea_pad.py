"""Squeeze of the TPU pads against the containers (side grips).

Aluminium Version: the pad (TPU_Pad_Dome_R) is a separate TPU part that wraps the jaw tip. Between z = 18.5 and 27.5 mm
(the jaw's thickness) its section is the same at every height (493 mm2) and the jaw holds it on side faces that run
through that height; above and below the jaw a 2 mm TPU flange covers the jaw faces, so the pad and its gripping face
are 13 mm tall (z = 16.5 to 29.5 mm). A container standing upright touches the face along lines parallel to z. The pad
is solved as a 2D section at mid-height, held where it touches the jaw, with the full 13 mm height (the flanges are
held by the jaw faces they cover, much as the section is held by the jaw's edge):
  * in-plane: plane strain (or plane stress, as the soft bound), quadratic triangles, thickness t = 13 mm;
  * out of plane: anti-plane shear for the vertical friction that carries the container's weight.
The jaw is taken as rigid where it holds the pad (the jaw's own deflection is added only for display).
The container is a rigid prism (circle for the can and the Chartreuse bottle, rounded square for the Marasca bottle)
standing at x = 0 between the two jaws. The jaw closes past first touch until the horizontal pad force reaches the
force H that the motor torque gives through the four-bar at the actual contact point; frictionless normal contact is
solved exactly (active set, Newton on the jaw angle) and the friction the container needs is applied in proportion to
the contact pressure. Units: mm, N, MPa; coordinates of the right jaw in its closed pose ("local"), z unchanged."""
import math, json, time
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import splu
from scipy.optimize import brentq
import triangle as tr
from skfem import MeshTri, ElementTriP2, ElementTriP1, ElementVector, Basis, asm
from skfem.models.elasticity import linear_elasticity, lame_parameters
from skfem.models.poisson import laplace
from fea_setup import *            # noqa: F401,F403

# ------------------------------------------------------------------ materials
def gent(S):
    """Young's modulus (MPa) from Shore A hardness, Gent's relation (valid for about 40 < S < 90)."""
    return 0.0981 * (56 + 7.62336 * S) / (0.137505 * (254 - 2.54 * S))


GRADES = {
    '60A': dict(E=round(gent(60), 2), source="Gent's Shore A relation (no filament data sheet gives a modulus)"),
    '80A': dict(E=round(gent(80), 2), source="Gent's Shore A relation (no filament data sheet gives a modulus)"),
    '85A': dict(E=12.0, source='3DXFLEX TPU 85A and AzureFilm Flexible 85A data sheets, ASTM D638 (BASF Ultrafuse 85A lists 20-27 MPa, ISO 527)'),
    '95A': dict(E=26.0, source='Ultimaker TPU 95A data sheet, ASTM D638 (other brands 9-67 MPa)'),
}
NU_TPU = 0.47
T_PAD, Z_LO, Z_HI = 13.0, 16.5, 29.5                 # Aluminium Version: wrap-around pad, 13 mm tall
Y_PALM, Y_TIP = -89.22, -151.18                      # ends of the flat contact face (x = 0, outward normal -x)
PAD_NAME = 'TPU_Pad_Dome_R'

# ------------------------------------------------------------------ containers (section in the gripper x-y plane)
SHAPE = {'Can355': ('circle', 66.07 / 2), 'Chartreuse700': ('circle', 41.0), 'OliveOil1L': ('rsquare', (37.25, 13.0))}


def sdf(cn, p):
    """Signed distance (mm, > 0 outside) and outward unit normal of the container section, p relative to its centre."""
    kind, par = SHAPE[cn]
    if kind == 'circle':
        r = np.linalg.norm(p, axis=1); return r - par, p / r[:, None]
    a, rc = par
    q = np.abs(p) - (a - rc); s = np.where(p < 0, -1.0, 1.0)
    qm = np.maximum(q, 0.0); nq = np.linalg.norm(qm, axis=1)
    d = nq + np.minimum(np.maximum(q[:, 0], q[:, 1]), 0.0) - rc
    g = np.zeros_like(p); o = nq > 1e-12
    g[o] = qm[o] / nq[o, None]
    ax = np.argmax(q[~o], axis=1); gi = np.zeros(((~o).sum(), 2)); gi[np.arange((~o).sum()), ax] = 1.0; g[~o] = gi
    return d, g * s


def jaw_rt(theta):
    """Rigid map of the right jaw, local 2D -> global 2D: x_g = R x + t; also the jaw rotation phi."""
    A, C, phi, T = gl.jaw_pose(theta)
    t = np.asarray(T(np.zeros(2)), float); R = np.c_[np.asarray(T(np.array([1.0, 0.0])), float) - t, np.asarray(T(np.array([0.0, 1.0])), float) - t]
    return R, t, phi


def statics_at(theta, Fp, Q):
    """Right jaw four-bar statics for the in-plane force Fp ON the pad at local point Q."""
    A, C, phi, T = gl.jaw_pose(theta); P = np.asarray(T(np.asarray(Q, float)), float)
    u = (C - gl.B) / np.linalg.norm(C - gl.B)
    cr = lambda a, b: a[0] * b[1] - a[1] * b[0]
    fC = -cr(P - A, Fp) / cr(C - A, u)
    FA = -(np.asarray(Fp, float) + fC * u)
    return dict(A=A, C=C, P=P, phi=phi, u=u, fC=fC, FA=FA, TR=cr(A - gl.O, -FA), n=gl.rot(np.array([1.0, 0.0]), phi))


def first_touch(case, c):
    """Jaw angle at first touch, container centre (global y) and first contact point on the pad face.
    Round containers: placed so that they first touch the pad at its centre P0 (the design contact point).
    Square bottle: a tilted pad cannot meet a flat face at its centre, so the bottle is centred on P0 instead."""
    cn = c['container']; th_d = c['theta']
    ys = np.linspace(Y_TIP, Y_PALM, 3001); face = np.c_[0 * ys, ys]
    if SHAPE[cn][0] == 'circle':
        Rr = SHAPE[cn][1]
        def fx(th):
            A, C, phi, T = gl.jaw_pose(th); return T(gl.P0)[0] - Rr * math.cos(phi)
        th0 = brentq(fx, th_d - 10, th_d + 10)
        A, C, phi, T = gl.jaw_pose(th0); yc = T(gl.P0)[1] - Rr * math.sin(phi)
    else:
        def pen(th):
            R, t, phi = jaw_rt(th); yc_ = (R @ gl.P0 + t)[1]
            return sdf(cn, face @ R.T + t - [0.0, yc_])[0].min()
        th0 = brentq(pen, th_d - 2, th_d + 20)
        R, t, phi = jaw_rt(th0); yc = (R @ gl.P0 + t)[1]
    R, t, phi = jaw_rt(th0)
    d, nrm = sdf(cn, face @ R.T + t - [0.0, yc]); i = int(np.argmin(d))
    return dict(theta0=th0, yc=float(yc), Q0=face[i], phi0=phi)


# ------------------------------------------------------------------ section geometry and 2D mesh
def section_loops(z=23.0, ds=0.12):
    """Outer and inner boundary loops of the pad section at height z, sampled every ~ds mm (corners kept)."""
    pad = load_shape(PAD_NAME)
    f = cq.Workplane('XY').add(pad).section(z).val()
    faces = f.Faces() if hasattr(f, 'Faces') else [f]
    face = max(faces, key=lambda q: q.Area())
    loops = []
    for w in [face.outerWire()] + list(face.innerWires()):
        segs = []
        for e in w.Edges():
            n = max(2, int(math.ceil(e.Length() / ds)) + 1)
            pts = np.array([[p.x, p.y] for p in (e.positionAt(t) for t in np.linspace(0, 1, n))])
            segs.append(pts)
        # chain the edge polylines into one closed loop
        loop = list(segs.pop(0))
        while segs:
            end = np.array(loop[-1]); best = None
            for k, s in enumerate(segs):
                for rev in (False, True):
                    d = np.linalg.norm((s[-1] if rev else s[0]) - end)
                    if best is None or d < best[0]:
                        best = (d, k, rev)
            d, k, rev = best; s = segs.pop(k)
            s = s[::-1] if rev else s
            loop.extend(list(s[1:]))
        L = np.array(loop)
        if np.linalg.norm(L[0] - L[-1]) < 1e-6:
            L = L[:-1]
        # drop near-duplicate consecutive points
        keep = np.r_[True, np.linalg.norm(np.diff(L, axis=0), axis=1) > 0.02]
        loops.append(L[keep])
    return loops, face.Area()


def _inside_point(L):
    from matplotlib.path import Path
    pth = Path(L); c = L.mean(0)
    if pth.contains_point(c):
        return c
    lo, hi = L.min(0), L.max(0)
    for _ in range(20000):
        p = lo + np.random.rand(2) * (hi - lo)
        if pth.contains_point(p):
            return p
    raise RuntimeError('no interior point')


def build_mesh(force=False, a_far=0.03, a_near=0.006, zones=((-136.0, -107.5), (-101.0, -89.0)), x_near=2.6):
    """Quality triangle mesh of the section; finer in the skin where the containers touch."""
    fn = FC / 'pad2d_mesh.npz'
    if fn.exists() and not force:
        d = np.load(fn); return d['p'], d['t']
    loops, area = section_loops()
    V, S, H = [], [], []; off = 0
    for k, L in enumerate(loops):
        n = len(L); V.append(L); S.append(np.c_[np.arange(n), (np.arange(n) + 1) % n] + off); off += n
        if k > 0:
            H.append(_inside_point(L))
    A = dict(vertices=np.vstack(V), segments=np.vstack(S), holes=np.array(H))
    m1 = tr.triangulate(A, f'pq30a{a_far}')
    p, t = m1['vertices'], m1['triangles']
    cen = p[t].mean(1)
    near = cen[:, 0] < x_near
    near &= np.any([(cen[:, 1] > y0) & (cen[:, 1] < y1) for y0, y1 in zones], axis=0)
    m1['triangle_max_area'] = np.where(near, a_near, a_far)
    m2 = tr.triangulate(m1, 'rpq30a')
    p, t = m2['vertices'], m2['triangles'].astype(np.int64)
    # counter-clockwise triangles
    a2 = (p[t[:, 1], 0] - p[t[:, 0], 0]) * (p[t[:, 2], 1] - p[t[:, 0], 1]) - (p[t[:, 2], 0] - p[t[:, 0], 0]) * (p[t[:, 1], 1] - p[t[:, 0], 1])
    t[a2 < 0] = t[a2 < 0][:, [0, 2, 1]]
    np.savez_compressed(fn, p=p, t=t, area_cad=area)
    return p, t


# ------------------------------------------------------------------ 2D finite elements
class Pad2D:
    def __init__(self, p, t):
        self.m = MeshTri(p.T.copy(), t.T.copy())
        self.ev = ElementVector(ElementTriP2()); self.ib = Basis(self.m, self.ev, intorder=4)
        self.bz = Basis(self.m, ElementTriP2(), intorder=4)
        self.nv = self.m.p.shape[1]; self.nf = self.m.facets.shape[1]
        self.node_dofs = np.hstack([self.ib.nodal_dofs, self.ib.facet_dofs]).T          # (nnode, 2)
        self.node_zdof = np.r_[self.bz.nodal_dofs[0], self.bz.facet_dofs[0]]          # (nnode,)
        P = self.m.p.T; Fc = self.m.facets.T
        self.xy = np.vstack([P, 0.5 * (P[Fc[:, 0]] + P[Fc[:, 1]])])
        bf = self.m.boundary_facets(); self.bfac = bf
        a, b = P[Fc[bf, 0]], P[Fc[bf, 1]]; d = b - a; L = np.linalg.norm(d, axis=1)
        nrm = np.c_[d[:, 1], -d[:, 0]] / L[:, None]
        own = self.m.f2t[0, bf]; tc = P[self.m.t[:, own].T].mean(1); mid = 0.5 * (a + b)
        flip = np.einsum('ij,ij->i', nrm, mid - tc) < 0; nrm[flip] *= -1
        self.b_mid, self.b_nrm, self.b_len = mid, nrm, L
        self.b_nodes = np.c_[Fc[bf, 0], Fc[bf, 1], self.nv + bf]                       # vertex, vertex, midpoint
        self.K1 = {}

    def stiffness(self, plane):
        """Stiffness for E = 1 (per mm of thickness); plane = 'strain' or 'stress'."""
        if plane not in self.K1:
            lam, mu = lame_parameters(1.0, NU_TPU)
            if plane == 'stress':
                lam = 2 * lam * mu / (lam + 2 * mu)
            self.K1[plane] = asm(linear_elasticity(lam, mu), self.ib).tocsc()
        return self.K1[plane]

    def shear_stiffness(self):
        """Anti-plane shear (u_z) stiffness for E = 1."""
        if 'z' not in self.K1:
            self.K1['z'] = (asm(laplace, self.bz) / (2 * (1 + NU_TPU))).tocsc()
        return self.K1['z']

    def set_interface(self, jaw_tm, tol=0.06):
        """Boundary edges in contact with the jaw (distance from the edge midpoint, at z = 23, to the jaw surface)."""
        X = np.c_[self.b_mid, np.full(len(self.b_mid), 23.0)]
        d = np.abs(trimesh.proximity.signed_distance(jaw_tm, X))
        self.if_edges = np.where(d < tol)[0]
        self.if_nodes = np.unique(self.b_nodes[self.if_edges].ravel())
        fixed = self.node_dofs[self.if_nodes].ravel()
        self.free = np.setdiff1d(np.arange(self.ib.N), fixed)
        self.zfree = np.setdiff1d(np.arange(self.bz.N), self.node_zdof[self.if_nodes])
        return self.b_len[self.if_edges].sum()

    def factor(self, plane):
        key = 'lu_' + plane
        if key not in self.K1:
            K = self.stiffness(plane)
            self.K1[key] = splu(K[self.free][:, self.free].tocsc(), permc_spec='MMD_AT_PLUS_A')
        return self.K1[key]

    def zfactor(self):
        if 'lu_z' not in self.K1:
            K = self.shear_stiffness()
            self.K1['lu_z'] = splu(K[self.zfree][:, self.zfree].tocsc(), permc_spec='MMD_AT_PLUS_A')
        return self.K1['lu_z']

    def solve(self, plane, f, E):
        lu = self.factor(plane); u = np.zeros(self.ib.N); u[self.free] = lu.solve(f[self.free]) / E; return u

    def solve_z(self, fz, E):
        lu = self.zfactor(); u = np.zeros(self.bz.N); u[self.zfree] = lu.solve(fz[self.zfree]) / E; return u

    def influence(self, plane, nodes, chunk=400):
        """Displacements (E = 1) at 'nodes' (x, y) caused by unit forces at 'nodes' in x and in y: (2n, 2n) matrix,
        row 2j+a = component a at node j, column 2i+b = unit force along b at node i."""
        lu = self.factor(plane); dofs = self.node_dofs[nodes].ravel(); n2 = len(dofs)
        pos = -np.ones(self.ib.N, np.int64); pos[self.free] = np.arange(len(self.free))
        G = np.zeros((n2, n2))
        for s in range(0, n2, chunk):
            cols = np.arange(s, min(n2, s + chunk))
            Bm = np.zeros((len(self.free), len(cols)))
            for k, cdof in enumerate(dofs[cols]):
                if pos[cdof] >= 0:
                    Bm[pos[cdof], k] = 1.0
            X = lu.solve(Bm)
            ok = pos[dofs] >= 0
            G[np.ix_(np.where(ok)[0], cols)] = X[pos[dofs[ok]]]
        return G


# ------------------------------------------------------------------ contact solve for one case and one grade
def contact_solve(pad, plane, E, case, c, ft, cand, Ginf, H, fz_total, tol_gap=1e-6, maxit=60, log=None):
    """Frictionless normal contact (exact, active set) with the jaw angle as unknown so that the horizontal pad force is H.
    The in-plane friction needed to keep the container in place is applied in proportion to the contact pressure.
    Returns the converged state; forces are per mm of pad thickness inside, totals outside."""
    cn = c['container']; yc = ft['yc']; xy = pad.xy[cand]; n = len(cand)
    th = ft['theta0']; h = 1e-4
    q_target = H / T_PAD                                         # N/mm, horizontal (global +x) force on the pad
    G = Ginf / E
    kappa, tau_g = 0.0, None
    act = np.zeros(n, bool)

    def geom(th):
        R, t, phi = jaw_rt(th)
        Xg = xy @ R.T + t - [0.0, yc]
        g, ng = sdf(cn, Xg)
        Rp, tp, _ = jaw_rt(th + h); Rm, tm, _ = jaw_rt(th - h)
        dg = (sdf(cn, xy @ Rp.T + tp - [0.0, yc])[0] - sdf(cn, xy @ Rm.T + tm - [0.0, yc])[0]) / (2 * h)
        nl = ng @ R                                               # outward container normal in local coordinates (R^T n)
        eH = R.T @ np.array([1.0, 0.0])                           # global +x in local coordinates
        return g, dg, nl, eH, R, phi

    g, dg, nl, eH, R, phi = geom(th)
    act[np.argmin(g)] = True
    hist = []
    for it in range(maxit):
        # friction direction at each node: tangent of the container surface, oriented like the required friction
        if tau_g is None:
            tl = np.zeros((n, 2))
        else:
            tl = np.c_[-nl[:, 1], nl[:, 0]]; tl *= np.sign(tl @ tau_g)[:, None]
        W = nl + kappa * tl                                       # load direction per unit normal force, local
        # inner active-set loop at fixed linearisation
        for inner in range(200):
            A = np.where(act)[0]; na = len(A)
            # C[j,i] = n_j . u_j due to unit normal force (with friction) at i
            Gj = G.reshape(n, 2, n, 2)[A][:, :, A, :]           # (na,2,na,2)
            Cm = np.einsum('ja,jaib,ib->ji', nl[A], Gj, W[A])
            aH = W[A] @ eH
            M_ = np.zeros((na + 1, na + 1)); M_[:na, :na] = Cm; M_[:na, na] = dg[A]; M_[na, :na] = aH
            rhs = np.r_[-g[A], q_target]
            sol = np.linalg.solve(M_, rhs); pA, dth = sol[:na], sol[na]
            if (pA < -1e-12).any():
                act[A[np.argmin(pA)]] = False
                continue
            # gaps of all candidates
            uall = np.einsum('jaib,ib->ja', G.reshape(n, 2, n, 2)[:, :, A, :], W[A] * pA[:, None])
            gap = g + dg * dth + np.einsum('ja,ja->j', nl, uall)
            viol = (~act) & (gap < -tol_gap)
            if viol.any():
                act[np.where(viol)[0][np.argsort(gap[viol])[:max(1, viol.sum() // 4)]]] = True
                continue
            break
        p = np.zeros(n); p[A] = pA
        th_new = th + dth
        # required friction from container equilibrium: total in-plane force horizontal
        Fn = (p[:, None] * nl).sum(0)                              # normal resultant (local, per mm)
        Ftot = q_target * eH
        fric = Ftot - Fn                                           # in-plane friction resultant needed (local, per mm)
        kap_new = np.linalg.norm(fric) / max(np.linalg.norm(Fn), 1e-12)
        tau_new = fric / max(np.linalg.norm(fric), 1e-12)
        hist.append((it, na, th_new, dth, kap_new))
        conv = abs(dth) < 1e-7 and tau_g is not None and abs(kap_new - kappa) < 1e-6
        kappa, tau_g = kap_new, tau_new
        th = th_new
        g, dg, nl, eH, R, phi = geom(th)
        if conv:
            break
    # final forces at the converged state
    A = np.where(act)[0]
    tl = np.c_[-nl[:, 1], nl[:, 0]]; tl *= np.sign(tl @ tau_g)[:, None]
    W = nl + kappa * tl
    out = dict(theta=th, theta0=ft['theta0'], phi=phi, active=act.copy(), p=p, W=W, nl=nl, tl=tl, kappa=kappa, tau=tau_g,
               g=g, iters=len(hist), R=R)
    if log:
        log('     %s %-9s E %5.1f: %2d outer iterations, %3d nodes in contact, theta %.3f deg (first touch %.3f)' % (
            case, plane, E, len(hist), act.sum(), th, ft['theta0']))
    return out


def full_fields(pad, plane, E, st, cand, fz_total):
    """Displacement and stress fields of the whole section for the converged contact state."""
    f = np.zeros(pad.ib.N)
    F = st['p'][:, None] * st['W']                                # nodal forces per mm (local)
    dofs = pad.node_dofs[cand]
    np.add.at(f, dofs[:, 0], F[:, 0]); np.add.at(f, dofs[:, 1], F[:, 1])
    u = pad.solve(plane, f, E)
    fz = np.zeros(pad.bz.N); w = st['p'] / max(st['p'].sum(), 1e-12)
    np.add.at(fz, pad.node_zdof[cand], (fz_total / T_PAD) * w)
    uz = pad.solve_z(fz, E)
    # stresses and strains at quadrature points
    lam, mu = lame_parameters(E, NU_TPU)
    G_ = pad.ib.interpolate(u).grad                                # (2,2,nel,nqp)
    gz = pad.bz.interpolate(uz).grad                               # (2,nel,nqp)
    exx, eyy, exy = G_[0, 0], G_[1, 1], 0.5 * (G_[0, 1] + G_[1, 0])
    gxz, gyz = gz[0], gz[1]
    if plane == 'strain':
        ezz = 0 * exx; sxx = 2 * mu * exx + lam * (exx + eyy); syy = 2 * mu * eyy + lam * (exx + eyy); szz = lam * (exx + eyy)
    else:
        ls = 2 * lam * mu / (lam + 2 * mu)
        sxx = 2 * mu * exx + ls * (exx + eyy); syy = 2 * mu * eyy + ls * (exx + eyy); szz = 0 * exx
        ezz = -NU_TPU / (1 - NU_TPU) * (exx + eyy)
    sxy = 2 * mu * exy; sxz = mu * gxz; syz = mu * gyz
    S = np.stack([np.stack([sxx, sxy, sxz]), np.stack([sxy, syy, syz]), np.stack([sxz, syz, szz])])
    Eps = np.stack([np.stack([exx, exy, 0.5 * gxz]), np.stack([exy, eyy, 0.5 * gyz]), np.stack([0.5 * gxz, 0.5 * gyz, ezz])])
    s_ev = np.linalg.eigvalsh(np.transpose(S, (2, 3, 0, 1))); e_ev = np.linalg.eigvalsh(np.transpose(Eps, (2, 3, 0, 1)))
    vm = np.sqrt(0.5 * ((sxx - syy) ** 2 + (syy - szz) ** 2 + (szz - sxx) ** 2) + 3 * (sxy ** 2 + sxz ** 2 + syz ** 2))
    b1 = pad.ib.with_element(ElementTriP1())
    proj = lambda q: b1.project(q)
    out = dict(u=u, uz=uz, vm=np.maximum(proj(vm), 0), s1=proj(s_ev[..., 2]), s3=proj(s_ev[..., 0]),
               e1=proj(e_ev[..., 2]), e3=proj(e_ev[..., 0]), vm_qp=float(vm.max()), e3_qp=float(e_ev[..., 0].min()),
               e1_qp=float(e_ev[..., 2].max()))
    return out


def contact_traction(pad, st, cand):
    """Consistent contact pressure (MPa) on the candidate boundary edges from the nodal normal forces (P2 edge mass)."""
    cset = set(cand.tolist()); idx = {int(nd): k for k, nd in enumerate(cand)}
    edges = [e for e in range(len(pad.bfac)) if all(int(v) in cset for v in pad.b_nodes[e])]
    nodes = cand; n = len(nodes)
    Mb = sp.lil_matrix((n, n))
    for e in edges:
        L = pad.b_len[e]; loc = [idx[int(v)] for v in pad.b_nodes[e]]
        me = L / 30.0 * np.array([[4, -1, 2], [-1, 4, 2], [2, 2, 16]])
        for a in range(3):
            for b in range(3):
                Mb[loc[a], loc[b]] += me[a, b]
    Mb = Mb.tocsc(); used = np.asarray(Mb.sum(1)).ravel() > 0
    pres = np.zeros(n)
    if used.any():
        pres[used] = splu(Mb[used][:, used].tocsc()).solve(st['p'][used])
    return pres, edges


# ------------------------------------------------------------------ driver: one case, one plane assumption, one grade
def solve_case_grade(pad, case, c, ft, cand, Ginf, plane, grade, log=print):
    """Contact solve with the grip force from the motor torque at the actual contact point (fixed-point on H)."""
    E = GRADES[grade]['E']; Q = np.asarray(ft['Q0'], float); th = ft['theta0']
    for hit in range(6):
        H = TR_MOTOR / statics_at(th, [1.0, 0.0], Q)['TR']
        st = contact_solve(pad, plane, E, case, c, ft, cand, Ginf, H, c['f_z'])
        p = st['p']; Qn = (p[:, None] * pad.xy[cand]).sum(0) / p.sum()
        H2 = TR_MOTOR / statics_at(st['theta'], [1.0, 0.0], Qn)['TR']
        Q, th = Qn, st['theta']
        if abs(H2 - H) / H < 2e-4:
            break
    fz_total = c['f_z']
    fld = full_fields(pad, plane, E, st, cand, fz_total)
    pres, pedges = contact_traction(pad, st, cand)
    u = fld['u']; nv = pad.nv
    U = np.c_[u[pad.node_dofs[:nv, 0]], u[pad.node_dofs[:nv, 1]], fld['uz'][pad.node_zdof[:nv]]]
    P_v = np.zeros(nv); vmask = cand < nv; P_v[cand[vmask]] = np.maximum(pres[vmask], 0.0)
    act = st['active']; ya = pad.xy[cand[act], 1]
    on_face = np.abs(pad.xy[:nv, 0]) < 2e-3
    sq_face = U[on_face, 0]
    overlap = float(max(0.0, -st['g'].min()))                     # how far the undeformed pad would sink into the container
    s_new = statics_at(st['theta'], [H, 0.0], Q)
    Fn = (p[:, None] * st['nl']).sum(0) * T_PAD; Ff = (p[:, None] * st['kappa'] * st['tl']).sum(0) * T_PAD
    summ = dict(case=case, plane=plane, grade=grade, E_MPa=E, nu=NU_TPU, theta_first_touch_deg=ft['theta0'], theta_deg=st['theta'],
                closing_past_touch_deg=ft['theta0'] - st['theta'], overlap_mm=overlap, H_N=H, normal_force_N=float(np.linalg.norm(Fn)),
                inplane_friction_N=float(np.linalg.norm(Ff)), weight_friction_N=abs(fz_total),
                mu_required=float(math.hypot(np.linalg.norm(Ff), fz_total) / np.linalg.norm(Fn)),
                contact_centroid_local=[float(Q[0]), float(Q[1])], contact_y_from=float(ya.min()), contact_y_to=float(ya.max()),
                contact_length_mm=float(ya.max() - ya.min()), contact_area_mm2=float((ya.max() - ya.min()) * T_PAD),
                nodes_in_contact=int(act.sum()), peak_pressure_MPa=float(pres.max()),
                mean_pressure_MPa=float(np.linalg.norm(Fn) / max((ya.max() - ya.min()) * T_PAD, 1e-9)),
                max_squeeze_mm=float(sq_face.max()), max_disp_mm=float(np.linalg.norm(U, axis=1).max()),
                vm_max_MPa=float(fld['vm'].max()), s1_max_MPa=float(fld['s1'].max()), s3_min_MPa=float(fld['s3'].min()),
                strain_tension_max_pct=100 * float(fld['e1'].max()), strain_compression_max_pct=-100 * float(fld['e3'].min()),
                strain_compression_qp_pct=-100 * fld['e3_qp'], vm_qp_MPa=fld['vm_qp'],
                FA_N=s_new['FA'].tolist(), fC_N=float(s_new['fC']), phi_deg=math.degrees(st['phi']), iterations=st['iters'],
                H_fixed_point_iters=hit + 1)
    tag = f'{case}__{plane}__TPU{grade}'
    np.savez_compressed(FC / f'pad_{tag}.npz', U=U, vm=fld['vm'], s1=fld['s1'], s3=fld['s3'], e1=fld['e1'], e3=fld['e3'],
                        pressure=P_v, squeeze=U[:, 0], cand=cand, p_nodal=p, pres_cand=pres, active=act)
    json.dump(summ, open(FC / f'pad_{tag}.json', 'w'), indent=1)
    if log:
        log('  %-19s %-6s TPU %s (E %5.2f): squeeze %.3f mm, contact %.2f mm long, peak p %.2f MPa, H %.2f N, theta %.3f (%.3f past touch), strain %.1f %%' % (
            case, plane, grade, E, summ['max_squeeze_mm'], summ['contact_length_mm'], summ['peak_pressure_MPa'], H, st['theta'],
            summ['closing_past_touch_deg'], summ['strain_compression_max_pct']))
    return summ


# ------------------------------------------------------------------ side cases with the pad contact taken into account
def side_cases_with_contact(grade='95A', plane='strain'):
    """The three side grips with the loads the containers really put on the pads: jaw angle after the squeeze,
    horizontal pad force H (container in equilibrium) acting at the contact centroid Q, weight carried by friction."""
    base = build_cases(); out = {}
    for case in [k for k in base if k.endswith('_Side')]:
        c = dict(base[case]); s = json.load(open(FC / f'pad_{case}__{plane}__TPU{grade}.json'))
        th = s['theta_deg']; Q = np.array(s['contact_centroid_local']); H = s['H_N']
        st = statics_at(th, [H, 0.0], Q)
        ft = first_touch(case, base[case])
        c.update(theta=th, theta_design=base[case]['theta'], F_design=base[case]['F'], mu_req_design=base[case]['mu_req'],
                 st=st, Fp=np.array([H, 0.0]), F=H, mu_req=s['mu_required'], slips=bool(s['mu_required'] > MU_PAD),
                 gear_angle=th - gl.THETA_CLOSED, link_rot=link_angle(th), Q3=np.array([Q[0], Q[1], 23.0]), yc=ft['yc'],
                 theta_first_touch=ft['theta0'], pad_grade=grade, pad_plane=plane, N_normal=s['normal_force_N'],
                 f_inplane=s['inplane_friction_N'])
        out[case] = c
    return out


# ------------------------------------------------------------------ the whole pad study, as it was run
def candidates(pad, c, ft, window=4.0):
    """Pad boundary nodes that can touch the container: on faces turned toward it, within 'window' mm at first touch."""
    R, tt, phi = jaw_rt(ft['theta0'])
    g, ng = sdf(c['container'], pad.b_mid @ R.T + tt - [0.0, ft['yc']]); nl = ng @ R
    face = (np.einsum('ij,ij->i', pad.b_nrm, nl) < -0.3) & (g < window)
    face[pad.if_edges] = False
    return np.unique(pad.b_nodes[face].ravel())


def run_all(log=print):
    p, t = build_mesh()
    pad = Pad2D(p, t)
    pad.set_interface(F3.surface_of(load_shape('Jaw_R'), 0.02, 0.2))
    cases = build_cases(); out = {}
    for case in [k for k in cases if k.endswith('_Side')]:
        c = cases[case]; ft = first_touch(case, c); cand = candidates(pad, c, ft)
        for plane in ('strain', 'stress'):
            Ginf = pad.influence(plane, cand)
            for grade in ('60A', '80A', '85A', '95A'):
                out[(case, plane, grade)] = solve_case_grade(pad, case, c, ft, cand, Ginf, plane, grade, log)
    return out


if __name__ == '__main__':
    run_all()
