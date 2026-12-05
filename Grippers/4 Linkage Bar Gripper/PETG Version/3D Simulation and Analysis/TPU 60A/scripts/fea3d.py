"""3D linear-elastic FEA of single parts: TetGen meshing of a CadQuery solid, quadratic tetrahedra (scikit-fem),
exact directional supports (local DOF rotation), loads given as surface tractions, AMG-preconditioned CG (pyamg).
Units: mm, N, MPa."""
import math
import numpy as np
import scipy.sparse as sp
import tetgen, trimesh, pyamg
from skfem import MeshTet, ElementTetP2, ElementTetP1, ElementVector, Basis, FacetBasis, asm, LinearForm
from skfem.models.elasticity import linear_elasticity, lame_parameters


def surface_of(shape, tol=0.03, ang=0.25):
    vs, tris = shape.tessellate(tol, ang)
    P = np.array([[v.x, v.y, v.z] for v in vs]); F = np.array(tris, dtype=np.int64)
    tm = trimesh.Trimesh(P, F, process=True, validate=True)
    tm.merge_vertices(digits_vertex=6)
    tm.update_faces(tm.nondegenerate_faces()); tm.remove_unreferenced_vertices()
    trimesh.repair.fix_normals(tm)
    return tm


def tet_mesh(shape, tol=0.03, ang=0.25, maxvol=0.5, minratio=1.5, mindihedral=10.0):
    tm = surface_of(shape, tol, ang)
    if not tm.is_watertight:
        raise RuntimeError('surface not watertight')
    tg = tetgen.TetGen(np.asarray(tm.vertices, float), np.asarray(tm.faces, np.int32))
    nodes, elems = tg.tetrahedralize(order=1, mindihedral=mindihedral, minratio=minratio, maxvolume=maxvol, quality=True, verbose=0)[:2]
    nodes = np.asarray(nodes, float); elems = np.asarray(elems, np.int64)
    a, b, c, d = (nodes[elems[:, i]] for i in range(4))
    vol = np.einsum('ij,ij->i', np.cross(b - a, c - a), d - a)
    neg = vol < 0
    elems[neg, 0], elems[neg, 1] = elems[neg, 1].copy(), elems[neg, 0].copy()
    return nodes, elems, tm


class Part:
    """One meshed part with a P2 vector basis. Nodes = mesh vertices followed by edge midpoints."""

    def __init__(self, name, nodes, elems, E, nu, surf=None):
        self.name, self.E, self.nu = name, E, nu
        self.m = MeshTet(nodes.T.copy(), elems.T.copy())
        self.e = ElementVector(ElementTetP2())
        self.ib = Basis(self.m, self.e, intorder=2)
        self.ndof = self.ib.N
        self.node_dofs = np.hstack([self.ib.nodal_dofs, self.ib.edge_dofs]).T          # (nnode, 3)
        p = self.m.p.T; ed = self.m.edges.T
        self.node_xyz = np.vstack([p, 0.5 * (p[ed[:, 0]] + p[ed[:, 1]])])
        self.nv = p.shape[0]
        self._edge_id = {(int(min(a, b)), int(max(a, b))): k for k, (a, b) in enumerate(ed)}
        bf = self.m.boundary_facets(); self.bfacets = bf
        tri = self.m.facets[:, bf].T
        A, B, C = p[tri[:, 0]], p[tri[:, 1]], p[tri[:, 2]]
        nrm = np.cross(B - A, C - A); ar = 0.5 * np.linalg.norm(nrm, axis=1)
        nrm = nrm / np.maximum(2 * ar[:, None], 1e-30)
        cen = (A + B + C) / 3
        # orient outward: compare with the element centroid of the facet's owner
        own = self.m.f2t[0, bf]; ec = p[self.m.t[:, own].T].mean(axis=1)
        flip = np.einsum('ij,ij->i', nrm, cen - ec) < 0; nrm[flip] *= -1
        self.f_cen, self.f_nrm, self.f_area, self.f_tri = cen, nrm, ar, tri
        self.K = None
        self.surf = surf

    # ---------------------------------------------------------------- selections
    def facets_where(self, mask):
        return self.bfacets[mask]

    def nodes_of_facets(self, facets):
        """Mesh-node ids (vertices and edge midpoints) on the given facets."""
        tri = self.m.facets[:, facets].T
        vs = np.unique(tri.ravel())
        es = set()
        for a, b, c in tri:
            for i, j in ((a, b), (b, c), (a, c)):
                es.add(self._edge_id[(min(i, j), max(i, j))])
        return np.concatenate([vs, self.nv + np.array(sorted(es), dtype=np.int64)])

    def stiffness(self):
        if self.K is None:
            self.K = asm(linear_elasticity(*lame_parameters(self.E, self.nu)), self.ib).tocsr()
        return self.K

    # ---------------------------------------------------------------- loads
    def traction_load(self, facets, tfun):
        """tfun(x) -> traction (3, ...) array on quadrature points x (3, ...)."""
        fb = FacetBasis(self.m, self.e, facets=facets, intorder=3)

        @LinearForm
        def lf(v, w):
            t = tfun(w.x)
            return t[0] * v[0] + t[1] * v[1] + t[2] * v[2]
        return asm(lf, fb)

    def resultant_load(self, facets, F, M=None, about=None):
        """Traction field on 'facets' whose resultant is force F (and moment M about point 'about'):
        t(x) = F/A + (J^-1 M') x (x - c), with c the area centroid and J the polar inertia tensor of the patch."""
        sel = np.isin(self.bfacets, facets)
        A = self.f_area[sel].sum(); c = (self.f_cen[sel] * self.f_area[sel, None]).sum(0) / A
        F = np.asarray(F, float)
        Mc = np.zeros(3)
        if M is not None:
            Mc = np.asarray(M, float) + np.cross(np.asarray(about, float) - c, F)   # moment about the centroid
        r = self.f_cen[sel] - c; a = self.f_area[sel]
        J = (a[:, None, None] * ((r ** 2).sum(1)[:, None, None] * np.eye(3) - r[:, :, None] * r[:, None, :])).sum(0)
        Om = np.linalg.lstsq(J, Mc, rcond=None)[0] if M is not None else np.zeros(3)

        def tfun(x):
            d = x - c.reshape(3, *([1] * (x.ndim - 1)))
            om = Om.reshape(3, *([1] * (x.ndim - 1)))
            rot = np.stack([om[1] * d[2] - om[2] * d[1], om[2] * d[0] - om[0] * d[2], om[0] * d[1] - om[1] * d[0]])
            return F.reshape(3, *([1] * (x.ndim - 1))) / A + rot
        return self.traction_load(facets, tfun)

    def bearing_load(self, facets, centre, F_inplane):
        """Pin force F_inplane (fx, fy) acting ON the part, as a cosine-weighted radial pressure on a z-axis hole surface."""
        fx, fy = F_inplane; th0 = math.atan2(fy, fx); cx, cy = centre

        def shape_fun(x):
            dx, dy = x[0] - cx, x[1] - cy; rr = np.sqrt(dx ** 2 + dy ** 2) + 1e-12
            w = np.maximum(np.cos(np.arctan2(dy, dx) - th0), 0.0)
            return np.stack([w * dx / rr, w * dy / rr, 0 * w])        # outward radial pressure direction on the hole wall
        f_unit = self.traction_load(facets, shape_fun)
        # scale so the resultant equals the requested force
        res = np.array([f_unit[self.node_dofs[:, k]].sum() for k in range(3)])
        mag = math.hypot(fx, fy)
        if mag == 0 or np.linalg.norm(res[:2]) == 0:
            return np.zeros(self.ndof)
        return f_unit * (mag / np.linalg.norm(res[:2]))

    def resultant(self, f, nodes=None, about=(0, 0, 0)):
        nd = self.node_dofs if nodes is None else self.node_dofs[nodes]
        x = self.node_xyz if nodes is None else self.node_xyz[nodes]
        fv = f[nd]
        return fv.sum(0), np.cross(x - np.asarray(about), fv).sum(0)

    # ---------------------------------------------------------------- supports and solve
    def solve(self, f, supports, tol=1e-9, maxiter=3000, verbose=False):
        """supports: list of (node_ids, dirs) with dirs = 'all' or an array (k,3) / per-node array (n,k,3) of directions to hold.
        Returns displacement u (ndof) and reaction vector r (ndof, global components)."""
        K = self.stiffness(); n = self.ndof
        # per node: up to 3 constrained directions -> rotation to a local basis [d1, d2, d3]
        rows, cols, vals = [], [], []
        rot_nodes = {}; fixed = []
        for nodes, dirs in supports:
            for k, nd in enumerate(nodes):
                if isinstance(dirs, str):
                    rot_nodes[nd] = 'all'
                    continue
                D = np.asarray(dirs, float)
                D = D[k] if D.ndim == 3 else D
                prev = rot_nodes.get(nd)
                if isinstance(prev, str):
                    continue
                if prev is not None:
                    D = np.vstack([prev, D])
                rot_nodes[nd] = D
        for nd, D in rot_nodes.items():
            dofs = self.node_dofs[nd]
            if isinstance(D, str):
                fixed.extend(dofs.tolist()); continue
            # orthonormal basis whose first k vectors span the constrained directions
            Q, Rr = np.linalg.qr(D.T)
            rank = int((np.abs(np.diag(Rr)) > 1e-8).sum())
            Qf = np.linalg.qr(np.hstack([Q[:, :rank], np.eye(3)]))[0][:, :3]
            if rank >= 3:
                fixed.extend(dofs.tolist()); continue
            for i in range(3):
                for j in range(3):
                    rows.append(dofs[i]); cols.append(dofs[j]); vals.append(Qf[i, j])
            fixed.extend(dofs[:rank].tolist())
        rot_set = np.array([self.node_dofs[nd] for nd, D in rot_nodes.items() if not isinstance(D, str)], dtype=np.int64).ravel()
        keep = np.setdiff1d(np.arange(n), rot_set)
        rows += keep.tolist(); cols += keep.tolist(); vals += [1.0] * len(keep)
        T = sp.csr_matrix((vals, (rows, cols)), shape=(n, n))
        # in the local system, dofs[:rank] of a rotated node are its constrained local components
        Kl = (T.T @ K @ T).tocsr(); fl = T.T @ f
        fixed = np.unique(np.array(fixed, dtype=np.int64))
        free = np.setdiff1d(np.arange(n), fixed)
        Kff = Kl[free][:, free].tocsr(); ff = fl[free]
        del Kl; import gc as _gc; _gc.collect()                 # keep the peak memory down on big meshes
        # rigid-body modes as near-nullspace for AMG
        x = self.node_xyz; B = np.zeros((n, 6))
        for k in range(3):
            B[self.node_dofs[:, k], k] = 1.0
        B[self.node_dofs[:, 0], 3] = -x[:, 1]; B[self.node_dofs[:, 1], 3] = x[:, 0]
        B[self.node_dofs[:, 1], 4] = -x[:, 2]; B[self.node_dofs[:, 2], 4] = x[:, 1]
        B[self.node_dofs[:, 0], 5] = x[:, 2]; B[self.node_dofs[:, 2], 5] = -x[:, 0]
        Bl = (T.T @ B)[free]
        ml = pyamg.smoothed_aggregation_solver(Kff, B=Bl, strength=('symmetric', {'theta': 0.0}), max_coarse=500,
                                               smooth=('jacobi', {'omega': 4.0 / 3.0}))
        res = []
        ul_f = ml.solve(ff, tol=tol, accel='cg', maxiter=maxiter, residuals=res)
        ul = np.zeros(n); ul[free] = ul_f
        u = T @ ul
        r = K @ u - f
        info = dict(iters=len(res), relres=res[-1] / res[0] if res else 0.0)
        if verbose:
            print('   %s: %d dofs, %d fixed, CG %d iters, rel. residual %.1e' % (self.name, n, len(fixed), info['iters'], info['relres']))
        return u, r, info

    # ---------------------------------------------------------------- post-processing
    def stresses(self, u):
        """Nodal (vertex) von Mises and max principal stress (MPa), L2-projected from the quadrature points."""
        lam, mu = lame_parameters(self.E, self.nu)
        uh = self.ib.interpolate(u)
        G = uh.grad                                         # (3, 3, nel, nqp)
        eps = 0.5 * (G + np.transpose(G, (1, 0, 2, 3)))
        tr = eps[0, 0] + eps[1, 1] + eps[2, 2]
        sig = 2 * mu * eps + lam * tr * np.eye(3)[:, :, None, None]
        s = np.transpose(sig, (2, 3, 0, 1))                 # (nel, nqp, 3, 3)
        ev = np.linalg.eigvalsh(s)                          # ascending
        s11, s22, s33 = sig[0, 0], sig[1, 1], sig[2, 2]; s12, s23, s13 = sig[0, 1], sig[1, 2], sig[0, 2]
        vm = np.sqrt(0.5 * ((s11 - s22) ** 2 + (s22 - s33) ** 2 + (s33 - s11) ** 2) + 3 * (s12 ** 2 + s23 ** 2 + s13 ** 2))
        b1 = self.ib.with_element(ElementTetP1())
        vm_n = b1.project(vm); s1_n = b1.project(ev[..., 2]); s3_n = b1.project(ev[..., 0])
        return dict(vm=vm_n, s1=s1_n, s3=s3_n, vm_qp_max=float(vm.max()), s1_qp_max=float(ev[..., 2].max()))

    def vertex_disp(self, u):
        return np.stack([u[self.ib.nodal_dofs[k]] for k in range(3)], axis=1)
