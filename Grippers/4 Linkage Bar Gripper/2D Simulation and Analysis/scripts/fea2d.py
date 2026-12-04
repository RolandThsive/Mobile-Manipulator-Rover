"""Minimal 2D plane-stress FEA (linear triangles) for in-plane loaded plate parts: Delaunay mesher + solver."""
import numpy as np, math
from scipy.spatial import Delaunay
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
import shapely
from shapely.geometry import Point, Polygon
def densify(ring, h):
    c = np.asarray(ring.coords); out = []
    for a, b in zip(c[:-1], c[1:]):
        n = max(1, int(math.ceil(np.linalg.norm(b - a) / h)))
        for i in range(n): out.append(a + (b - a) * i / n)
    return np.array(out)
def mesh_polygon(poly, h, refine=()):
    """refine: list of (cx, cy, r_out, h_local) zones meshed finer."""
    pts = []
    hb_of = lambda p: min([h] + [hl for cx, cy, ro, hl in refine if math.hypot(p[0] - cx, p[1] - cy) < ro + 2 * hl])
    for ring in [poly.exterior] + list(poly.interiors):
        c = densify(ring, min([h] + [hl for _, _, _, hl in refine]))
        # thin out boundary points far from refinement zones
        keep, last = [], None
        for p in c:
            hb = hb_of(p) * 0.6
            if last is None or np.linalg.norm(p - last) >= hb * 0.999: keep.append(p); last = p
        pts.append(np.array(keep))
    xmin, ymin, xmax, ymax = poly.bounds
    def grid(hh, x0, x1, y0, y1):
        ys = np.arange(y0, y1 + hh, hh * math.sqrt(3) / 2); P = []
        for j, y in enumerate(ys):
            xs = np.arange(x0 + (hh / 2 if j % 2 else 0), x1 + hh, hh); P.append(np.column_stack([xs, np.full_like(xs, y)]))
        return np.vstack(P)
    G = grid(h, xmin, xmax, ymin, ymax)
    inner = poly.buffer(-0.55 * h)
    G = G[shapely.contains_xy(inner, G[:, 0], G[:, 1])]
    # drop coarse points inside refinement zones, add fine ones there
    for cx, cy, ro, hl in refine:
        G = G[np.hypot(G[:, 0] - cx, G[:, 1] - cy) > ro + 0.5 * h]
    fine = []
    for cx, cy, ro, hl in refine:
        Gf = grid(hl, cx - ro, cx + ro, cy - ro, cy + ro)
        Gf = Gf[np.hypot(Gf[:, 0] - cx, Gf[:, 1] - cy) <= ro]
        Gf = Gf[shapely.contains_xy(poly.buffer(-0.55 * hl), Gf[:, 0], Gf[:, 1])]
        fine.append(Gf)
    P = np.vstack(pts + [G] + fine)
    P = np.unique(np.round(P, 6), axis=0)
    tri = Delaunay(P).simplices
    cen = P[tri].mean(axis=1)
    ok = shapely.contains_xy(poly, cen[:, 0], cen[:, 1])
    tri = tri[ok]
    e1, e2 = P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]]
    a = 0.5 * np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0])
    tri = tri[a > 1e-9]
    # drop unused nodes
    used = np.unique(tri); remap = -np.ones(len(P), int); remap[used] = np.arange(len(used))
    return P[used], remap[tri]
def solve(P, T, t, E, nu, fixed, F):
    n = len(P); D = E / (1 - nu ** 2) * np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]])
    x, y = P[T, 0], P[T, 1]
    b = np.stack([y[:, 1] - y[:, 2], y[:, 2] - y[:, 0], y[:, 0] - y[:, 1]], 1)
    c = np.stack([x[:, 2] - x[:, 1], x[:, 0] - x[:, 2], x[:, 1] - x[:, 0]], 1)
    A = 0.5 * (b[:, 0] * c[:, 1] - b[:, 1] * c[:, 0])
    sgn = np.sign(A)[:, None]; A = np.abs(A); b *= sgn; c *= sgn
    Bm = np.zeros((len(T), 3, 6))
    Bm[:, 0, 0::2] = b; Bm[:, 1, 1::2] = c; Bm[:, 2, 0::2] = c; Bm[:, 2, 1::2] = b
    Bm /= (2 * A)[:, None, None]
    Ke = t * A[:, None, None] * np.einsum('eij,jk,ekl->eil', Bm.transpose(0, 2, 1), D, Bm)
    dof = np.stack([2 * T[:, 0], 2 * T[:, 0] + 1, 2 * T[:, 1], 2 * T[:, 1] + 1, 2 * T[:, 2], 2 * T[:, 2] + 1], 1)
    I = np.repeat(dof, 6, axis=1).ravel(); J = np.tile(dof, (1, 6)).ravel()
    K = coo_matrix((Ke.ravel(), (I, J)), shape=(2 * n, 2 * n)).tocsr()
    free = np.setdiff1d(np.arange(2 * n), fixed)
    u = np.zeros(2 * n)
    u[free] = spsolve(K[free][:, free], F[free])
    eps = np.einsum('eij,ej->ei', Bm, u[dof]); sig = eps @ D.T
    vm = np.sqrt(sig[:, 0] ** 2 - sig[:, 0] * sig[:, 1] + sig[:, 1] ** 2 + 3 * sig[:, 2] ** 2)
    s1 = 0.5 * (sig[:, 0] + sig[:, 1]) + np.sqrt((0.5 * (sig[:, 0] - sig[:, 1])) ** 2 + sig[:, 2] ** 2)
    R = K @ u - F
    return u, sig, vm, s1, A, R
def boundary_nodes_on_circle(P, cx, cy, r, tol=0.05):
    d = np.hypot(P[:, 0] - cx, P[:, 1] - cy); return np.where(np.abs(d - r) < tol)[0]
def bearing_load(P, F, nodes, cx, cy, fx, fy):
    """Distribute a pin force (fx, fy) acting ON the part over hole-edge nodes, cosine-weighted on the loaded half."""
    th0 = math.atan2(fy, fx); w = []
    for i in nodes:
        a = math.atan2(P[i, 1] - cy, P[i, 0] - cx); c = math.cos(a - th0)
        w.append(max(c, 0.0))
    w = np.array(w); s = w.sum()
    if s <= 0: raise ValueError('no loaded nodes')
    # radial pressure directions; scale so the resultant equals (fx, fy)
    dirs = np.array([[P[i, 0] - cx, P[i, 1] - cy] for i in nodes]); dirs /= np.linalg.norm(dirs, axis=1)[:, None]
    comp = (w[:, None] * dirs).sum(0); k = (fx * comp[0] + fy * comp[1]) / (comp @ comp)
    for i, wi, d in zip(nodes, w, dirs):
        F[2 * i] += k * wi * d[0]; F[2 * i + 1] += k * wi * d[1]
    return F
