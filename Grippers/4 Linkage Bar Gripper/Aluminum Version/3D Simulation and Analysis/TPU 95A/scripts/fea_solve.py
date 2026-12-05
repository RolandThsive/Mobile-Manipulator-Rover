"""Per-part 3D solves. Each function rebuilds what it needs from files and writes results to .cache/fea3d.
Load path per side: pad -> jaw -> (pins A, C) -> gear arms / links -> worm wheel / frame pivots -> worm, frame plates."""
import gc, json, math, time
import numpy as np
import trimesh
from fea_setup import *          # noqa: F401,F403


def jres(case):
    return json.load(open(FC / f'res_Jaw_R__{case}.json'))


# ================================================================== jaw
def solve_jaw(cases, pole_deg=7.0, log=print):
    P = get_part('Jaw_R')
    pad_tm = F3.surface_of(load_shape('TPU_Pad_Dome_R'), 0.02, 0.2)
    sel = dict(A_wall=np.concatenate([radial_sel(P, *A0, 5.5, 18.5, 22.5), radial_sel(P, *A0, 5.5, 23.5, 27.5)]),
               A_web=np.concatenate([annulus_sel(P, *A0, 4.2, 5.5, 22.5), annulus_sel(P, *A0, 4.2, 5.5, 23.5)]),
               C_wall=np.concatenate([radial_sel(P, *C0, 4.5, 18.5, 22.5), radial_sel(P, *C0, 4.5, 23.5, 27.5)]),
               C_web=np.concatenate([annulus_sel(P, *C0, 3.15, 4.5, 22.5), annulus_sel(P, *C0, 3.15, 4.5, 23.5)]))
    sel['pad'] = P.facets_where(np.abs(trimesh.proximity.signed_distance(pad_tm, P.f_cen)) < 0.05)
    N = {k: P.nodes_of_facets(v) for k, v in sel.items() if k != 'pad'}
    out = {}
    for case, c in cases.items():
        t0 = time.time(); st = c['st']; phi = st['phi']
        F_loc = rot3([c['Fp'][0], c['Fp'][1], c['f_z']], -phi)
        f = P.resultant_load(sel['pad'], F_loc, M=np.zeros(3), about=c.get('Q3', P0L))   # pad force through the contact point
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
        FA_loc = rot3(np.r_[st['FA'], 0], -phi)
        summ = save_result('Jaw_R', case, P, u, dict(RA=RA, MA=MA, RC=RC, MC=MC, phi=phi, u_loc=u_loc, F_pad_local=F_loc,
                                                       FA_statics_local=FA_loc, fC_statics=st['fC'], cg_iters=info['iters']))
        out[case] = summ
        log('  Jaw_R %-20s %5.1f s  vm %.2f MPa  s1 %.2f MPa  max disp %.3f mm  (R_A %s vs statics %s)' % (
            case, time.time() - t0, summ['vm_max_MPa'], summ['s1_max_MPa'], summ['max_disp_mm'], RA[:2].round(1), FA_loc[:2].round(1)))
    del P; gc.collect()
    return out


def rigid_free(P, u, ref_nodes):
    """Remove the rigid-body motion that best fits the given nodes (deformation relative to them)."""
    x = P.node_xyz; c = x[ref_nodes].mean(0); X = x - c
    A = np.zeros((P.ndof, 6))
    for k in range(3):
        A[P.node_dofs[:, k], k] = 1.0
    A[P.node_dofs[:, 1], 3] = -X[:, 2]; A[P.node_dofs[:, 2], 3] = X[:, 1]
    A[P.node_dofs[:, 2], 4] = -X[:, 0]; A[P.node_dofs[:, 0], 4] = X[:, 2]
    A[P.node_dofs[:, 0], 5] = -X[:, 1]; A[P.node_dofs[:, 1], 5] = X[:, 0]
    rows = P.node_dofs[ref_nodes].ravel()
    sol = np.linalg.lstsq(A[rows], u[rows], rcond=None)[0]
    return u - A @ sol


def solve_jaw_stress(cases, log=print):
    """Second jaw pass for the stress field: every joint force is applied as a distributed load (in-plane forces from the
    four-bar statics, out-of-plane forces and tilting moments from the first pass) and the jaw is held only by a 3-2-1
    set of point supports, which carry nothing because the loads balance. This avoids the stress peaks that the
    pin-like supports of the first pass put at their edges. Displacements are shown relative to the joint pockets."""
    P = get_part('Jaw_R')
    pad_tm = F3.surface_of(load_shape('TPU_Pad_Dome_R'), 0.02, 0.2)
    sel = dict(A_wall=np.concatenate([radial_sel(P, *A0, 5.5, 18.5, 22.5), radial_sel(P, *A0, 5.5, 23.5, 27.5)]),
               A_web=np.concatenate([annulus_sel(P, *A0, 4.2, 5.5, 22.5), annulus_sel(P, *A0, 4.2, 5.5, 23.5)]),
               C_wall=np.concatenate([radial_sel(P, *C0, 4.5, 18.5, 22.5), radial_sel(P, *C0, 4.5, 23.5, 27.5)]),
               C_web=np.concatenate([annulus_sel(P, *C0, 3.15, 4.5, 22.5), annulus_sel(P, *C0, 3.15, 4.5, 23.5)]))
    sel['pad'] = P.facets_where(np.abs(trimesh.proximity.signed_distance(pad_tm, P.f_cen)) < 0.05)
    nAw, nCw = P.nodes_of_facets(sel['A_wall']), P.nodes_of_facets(sel['C_wall'])
    x = P.node_xyz
    ia = int(nAw[np.argmax(x[nAw, 0])]); ic = int(nCw[np.argmin(x[nCw, 1])])
    tip = int(np.argmin(x[:, 1]))
    sup = [(np.array([ia]), 'all'), (np.array([ic]), np.array([[1.0, 0, 0], [0, 0, 1.0]])), (np.array([tip]), np.array([[0, 0, 1.0]]))]
    out = {}
    for case, c in cases.items():
        t0 = time.time(); st = c['st']; phi = st['phi']; j1 = jres(case)
        u_loc = rot3(np.r_[st['u'], 0.0], -phi)
        FA = rot3(np.r_[st['FA'], 0.0], -phi); FCv = st['fC'] * u_loc
        MA = np.array([j1['MA'][0], j1['MA'][1], 0.0]); MC = np.array([j1['MC'][0], j1['MC'][1], 0.0])
        Fpad = np.array(j1['F_pad_local'])
        f = P.resultant_load(sel['pad'], Fpad, M=np.zeros(3), about=c.get('Q3', P0L))
        f += P.bearing_load(sel['A_wall'], A0, FA[:2]) + P.bearing_load(sel['C_wall'], C0, FCv[:2])
        f += P.resultant_load(sel['A_web'], np.array([0, 0, j1['RA'][2]])) + P.resultant_load(sel['C_web'], np.array([0, 0, j1['RC'][2]]))
        if np.linalg.norm(MA) > 1e-9:
            f += P.resultant_load(sel['A_wall'], np.zeros(3), M=MA, about=np.r_[A0, 23.0])
        if np.linalg.norm(MC) > 1e-9:
            f += P.resultant_load(sel['C_wall'], np.zeros(3), M=MC, about=np.r_[C0, 23.0])
        dF, dM = P.resultant(f, about=P0L)                  # discretisation residue -> balanced out on the pad patch
        f += P.resultant_load(sel['pad'], -dF, M=-dM, about=P0L)
        rF, rM = P.resultant(f, about=P0L)
        u, r, info = P.solve(f, sup)
        ref = np.unique(np.r_[nAw, nCw]); u_rel = rigid_free(P, u, ref)
        prev = {k: v for k, v in j1.items() if k not in ('max_disp_mm', 'vm_max_MPa', 's1_max_MPa', 'vm_qp_max_MPa', 's1_qp_max_MPa', 'sf_min', 'part', 'case')}
        summ = save_result('Jaw_R', case, P, u_rel, dict(prev, stress_pass=True, residual_force=rF, residual_moment=rM,
                                                          support_reaction=np.abs(r).max(), cg_iters_stress=info['iters']))
        out[case] = summ
        log('  Jaw_R (stress pass) %-20s %5.1f s  vm %.2f MPa  s1 %.2f MPa  max disp %.3f mm  (load residue %.1e N, max point reaction %.1e N)' % (
            case, time.time() - t0, summ['vm_max_MPa'], summ['s1_max_MPa'], summ['max_disp_mm'], np.linalg.norm(rF), np.abs(r).max()))
    del P; gc.collect()
    return out


# ================================================================== links
def link_loads(c, jr):
    """In-plane forces (local link frame) and z-force on the front and back links at joint C."""
    st = c['st']; phi = st['phi']; psi = c['link_rot']
    u = np.r_[st['u'], 0.0]; t = np.cross([0, 0, 1.0], u)
    MC_g = rot3(jr['MC'], phi)
    m_t = -(MC_g @ t)                          # moment on the link pair about t (carried as opposite axial forces)
    D = m_t * u / (Z_FRONT - 23.0)
    Fpair = -st['fC'] * u                      # statics: force on the jaw at C is fC*u
    # z: the C pin carries E-clips on both links' outer faces, so the two links deflect together and share the z-force
    Z = -jr['RC'][2] / 2
    return {'Link_R_Front': (rot3(Fpair / 2 + D / 2, -psi), Z, 28.0),
            'Link_R_Back': (rot3(Fpair / 2 - D / 2, -psi), Z, 18.0)}


def solve_links(cases, log=print):
    out = {}
    for name in ('Link_R_Front', 'Link_R_Back'):
        P = get_part(name)
        zlo, zhi = (28.0, 33.0) if 'Front' in name else (13.0, 18.0)
        selC = radial_sel(P, *C0, 2.0, zlo, zhi); selB = radial_sel(P, *B0, 2.5, zlo, zhi)
        nB = P.nodes_of_facets(selB)
        for case, c in cases.items():
            t0 = time.time(); jr = jres(case)
            Floc, Z, zface = link_loads(c, jr)[name]
            f = P.bearing_load(selC, C0, Floc[:2])
            if Z != 0.0:
                f = f + P.resultant_load(selC, np.array([0, 0, Z]))          # through the pin, as axial shear on the hole wall
            u, r, info = P.solve(f, [(nB, 'all')])
            RB, MB = P.resultant(r, nB, about=(B0[0], B0[1], 0.5 * (zlo + zhi)))
            summ = save_result(name, case, P, u, dict(F_C_local=Floc, Z_C=Z, RB_local=RB, MB_local=MB, psi=c['link_rot'], cg_iters=info['iters']))
            out[(name, case)] = summ
            log('  %-14s %-20s %5.1f s  vm %.2f MPa  s1 %.2f MPa  max disp %.4f mm  (axial %.1f N, z %.1f N)' % (
                name, case, time.time() - t0, summ['vm_max_MPa'], summ['s1_max_MPa'], summ['max_disp_mm'], np.linalg.norm(Floc[:2]), Z))
        del P; gc.collect()
    return out


# ================================================================== gear arms
ARM_NAMES = {'R': ('GearArm_R_Driven_Front', 'GearArm_R_Driven_Back'), 'L': ('GearArm_L_Idler_Front', 'GearArm_L_Idler_Back')}


def side_geom(side):
    """Hub, joint-A and screw positions of one gear body in its closed pose, and the sign of its rotation."""
    if side == 'R':
        return O0, A0, SCREWS, 1.0
    m2 = lambda p: np.array([-p[0], p[1]])
    return m2(O0), m2(A0), [tuple(m2(s_)) for s_ in SCREWS], -1.0


def arm_loads(c, jr, side='R'):
    """Forces on the front and back arm at joint A, in each arm's local (closed-pose) frame.
    The left side carries the mirror image of the right-side loads (the containers and the pad friction are symmetric)."""
    st = c['st']; phi = st['phi']; d = math.radians(c['gear_angle'])
    M_on = -rot3(jr['MA'], phi); M_on[2] = 0.0
    D = np.cross(M_on, [0, 0, 1.0]) / (Z_FRONT - 23.0)
    Fpair = -np.r_[st['FA'], 0.0]
    Z = -jr['RA'][2] / 2                      # shared by both arms (E-clips on both outer faces of the A pin)
    Ff, Fb = Fpair / 2 + D / 2, Fpair / 2 - D / 2
    if side == 'L':
        Ff, Fb = mirror_vec(Ff), mirror_vec(Fb)
    rot = -d if side == 'R' else d
    nf, nb = ARM_NAMES[side]
    return {nf: (rot3(Ff, rot), Z, 28.0), nb: (rot3(Fb, rot), Z, 18.0)}


def solve_arms(cases, sides=('R', 'L'), log=print):
    out = {}
    for side in sides:
        Oc, Ac, scr, _ = side_geom(side)
        for name in ARM_NAMES[side]:
            P = get_part(name)
            zlo, zhi = (28.0, 33.0) if 'Front' in name else (13.0, 18.0)
            selA = radial_sel(P, *Ac, 2.0, zlo, zhi); selH = radial_sel(P, *Oc, 3.0, zlo, zhi)
            nH = P.nodes_of_facets(selH); radH = radial_dirs(P.node_xyz[nH], *Oc)
            nS = [P.nodes_of_facets(within_sel(P, sx, sy, 2.3)) for sx, sy in scr]
            for case, c in cases.items():
                t0 = time.time(); jr = jres(case)
                Floc, Z, zface = arm_loads(c, jr, side)[name]
                f = P.bearing_load(selA, Ac, Floc[:2])
                if Z != 0.0:
                    f = f + P.resultant_load(selA, np.array([0, 0, Z]))      # through the pin, as axial shear on the hole wall
                u, r, info = P.solve(f, [(nH, radH)] + [(n_, 'all') for n_ in nS])
                RH, _ = P.resultant(r, nH)
                RS = [P.resultant(r, n_)[0] for n_ in nS]
                torque = sum(cross2(np.array(s_) - Oc, R[:2]) for s_, R in zip(scr, RS))
                summ = save_result(name, case, P, u, dict(F_A_local=Floc, Z_A=Z, R_hub_local=RH, R_screws_local=np.array(RS),
                                                           screw_torque=torque, gear_angle=c['gear_angle'], cg_iters=info['iters']))
                out[(name, case)] = summ
                log('  %-24s %-20s %5.1f s  vm %.2f MPa  s1 %.2f MPa  max disp %.4f mm  (screw torque %.0f N.mm)' % (
                    name, case, time.time() - t0, summ['vm_max_MPa'], summ['s1_max_MPa'], summ['max_disp_mm'], torque))
            del P; gc.collect()
    return out


def mirror_vec(v):
    v = np.asarray(v, float).copy(); v[0] = -v[0]; return v


# ================================================================== worm wheels
WHEEL_NAMES = {'R': 'WormWheel_m1.0_26T_R', 'L': 'WormWheel_m1.0_26T_L'}


def mesh_point_local(gear_angle_deg, side='R'):
    """Mesh point of a wheel with the worm, its tooth tangent and its 'pushed away from the worm' direction, in the wheel's closed frame."""
    Oc, _, _, sg = side_geom(side)
    d = math.radians(gear_angle_deg) * sg                       # the left gear turns the other way
    p = np.array([3.5 * sg, 0.0, 23.0]); c = np.array([Oc[0], Oc[1], 0.0])
    return c + rot3(p - c, -d), rot3([0, 1.0, 0], -d), rot3([sg, 0, 0], -d)


def solve_wheels(cases, sides=('R', 'L'), log=print):
    out = {}
    for side in sides:
        name = WHEEL_NAMES[side]; Oc, _, scr, sg = side_geom(side)
        P = get_part(name)
        selBore = radial_sel(P, *Oc, 3.0, 18.0, 28.0); nBore = P.nodes_of_facets(selBore)
        radB = radial_dirs(P.node_xyz[nBore], *Oc)
        dirs_bore = np.concatenate([radB, np.repeat(np.array([[[0, 0, 1.0]]]), len(nBore), 0)], axis=1)
        selS = {('Front', k): radial_sel(P, sx, sy, 0.9, 25.0, 28.0) for k, (sx, sy) in enumerate(scr)}
        selS.update({('Back', k): radial_sel(P, sx, sy, 0.9, 18.0, 21.0) for k, (sx, sy) in enumerate(scr)})
        for case, c in cases.items():
            t0 = time.time()
            arms = [(json.load(open(FC / f'res_{nm}__{case}.json')), key) for nm, key in zip(ARM_NAMES[side], ('Front', 'Back'))]
            pm, tan, away = mesh_point_local(c['gear_angle'], side)
            dist = np.linalg.norm(P.f_cen - pm, axis=1)
            patch = P.facets_where((dist < 3.2) & (np.abs(P.f_cen[:, 2] - 23.0) < 4.0) & (np.abs(P.f_nrm @ tan) > 0.25))
            nPatch = P.nodes_of_facets(patch)
            f = np.zeros(P.ndof)
            for arm, key in arms:
                for k, R in enumerate(np.array(arm['R_screws_local'])):
                    Fw = -R                                            # force ON the wheel from screw k
                    f += P.bearing_load(selS[(key, k)], scr[k], Fw[:2])
                    if abs(Fw[2]) > 1e-9:
                        f += P.resultant_load(selS[(key, k)], np.array([0, 0, Fw[2]]))
            # tooth force from the worm, applied on the tooth in mesh: tangential part sized so the wheel's moment about its
            # axle balances (the bore cannot take torque), radial (separating) and axial parts from the worm geometry
            about = (Oc[0], Oc[1], 23.0)
            Mz = P.resultant(f, about=about)[1][2]
            f_t1 = P.resultant_load(patch, tan)                               # unit tangential tooth load
            f_ra = P.resultant_load(patch, F_R * away + np.array([0, 0, sg * F_A]))   # right wheel pushed +z, left -z when gripping
            Ft = -(Mz + P.resultant(f_ra, about=about)[1][2]) / P.resultant(f_t1, about=about)[1][2]
            Ftooth = Ft * tan + F_R * away + np.array([0, 0, sg * F_A])
            f += Ft * f_t1 + f_ra
            ib = nBore[np.argmax(P.node_xyz[nBore] @ tan)]                   # one bore point held tangentially (carries ~0)
            u, r, info = P.solve(f, [(nBore, dirs_bore), (np.array([ib]), tan[None, :])])
            Rt = Ftooth; Rb, _ = P.resultant(r, nBore)
            summ = save_result(name, case, P, u, dict(tooth_reaction_local=Rt, bore_reaction_local=Rb, mesh_point_local=pm,
                                                       tangent_local=tan, gear_angle=c['gear_angle'], cg_iters=info['iters']))
            out[(name, case)] = summ
            log('  %-22s %-20s %5.1f s  vm %.2f MPa  s1 %.2f MPa  max disp %.4f mm  (tooth tangential %.1f N, nominal %.1f; point reaction %.2f N)' % (
                name, case, time.time() - t0, summ['vm_max_MPa'], summ['s1_max_MPa'], summ['max_disp_mm'], abs(Ft), F_T, np.abs(r[P.node_dofs[ib]]).max()))
        del P; gc.collect()
    return out


# ================================================================== worm
def roty(v, a):
    c, s = math.cos(a), math.sin(a); v = np.asarray(v, float)
    return np.array([c * v[0] + s * v[2], v[1], -s * v[0] + c * v[2]])


def solve_worm(cases, log=print):
    name = 'Worm_m1.0_1start_N20'
    P = get_part(name)
    x, y, z = P.f_cen[:, 0], P.f_cen[:, 1], P.f_cen[:, 2] - 23.0
    rho = np.hypot(x, z)
    bore = P.facets_where((y > 9.9) & (y < 17.05) & (rho < 1.62))
    jour = P.facets_where((np.abs(rho - 4.0) < 0.08) & (y > -23.5) & (y < -18.5) & (np.abs(P.f_nrm[:, 1]) < 0.2))
    nBore = P.nodes_of_facets(bore); nJ = P.nodes_of_facets(jour)
    xj = P.node_xyz[nJ]; rj = np.c_[xj[:, 0], 0 * xj[:, 0], xj[:, 2] - 23.0]; rj = (rj / np.linalg.norm(rj, axis=1)[:, None])[:, None, :]
    out = {}
    for case, c in cases.items():
        t0 = time.time(); alpha = math.radians(26.0 * c['gear_angle'])     # worm turns 26x the gear angle about +y
        f = np.zeros(P.ndof); pts = {}
        for side, pg, Fg in (('R', np.array([3.5, 0, 23.0]), np.array([-F_R, -F_T, -F_A])), ('L', np.array([-3.5, 0, 23.0]), np.array([F_R, -F_T, F_A]))):
            pl = roty(pg - [0, 0, 23.0], -alpha) + [0, 0, 23.0]; Fl = roty(Fg, -alpha)
            d_ = np.linalg.norm(P.f_cen - pl, axis=1)
            patch = P.facets_where((d_ < 2.6) & (rho > 2.9))
            f += P.resultant_load(patch, Fl); pts[side] = pl
        u, r, info = P.solve(f, [(nBore, 'all'), (nJ, rj)])
        Rb, Mb = P.resultant(r, nBore, about=(0, 13.45, 23.0)); Rj, _ = P.resultant(r, nJ)
        summ = save_result(name, case, P, u, dict(bore_reaction_local=Rb, bore_moment_local=Mb, journal_reaction_local=Rj, alpha=alpha,
                                                   mesh_points_local=np.array([pts['R'], pts['L']]), cg_iters=info['iters']))
        out[(name, case)] = summ
        log('  %-22s %-20s %5.1f s  vm %.2f MPa  s1 %.2f MPa  max disp %.4f mm  (bore reaction %s N, torque %.0f N.mm)' % (
            name, case, time.time() - t0, summ['vm_max_MPa'], summ['s1_max_MPa'], summ['max_disp_mm'], Rb.round(1), Mb[1]))
    del P; gc.collect()
    return out


# ================================================================== frame plates
def axle_split(loads, zf, zb):
    """loads: list of (force on the shaft (3,), z). Returns the forces the shaft puts ON the front and back bearings (= plates)."""
    S = sum(L for L, _ in loads)
    Rf = -sum(L[:2] * (zz - zb) for L, zz in loads) / (zf - zb)        # reaction ON the shaft from the front bearing (in-plane)
    Rb = -S[:2] - Rf
    zsum = S[2]
    return np.r_[-Rf, zsum / 2], np.r_[-Rb, zsum / 2]            # the plates get the shaft's net axial load, half each


def plate_loads(case, c):
    """Forces ON each frame plate at its features, in the gripper frame (posed = plate frame; plates do not move)."""
    d = math.radians(c['gear_angle']); psi = c['link_rot']
    J = lambda nm: json.load(open(FC / f'res_{nm}__{case}.json'))
    aF, aB = J('GearArm_R_Driven_Front'), J('GearArm_R_Driven_Back'); bF, bB = J('GearArm_L_Idler_Front'), J('GearArm_L_Idler_Back')
    wR, wL = J('WormWheel_m1.0_26T_R'), J('WormWheel_m1.0_26T_L')
    lF, lB = J('Link_R_Front'), J('Link_R_Back'); wm = J('Worm_m1.0_1start_N20')
    g_ = lambda v, a: rot3(v, a)
    # gear axles: loads ON the axle = - reactions ON the arms / wheel (left body turned by -d)
    axR = [(-g_(aF['R_hub_local'], d), Z_FRONT), (-g_(aB['R_hub_local'], d), Z_BACK), (-g_(wR['bore_reaction_local'], d), 23.0)]
    axL = [(-g_(bF['R_hub_local'], -d), Z_FRONT), (-g_(bB['R_hub_local'], -d), Z_BACK), (-g_(wL['bore_reaction_local'], -d), 23.0)]
    # link pivot pins: forces ON the pin = - reactions ON the links (moments of the clamped links act as bearing couples)
    def pin_loads(sgn):
        out = []
        for L, zz in ((lF, Z_FRONT), (lB, Z_BACK)):
            R = -g_(L['RB_local'], psi); Mm = -g_(L['MB_local'], psi)
            if sgn < 0:
                R = mirror_vec(R); Mm = np.array([Mm[0], -Mm[1], -Mm[2]])
            out.append((R, zz, Mm))
        return out
    loads = {'Front': [], 'Back': []}
    for side, ax, ox in (('R', axR, O0), ('L', axL, np.array([-O0[0], O0[1]]))):
        Ff, Fb = axle_split(ax, 37.5, 8.5)
        loads['Front'].append(('626', ox, Ff)); loads['Back'].append(('626', ox, Fb))
    for side, sgn, bx in (('R', 1, B0), ('L', -1, np.array([-B0[0], B0[1]]))):
        pl = pin_loads(sgn)
        Ff, Fb = axle_split([(R, zz) for R, zz, _ in pl], 37.0, 9.0)
        Mtot = sum(Mm for _, _, Mm in pl); Mtot[2] = 0.0
        # the links' moment on the pin is reacted by opposite bearing forces Q (front) and -Q (back) with 28 ez x Q = -Mtot,
        # i.e. Q = (-My, Mx)/28 on the pin; the plates receive the opposite: front +dF, back -dF with dF = (My, -Mx)/28
        dF = np.cross(Mtot, [0, 0, 1.0]) / (37.0 - 9.0)
        loads['Front'].append(('625', bx, Ff + np.r_[dF[:2], 0])); loads['Back'].append(('625', bx, Fb + np.r_[-dF[:2], 0]))
    # worm: D-bore reaction -> motor -> motor holder -> 4 M2 screws per plate; journal -> spacer -> M3 screw per plate
    a = wm['alpha']; Rb = roty(wm['bore_reaction_local'], a); Mb = roty(wm['bore_moment_local'], a); Rj = roty(wm['journal_reaction_local'], a)
    Fmot = -Rb; Tmot = -Mb[1]                                          # on the motor body
    Fx_front = Tmot / (37.0 - 9.0)
    holder = [(10.11, 31.3), (-10.11, 31.3), (10.11, 41.48), (-10.11, 41.48)]
    for key, sx in (('Front', 1.0), ('Back', -1.0)):
        for hx, hy in holder:
            loads[key].append(('M2', np.array([hx, hy]), np.r_[Fmot[0] / 8 + sx * Fx_front / 4, Fmot[1] / 8, 0.0]))
        loads[key].append(('M3spacer', np.array([0.0, -28.875]), np.r_[-Rj[0] / 2, -Rj[1] / 2, 0.0]))
    return loads


COVER_M3 = [(24.93, 24.48), (-24.93, 24.48), (24.93, 40.48), (-24.93, 40.48), (18.93, 32.48), (-18.93, 32.48)]


def solve_plates(cases, log=print):
    out = {}
    for name, zr, seat in (('Frame_Plate_Front', (33.5, 40.5), 34.5), ('Frame_Plate_Back', (5.5, 12.5), 11.5)):
        P = get_part(name)
        key = 'Front' if 'Front' in name else 'Back'
        nSup = np.unique(np.concatenate([P.nodes_of_facets(radial_sel(P, x_, y_, 1.65, *zr)) for x_, y_ in COVER_M3]))
        for case, c in cases.items():
            t0 = time.time(); f = np.zeros(P.ndof); tot = np.zeros(3)
            for kind, xy, F in plate_loads(case, c)[key]:
                if kind == '626':
                    wall, ann = radial_sel(P, *xy, 9.5, *zr), annulus_sel(P, *xy, 8.25, 9.5, seat)
                elif kind == '625':
                    wall, ann = radial_sel(P, *xy, 8.0, *zr), annulus_sel(P, *xy, 6.65, 8.0, seat)
                elif kind == 'M2':
                    wall, ann = radial_sel(P, *xy, 1.1, *zr), None
                else:
                    wall, ann = radial_sel(P, *xy, 1.65, *zr), None
                f += P.bearing_load(wall, xy, F[:2])
                if ann is not None and abs(F[2]) > 1e-9:
                    f += P.resultant_load(ann, np.array([0, 0, F[2]]))
                tot += F
            u, r, info = P.solve(f, [(nSup, 'all')])
            Rs, _ = P.resultant(r, nSup)
            summ = save_result(name, case, P, u, dict(applied_total=tot, support_reaction=Rs, cg_iters=info['iters']))
            out[(name, case)] = summ
            log('  %-18s %-20s %5.1f s  vm %.2f MPa  s1 %.2f MPa  max disp %.4f mm  (net applied %s N)' % (
                name, case, time.time() - t0, summ['vm_max_MPa'], summ['s1_max_MPa'], summ['max_disp_mm'], tot.round(1)))
        del P; gc.collect()
    return out
