"""Three load containers for the gripper analysis, built with CadQuery (units mm, base at z = 0, axis = +z).
  1. US 12 oz / 355 mL can (211 body, 202 stay-on-tab end)          -> can_parts()
  2. 1 L Marasca olive-oil bottle, square, ROPP 31.5 x 18 alu cap    -> marasca_parts()
  3. Chartreuse 70 cl, bar-top cork stopper (29 mm finish) + overcap -> chartreuse_parts()
Each function returns an ordered dict name -> (shape, rgba, material, density g/cm3 or None).
Dimensions and their sources: notes_containers_research.md."""
import math
from collections import OrderedDict
import numpy as np
import cadquery as cq
from shapely.geometry import LineString, Polygon, box as sbox
from shapely.ops import unary_union

V = cq.Vector

# ------------------------------------------------------------------ helpers
def revolve_pts(pts):
    """Revolve a closed (r, z) polygon about the z axis (r >= 0)."""
    wp = cq.Workplane('XZ').polyline([(float(r), float(z)) for r, z in pts]).close()
    return wp.revolve(360, (0, 0, 0), (0, 1, 0)).val()

def spline_pts(ctrl, n=60):
    """Smooth (r, z) points through control points (Catmull-Rom style via cubic spline on chord length)."""
    from scipy.interpolate import CubicSpline
    c = np.asarray(ctrl, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
    cs = CubicSpline(s, c, bc_type='natural'); t = np.linspace(0, s[-1], n)
    return [tuple(p) for p in cs(t)]

def band_from_path(path, t, side='left', clip_axis=True):
    """Closed polygon of a sheet of thickness t along an open (r, z) path, offset to its left (or right) side."""
    ls = LineString(path)
    off = ls.offset_curve(t if side == 'left' else -t, join_style=2, mitre_limit=3.0)
    if off.geom_type == 'MultiLineString':
        off = max(off.geoms, key=lambda g: g.length)
    a = list(ls.coords); b = list(off.coords)
    if np.hypot(*np.subtract(a[0], b[0])) > np.hypot(*np.subtract(a[0], b[-1])):
        b = b[::-1]
    poly = Polygon(a + b[::-1]).buffer(0)
    if clip_axis:
        poly = poly.intersection(sbox(0, -1e3, 1e3, 1e3))
    if poly.geom_type == 'MultiPolygon':
        poly = max(poly.geoms, key=lambda g: g.area)
    return list(poly.simplify(0.003).exterior.coords)[:-1]

def clean_ring(coords, tol=0.02):
    """Drop the closing point and points closer than tol to the previous kept point (avoids zero-length edges)."""
    pts = [tuple(c) for c in coords]
    if np.hypot(*np.subtract(pts[0], pts[-1])) < 1e-9: pts = pts[:-1]
    out = [pts[0]]
    for q in pts[1:]:
        if np.hypot(*np.subtract(q, out[-1])) >= tol: out.append(q)
    if np.hypot(*np.subtract(out[0], out[-1])) < tol: out = out[:-1]
    return out

def arc_pts(c, r, a0, a1, n=12):
    a = np.radians(np.linspace(a0, a1, n)); return [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in a]

def pappus_volume(poly_pts):
    """Volume of the solid swept by a closed (r, z) polygon about the z axis (mm3)."""
    p = Polygon(poly_pts); return 2 * math.pi * p.area * p.centroid.x

def rounded_square(side, rc, z0, h):
    return cq.Workplane('XY').workplane(offset=z0).rect(side, side).extrude(h).edges('|Z').fillet(rc).val()

def helix_sweep(profile_pts_rz, pitch, height, radius, z0, lefthand=False):
    """Sweep a closed profile given in the local (radial, axial) plane along a helix about z."""
    helix = cq.Wire.makeHelix(pitch, height, radius, center=V(0, 0, z0), lefthand=lefthand)
    p0 = helix.startPoint(); ang = math.atan2(p0.y, p0.x)
    er, ez = V(math.cos(ang), math.sin(ang), 0), V(0, 0, 1)
    pts = [p0 + er * (dr) + ez * dz for dr, dz in profile_pts_rz]
    prof = cq.Wire.makePolygon(pts, close=True)
    return cq.Solid.sweep(cq.Face.makeFromWires(prof), [], helix, isFrenet=True) if False else \
        cq.Workplane().add(prof).toPending().sweep(cq.Workplane().add(helix), isFrenet=True).val()

ALU, ALU_LID, GLASS, OIL, LIQ_Y, BLACK, CORK = ((0.80, 0.82, 0.85, 1.0), (0.88, 0.89, 0.90, 1.0), (0.78, 0.90, 0.85, 0.35),
                                              (0.62, 0.62, 0.12, 0.85), (0.86, 0.80, 0.18, 0.85), (0.06, 0.06, 0.07, 1.0),
                                              (0.72, 0.55, 0.36, 1.0))

# ------------------------------------------------------------------ 1. US 12 oz can
CAN = dict(D_body=66.07, H=122.2, D_stand=48.0, seam_r=(26.18, 27.30), seam_z=(119.70, 122.20), neck_r=26.20,
           cs_bottom=116.20, panel_z=118.05, sheet=0.22, mass_full_kg=0.394)

def can_parts():
    R = CAN['D_body'] / 2
    prof = [(0.0, 10.0)] + spline_pts([(0.0, 10.0), (12.0, 8.3), (19.5, 4.7), (22.6, 1.3)], 25)[1:] \
        + spline_pts([(22.6, 1.3), (23.4, 0.25), (24.2, 0.03), (25.2, 0.55)], 10)[1:] \
        + spline_pts([(25.2, 0.55), (28.9, 3.5), (31.7, 6.9), (32.85, 9.9), (R, 12.6)], 25)[1:] \
        + [(R, 105.5)] + spline_pts([(R, 105.5), (32.65, 108.0), (30.5, 111.8), (28.1, 115.4), (26.7, 117.7), (CAN['neck_r'], 118.9)], 30)[1:] \
        + [(CAN['neck_r'], 119.70), (CAN['neck_r'] - 0.10, 119.70), (CAN['neck_r'] - 0.10, 115.5), (0.0, 115.5)]
    body = revolve_pts(prof)
    # double seam (body flange + end curl, rolled together)
    r0, r1 = CAN['seam_r']; z0, z1 = CAN['seam_z']
    rr = 0.42
    seam = revolve_pts(arc_pts((r1 - rr, z1 - rr), rr, 0, 90, 6) + arc_pts((r0 + rr, z1 - rr), rr, 90, 180, 6)
                       + arc_pts((r0 + rr, z0 + rr), rr, 180, 270, 6) + arc_pts((r1 - rr, z0 + rr), rr, 270, 360, 6))
    # end shell: chuck wall -> countersink -> panel, 0.22 mm sheet
    t = CAN['sheet']; zc = CAN['cs_bottom']
    path = [(r0 + 0.02, 121.75), (r0 - 0.35, 120.4), (24.75, zc + 0.55)] + arc_pts((24.20, zc + 0.55), 0.55, 0, -180, 14)[1:] \
        + [(23.40, CAN['panel_z'] - 0.45)] + arc_pts((22.90, CAN['panel_z'] - 0.45), 0.5, 0, 90, 8)[1:] + [(12.0, CAN['panel_z'] + 0.03), (0.0, CAN['panel_z'] + 0.05)]
    endshell = revolve_pts(band_from_path(path, t, 'left'))
    pz = CAN['panel_z'] + 0.05                      # panel top
    rivet = cq.Workplane('XY').workplane(offset=pz - 0.05).center(1.2, 0).circle(1.5).extrude(0.95).val().fuse(
        cq.Workplane('XY').workplane(offset=pz + 0.90).center(1.2, 0).circle(1.85).extrude(0.25).faces('>Z').edges().fillet(0.12).val())
    # score line of the tear panel: open U groove, 0.30 wide, 0.10 deep, hinge on the rivet side
    u = [(-1.2, 5.6), (-6.0, 7.3), (-12.5, 7.4), (-17.6, 5.2), (-19.6, 0.0), (-17.6, -5.2), (-12.5, -7.4), (-6.0, -7.3), (-1.2, -5.6)]
    u = spline_pts(u, 60)
    groove = LineString(u).buffer(0.15, cap_style=2)
    g = cq.Solid.extrudeLinear(cq.Face.makeFromWires(cq.Wire.makePolygon([V(x, y, pz - 0.10) for x, y in clean_ring(groove.simplify(0.005).exterior.coords)], close=True)), V(0, 0, 0.2))
    endshell = endshell.cut(g)
    # stay-on tab: 0.35 mm sheet over the rivet, nose over the tear panel, finger hole at the lift end
    outline = Polygon([(-8.2, -3.6), (-7.0, -4.6), (2.0, -5.2), (9.0, -6.1), (12.8, -5.0), (13.9, -2.4), (13.9, 2.4), (12.8, 5.0),
                       (9.0, 6.1), (2.0, 5.2), (-7.0, 4.6), (-8.2, 3.6)]).buffer(0.8).buffer(-0.8)
    hole = LineString([(6.6, 0.0), (10.4, 0.0)]).buffer(2.6)
    tabpoly = outline.difference(hole).difference(Polygon([(1.2 + 1.5 * math.cos(a), 1.5 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 32)]))
    tabpoly = tabpoly.simplify(0.01)
    wires = [cq.Wire.makePolygon([V(x, y, pz + 0.55) for x, y in clean_ring(tabpoly.exterior.coords)], close=True)]
    inner = [cq.Wire.makePolygon([V(x, y, pz + 0.55) for x, y in clean_ring(r.coords)], close=True) for r in tabpoly.interiors]
    tab = cq.Solid.extrudeLinear(cq.Face.makeFromWires(wires[0], inner), V(0, 0, 0.35))
    # the end curl is part of the double seam and the rivet is formed from the end: trim so no two solids share volume
    endshell = endshell.cut(seam); rivet = rivet.cut(endshell); tab = tab.cut(rivet)
    parts = OrderedDict()
    parts['Can_Body'] = (body, ALU, 'aluminium 3004-H19', None)
    parts['Can_End_DoubleSeam'] = (seam, ALU_LID, 'aluminium 5182', None)
    parts['Can_End_Shell'] = (endshell, ALU_LID, 'aluminium 5182', None)
    parts['Can_End_Rivet'] = (rivet, ALU_LID, 'aluminium 5182', None)
    parts['Can_End_Tab'] = (tab, ALU, 'aluminium 5182', None)
    return parts

# ------------------------------------------------------------------ 2. 1 L Marasca olive-oil bottle with ROPP 31.5 x 18 cap
MAR = dict(side=74.5, rc=13.0, H=300.0, body_h=202.5, wall=3.0, base=6.0, bore_r=10.25, finish_h=15.8, neck_r=15.5,
           root_r=13.9, crest_r=14.75, bead_r=15.4, pitch=4.0, cap_D=31.5, cap_H=18.0, cap_t=0.23, liner=1.2, fill_ml=1000.0)

def _marasca_envelope(dr=0.0):
    return spline_pts([(47.40 - dr, 202.5), (42.2 - dr, 211.0), (37.3 - dr, 220.5), (28.6 - dr, 234.0), (21.2 - dr, 247.0),
                       (17.2 - dr, 256.5), (MAR['neck_r'] + 0.1 - dr, 263.5)], 40)

def marasca_parts(with_thread=True):
    m = MAR; H = m['H']; zf = H - m['finish_h']                     # finish base z = 284.2
    prism = cq.Workplane('XY').rect(m['side'], m['side']).extrude(zf).edges('|Z').fillet(m['rc']).faces('<Z').edges().fillet(5.0).val()
    env = [(0, -1.0), (60.0, -1.0), (60.0, 200.0)] + _marasca_envelope() + [(m['neck_r'], 266.0), (m['neck_r'], zf), (0, zf)]
    outer = prism.intersect(revolve_pts(env))
    pushup = cq.Workplane('XY').sphere(97.5).translate((0, 0, -97.5 + 3.0)).val()       # 3 mm push-up, ~Ø48 at the base
    outer = outer.cut(pushup)
    # finish: sealing land, thread root, locking bead (pilfer band ledge), step to the neck
    fin = [(m['bore_r'], zf - 0.5), (m['bore_r'], H - 0.6)] + arc_pts((m['bore_r'] + 0.6, H - 0.6), 0.6, 180, 90, 6)[1:] \
        + [(m['root_r'] - 0.8, H)] + arc_pts((m['root_r'] - 0.8, H - 0.8), 0.8, 90, 0, 6)[1:] \
        + [(m['root_r'], 288.3), (m['bead_r'], 287.9), (m['bead_r'], 286.6), (14.2, 285.4), (14.2, zf + 0.6), (m['neck_r'], zf), (m['neck_r'], zf - 0.5)]
    finish = revolve_pts(fin)
    outer = outer.fuse(finish)
    if with_thread:
        prof = [(-0.05, -1.0), (0.85, -0.35), (0.85, 0.35), (-0.05, 1.0)]        # trapezoid thread, 0.85 high, 2.0 base
        th = helix_sweep(prof, m['pitch'], 1.6 * m['pitch'], m['root_r'], 290.0)
        outer = outer.fuse(th)
    inner_prism = cq.Workplane('XY').workplane(offset=m['base']).rect(m['side'] - 2 * m['wall'], m['side'] - 2 * m['wall']) \
        .extrude(zf - m['base']).edges('|Z').fillet(m['rc'] - m['wall']).faces('<Z').edges().fillet(3.0).val()
    env_in = [(0, m['base'] - 1), (60.0, m['base'] - 1), (60.0, 200.0)] + _marasca_envelope(m['wall']) + [(m['bore_r'], 267.0), (m['bore_r'], H + 1.0), (0, H + 1.0)]
    inner = inner_prism.intersect(revolve_pts(env_in)).fuse(revolve_pts([(0, 250.0), (m['bore_r'], 250.0), (m['bore_r'], H + 1.0), (0, H + 1.0)]))
    glass = outer.cut(inner)
    # oil: fill the cavity to 1000 mL
    def oil_at(h):
        return inner.intersect(cq.Workplane('XY').rect(200, 200).extrude(h).val())
    lo, hi = 150.0, 280.0
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        if oil_at(mid).Volume() < m['fill_ml'] * 1000: lo = mid
        else: hi = mid
    oil = oil_at(0.5 * (lo + hi)); m['fill_z'] = 0.5 * (lo + hi)
    # ROPP 31.5 x 18 aluminium cap, applied: liner, shell with knurl, rolled thread, bridges, band rolled under the bead
    R = m['cap_D'] / 2; t = m['cap_t']; ztop = H + m['liner'] + t
    liner = cq.Workplane('XY').workplane(offset=H).circle(14.5).extrude(m['liner']).val()
    # 18 mm shell blank; once the pilfer band is rolled under the bead it ends in the recess above the neck ring,
    # so the applied cap is 301.43 - 284.85 = 16.6 mm tall and clears the glass everywhere
    zb = 284.85
    # shell of constant thickness t: top disc, 1.2 mm corner radius, skirt, and the pilfer band below the break line
    cap_prof = [(0, ztop), (R - 1.2, ztop)] + arc_pts((R - 1.2, ztop - 1.2), 1.2, 90, 0, 8)[1:] \
        + [(R, 286.4), (R - 0.12, 285.9), (14.45 + t, 285.15), (14.45 + t, zb), (14.45, zb), (14.45, 285.05), (15.45, 286.05),
           (R - t, 286.15), (R - t, ztop - 1.2)] + arc_pts((R - 1.2, ztop - 1.2), 1.2 - t, 0, 90, 8)[1:] + [(0, ztop - t)]
    cap = revolve_pts(cap_prof)
    # knurl: 36 shallow vertical flutes (0.10 deep) on the upper skirt
    gro = [cq.Workplane('XY').workplane(offset=298.6).center(R + 0.2, 0).rect(0.6, 0.55).extrude(2.3).val().rotate(V(0, 0, 0), V(0, 0, 1), k * 10.0) for k in range(36)]
    cap = cap.cut(cq.Compound.makeCompound(gro))
    # rolled thread: the roller presses the shell into the glass thread groove (between the crests), so the skirt
    # is opened along the groove helix and a 0.23 mm U-shaped channel of shell follows the groove down to r 14.2
    zg = 290.0 + m['pitch'] / 2
    gcut = [(-0.55, -0.45), (1.10, -0.80), (1.10, 0.80), (-0.55, 0.45)]
    cap = cap.cut(helix_sweep(gcut, m['pitch'], 1.4 * m['pitch'], m['crest_r'], zg))
    # (the channel's outer edge stops 0.01 mm inside the shell surface: coincident helical faces break the boolean)
    uband = [(0.99, -1.00), (-0.55, -0.60), (-0.55, 0.60), (0.99, 1.00), (0.99, 1.00 - t), (-0.55 + t, 0.60 - t),
             (-0.55 + t, -0.60 + t), (0.99, -1.00 + t)]
    cap = cap.fuse(helix_sweep(uband, m['pitch'], 1.4 * m['pitch'], m['crest_r'], zg))
    # pilfer band: 8 bridges of 1.2 mm on the break line at z = 288.4
    ring = cq.Workplane('XY').workplane(offset=288.25).circle(R + 0.5).circle(R - 1.2).extrude(0.35).val()
    bridges = [cq.Workplane('XY').workplane(offset=288.0).center(R, 0).rect(3.0, 1.2).extrude(1.0).val().rotate(V(0, 0, 0), V(0, 0, 1), k * 45.0 + 22.5) for k in range(8)]
    cap = cap.cut(ring.cut(cq.Compound.makeCompound(bridges)))
    parts = OrderedDict()
    parts['Marasca_Glass'] = (glass, GLASS, 'soda-lime glass', 2.50)
    parts['Marasca_OliveOil'] = (oil, OIL, 'olive oil', 0.915)
    parts['ROPP_Cap_31d5x18'] = (cap, ALU, 'aluminium 8011', 2.71)
    parts['ROPP_Cap_Liner'] = (liner, (0.95, 0.95, 0.93, 1.0), 'EPE foam', 0.10)
    return parts

# ------------------------------------------------------------------ 3. Chartreuse 70 cl, bar-top stopper and overcap
CHA = dict(D=82.0, H_glass=283.5, H_total=300.85, bore_r=9.25, wall=3.5, fill_ml=700.0, density=1.05)

def chartreuse_outer_inner():
    out = spline_pts([(0.0, 15.0), (12.0, 13.8), (22.0, 9.0), (27.5, 4.0), (30.6, 1.0), (33.0, 0.0)], 30) \
        + [(36.5, 0.0)] + spline_pts([(36.5, 0.0), (39.6, 1.2), (40.8, 4.0), (41.0, 7.0)], 12)[1:] + [(41.0, 158.0)] \
        + spline_pts([(41.0, 158.0), (40.4, 170.0), (37.5, 182.0), (32.0, 194.0), (24.5, 204.0), (19.0, 212.0), (17.0, 220.0),
                      (16.0, 230.0), (15.6, 234.0)], 50)[1:] \
        + spline_pts([(15.6, 234.0), (17.4, 239.0), (18.4, 244.5), (17.4, 250.0), (15.4, 255.5), (14.8, 259.0)], 30)[1:] \
        + [(14.8, 262.0), (14.0, 266.0), (14.0, 276.0), (14.6, 277.0), (14.6, 282.0)] + arc_pts((13.4, 282.0), 1.2, 0, 90, 8)[1:] \
        + [(10.25, 283.5)] + arc_pts((10.25, 282.5), 1.0, 90, 180, 8)[1:]
    inn = [(CHA['bore_r'], 280.5), (10.0, 238.5)] + spline_pts([(10.0, 238.5), (10.6, 232.0), (12.5, 222.0), (15.5, 212.0), (21.0, 204.0),
                                                              (28.5, 194.0), (34.0, 182.0), (36.9, 170.0), (37.5, 158.0)], 50)[1:] \
        + [(37.5, 16.0)] + spline_pts([(37.5, 16.0), (35.0, 11.5), (30.0, 9.5), (22.0, 15.0), (12.0, 19.8), (0.0, 21.0)], 30)[1:]
    return out, inn

def chartreuse_parts():
    out, inn = chartreuse_outer_inner()
    glass = revolve_pts(out + inn)
    # liqueur: 700 mL in the cavity
    cav = [(0.0, 21.0)] + inn[::-1][1:] + [(0.0, 280.5)]
    cavp = Polygon([(0, 21.0)] + inn[::-1][1:] + [(0.0, 280.5)]).buffer(0)
    def vol(h):
        p = cavp.intersection(sbox(0, -1, 100, h)); return 2 * math.pi * p.area * p.centroid.x if p.area > 0 else 0.0
    lo, hi = 50.0, 280.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if vol(mid) < CHA['fill_ml'] * 1000: lo = mid
        else: hi = mid
    hf = 0.5 * (lo + hi); CHA['fill_z'] = hf
    lp = cavp.intersection(sbox(0, -1, 100, hf))
    liq = revolve_pts(list(lp.simplify(0.01).exterior.coords)[:-1])
    liq = liq.cut(glass)                       # remove the sliver where the simplified outline crosses the wall
    # bar-top stopper: cork shank Ø18.5 x 24 (as compressed in the bore) + Ø28 x 17 head
    shank = revolve_pts([(0, 259.5), (8.25, 259.5), (9.25, 260.5), (9.25, 283.5), (0, 283.5)])
    head = revolve_pts([(0, 283.5), (13.2, 283.5), (14.0, 284.3), (14.0, 299.0), (12.5, 300.5), (0, 300.5)])
    # overcap (capsule) 0.35 mm, shrunk over head, lip, waist and the top of the neck
    cpath = [(0.0, 300.5), (12.5, 300.5), (14.0, 299.0), (14.0, 283.65), (14.6, 283.2), (14.6, 277.0), (14.0, 276.0), (14.0, 266.0),
             (14.8, 262.0), (14.8, 259.0), (15.05, 257.6)]
    capsule = revolve_pts(band_from_path(cpath, 0.35, 'left'))
    parts = OrderedDict()
    parts['Chartreuse_Glass'] = (glass, (0.80, 0.86, 0.74, 0.35), 'soda-lime glass', 2.50)
    parts['Chartreuse_Liqueur'] = (liq, LIQ_Y, 'Yellow Chartreuse 43 % vol', CHA['density'])
    parts['BarTop_Cork_Shank'] = (shank, CORK, 'natural cork', 0.24)
    parts['BarTop_Head'] = (head, (0.15, 0.12, 0.10, 1.0), 'wood / polymer head', 0.75)
    parts['Overcap_Capsule'] = (capsule, BLACK, 'PVC heat-shrink', 1.35)
    return parts

def mass_props(parts, extra_kg=0.0):
    """Mass (kg) and centre of gravity (mm) from volumes and densities; parts with density None are skipped."""
    m = 0.0; mc = np.zeros(3)
    for name, (s, _, _, rho) in parts.items():
        if rho is None: continue
        vm = s.Volume() * rho / 1e6; c = s.Center(); m += vm; mc += vm * np.array([c.x, c.y, c.z])
    return m + extra_kg, (mc / m if m > 0 else mc)

def export_step(parts, path, name):
    assy = cq.Assembly(name=name)
    for n, (s, rgba, _, _) in parts.items():
        assy.add(s, name=n, color=cq.Color(*rgba))
    assy.export(path)
