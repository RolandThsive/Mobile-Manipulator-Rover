# -*- coding: utf-8 -*-
"""GripperV5d6_FEM.FCMacro - FreeCAD FEM (CalculiX) set-up of Gripper V5d6 (N20) parts, Aluminium Version, for the three side grips.

It builds one FEM analysis per part, with the loads of LOAD_SHEET.md already applied:
  * Jaw (right) with its TPU pad glued on (two materials). The container's force is pressed onto a rigid strip of
    the pad face where the container touches it; the joint forces and moments at pins A and C go in through
    rigid-body constraints on the bearing seats; three point supports (3-2-1) stop rigid-body motion and carry
    less than 1 N, because the loads balance.
  * Link_R, front and back: the joint-C force through a rigid-body constraint on hole C, hole B fixed.
  * The four gear arms: the joint-A force through a rigid-body constraint on hole A, the hub held in x and y
    (rigid-body constraint), the four M2 screw holes fixed.
Material: aluminium 6061-T6, E 68900 MPa, Poisson 0.33; pad TPU 60A/80A/85A/95A, Poisson 0.47.
Coordinates: the part STEP files in CAD/Step Files/Parts are already in the gripper frame, closed pose; every load is
given in that frame (mm, N, N.mm). The back link uses Link_R.step moved 15 mm down (z 13 to 18).

Needs FreeCAD 1.0 or newer (rigid-body constraint), Gmsh and CalculiX (both ship with the FreeCAD installers).
Tested headless with the conda-forge FreeCAD 26.3.0 development build (16 Sep 2026), Gmsh and CalculiX 2.24:
all 21 analyses (3 grips x jaw, 2 links, 4 gear arms) built, meshed and solved one at a time in about 20 minutes
on 2 CPU cores (to solve: the jaw about 85 s, a gear arm about 70 s, a link 3 s). CalculiX's default solver needed
about 5.1 GB of memory for the jaw and 2.9 GB for a gear arm. README.md compares the results with the report.

How to use
  1. Keep this file in '3D Simulation and Analysis/TPU <grade>/freecad', with '3D Simulation and Analysis' next to
     the 'CAD' folder (as in 'Aluminum Version'), so it finds 'CAD/Step Files' three levels up; or set STEPS_DIR below.
  2. Choose CASES, PARTS and PAD_GRADE below.
  3. FreeCAD window: Macro > Macros... > select this file > Execute. The analyses appear in the model tree, meshed.
     For each one: double-click its CalculiX solver > Write .inp file > Run CalculiX, then open the result.
     Or set RUN = True: the macro solves them all and prints FreeCAD's peaks next to the report's (Report view).
  4. Headless: freecadcmd GripperV5d6_FEM.FCMacro, with RUN = True (and SAVE_AS / RESULTS_CSV to keep results).
"""
import os, math, json, time
import FreeCAD
import Part
import ObjectsFem
from BOPTools import SplitAPI

# ------------------------------------------------------------------ settings
STEPS_DIR = ''                      # path to the repository's 'CAD/Step Files' folder (older copies: 'Steps'); empty: search near this macro
CASES = ['Chartreuse700_Side']      # any of 'Can355_Side', 'OliveOil1L_Side', 'Chartreuse700_Side'
PARTS = ['jaw', 'links', 'gear_arms']
PAD_GRADE = '__GRADE__'                   # '60A', '80A', '85A' or '95A': pad modulus and contact-strip length (the forces
                                    # stay those of the TPU __GRADE__ grip this macro was written for; other grades' differ by 1 to 8 %)
MESH_MAX = 2.0                      # mm, largest element
MESH_FINE = 0.6                     # mm, at the pin holes, screw holes and on the contact strip
MESH_PAD = 1.2                      # mm, inside the TPU pad (its thin ribs set smaller elements anyway)
MESH_NOW = True                     # True: mesh every analysis right away and tag its mesh groups (see tag_groups)
RUN = False                         # True: also solve every analysis with CalculiX and print the peaks
RETAG_OPEN_DOCUMENT = False         # True: build nothing; tag the mesh groups of every analysis in the open document
                                    #       again (do this after re-meshing an analysis by hand)
FAST_LOOKUP = True                  # True: FreeCAD takes the nodes of picked faces and solids from Gmsh's mesh groups
                                    #       (see install_fast_lookup); False: FreeCAD's own geometric search
SAVE_AS = ''                        # optional .FCStd path to save the document at the end
RESULTS_CSV = ''                    # optional .csv path for the RUN = True results
WORK_DIR = ''                       # optional folder for the CalculiX files; empty: a temporary folder

ALU = dict(Name='Al6061T6', E='68900 MPa', nu='0.33', rho='2700 kg/m^3')
TPU_E = {'60A': 3.61, '80A': 9.35, '85A': 12.0, '95A': 26.0}      # MPa, as in the report: data sheets (85A, 95A),
                                                                   # Gent's Shore A relation (60A, 80A)
TPU_NU, TPU_RHO = '0.47', '1210 kg/m^3'
HOLE_GAP = 2.0                      # mm: the 'away from the holes' peak leaves out nodes this close to a held or loaded hole
BOND_GAP = 1.0                      # mm: the jaw's 'away from the bond's edges' peak also leaves out nodes this close to the
                                    # edges of the bond between pad and jaw (sharp corners whose peak depends on the mesh)

DATA = json.loads(r'''__DATA__''')

# ------------------------------------------------------------------ geometry helpers
def steps_dir():
    if STEPS_DIR:
        return STEPS_DIR
    here = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
    for up in ('', '..', os.path.join('..', '..'), os.path.join('..', '..', '..')):
        for name in (os.path.join('CAD', 'Step Files'), 'Step Files', 'Steps'):
            cand = os.path.normpath(os.path.join(here, up, name))
            if os.path.isdir(os.path.join(cand, 'Parts')):
                return cand
    raise RuntimeError("STEP folder not found (a 'CAD/Step Files' or 'Steps' folder with 'Parts' in it): set STEPS_DIR at the top of the macro")


def read_solid(rel):
    sh = Part.read(os.path.join(steps_dir(), 'Parts', rel))
    if not sh.Solids:
        raise RuntimeError('no solid in ' + rel)
    return sh.Solids[0]


def cyl_faces(shape, cx, cy, r, zlo=-1e9, zhi=1e9, tol=0.05):
    """Names of the z-axis cylindrical faces of radius r centred on (cx, cy), inside zlo..zhi."""
    out = []
    for i, f in enumerate(shape.Faces):
        s = f.Surface
        if s.TypeId != 'Part::GeomCylinder' or abs(abs(s.Axis.z) - 1.0) > 1e-6:
            continue
        if abs(s.Radius - r) > tol or math.hypot(s.Center.x - cx, s.Center.y - cy) > tol:
            continue
        b = f.BoundBox
        if b.ZMin >= zlo - tol and b.ZMax <= zhi + tol:
            out.append('Face%d' % (i + 1))
    return out


def faces_vertices(shape, names):
    pts = []
    for n in names:
        pts += [v.Point for v in shape.Faces[int(n[4:]) - 1].Vertexes]
    return pts


def vec(p):
    return FreeCAD.Vector(float(p[0]), float(p[1]), float(p[2]))


def add_feature(doc, name, shape):
    obj = doc.addObject('Part::Feature', name); obj.Shape = shape
    return obj


# ------------------------------------------------------------------ FEM helpers
def material(doc, an, name, E, nu, rho, refs=None):
    m = ObjectsFem.makeMaterialSolid(doc, name)
    mat = m.Material
    mat['Name'] = name; mat['YoungsModulus'] = E; mat['PoissonRatio'] = nu; mat['Density'] = rho
    m.Material = mat
    if refs:
        m.References = refs
    an.addObject(m)
    return m


def rigid_body(doc, an, name, obj, faces, node, force=None, moment=None, fix_t=(), fix_r=(), free_r=('z',)):
    """Rigid-body constraint on 'faces' tied to a reference node at 'node'. force/moment: loads on the node (N, N.mm);
    fix_t / fix_r: axes held at zero; every other degree of freedom is free."""
    rb = ObjectsFem.makeConstraintRigidBody(doc, name)
    rb.References = [(obj, tuple(faces))]
    rb.ReferenceNode = vec(node)
    for k, ax in enumerate('XYZ'):
        if ax.lower() in fix_t:
            setattr(rb, 'TranslationalMode' + ax, 'Constraint')
        elif force is not None:
            setattr(rb, 'TranslationalMode' + ax, 'Load'); setattr(rb, 'Force' + ax, '%.5f N' % force[k])
        if ax.lower() in fix_r:
            setattr(rb, 'RotationalMode' + ax, 'Constraint')
        elif moment is not None and ax.lower() not in free_r:
            setattr(rb, 'RotationalMode' + ax, 'Load'); setattr(rb, 'Moment' + ax, '%.4f N*mm' % moment[k])
    an.addObject(rb)
    return rb


def fixed(doc, an, name, obj, faces):
    c = ObjectsFem.makeConstraintFixed(doc, name); c.References = [(obj, tuple(faces))]; an.addObject(c)
    return c


def point_support(doc, an, name, obj, vertex, axes):
    d = ObjectsFem.makeConstraintDisplacement(doc, name)
    d.References = [(obj, vertex)]
    for ax in 'xyz':
        if ax in axes:
            setattr(d, ax + 'Free', False); setattr(d, ax + 'Displacement', 0.0)
    an.addObject(d)
    return d


def mesh(doc, an, name, obj, regions):
    m = ObjectsFem.makeMeshGmsh(doc, name)
    m.Shape = obj; m.ElementOrder = '2nd'
    if hasattr(m, 'SecondOrderLinear'):
        m.SecondOrderLinear = True      # mid-side nodes on straight lines: curved mid-side nodes on small
                                        # round features give CalculiX 'nonpositive jacobian' errors
    m.CharacteristicLengthMax = '%g mm' % MESH_MAX; m.CharacteristicLengthMin = '0.1 mm'
    an.addObject(m)
    for k, (size, refs) in enumerate(regions):
        r = ObjectsFem.makeMeshRegion(doc, m, size, name + '_Region%d' % (k + 1))
        r.References = refs
    return m


def solver(doc, an):
    s = ObjectsFem.makeSolverCalculiXCcxTools(doc, 'CalculiX_' + an.Name)
    s.AnalysisType = 'static'
    an.addObject(s)
    return s


# ------------------------------------------------------------------ the parts
def build_jaw(doc, case):
    d = DATA['cases'][case]['jaw']; strip = d['pad_strips'][PAD_GRADE]
    jaw = read_solid('Finger Parts/Jaw.step'); pad = read_solid('Finger Parts/TPU_Pad_Dome_R.step')
    # cut the pad at the two ends of the contact strip, so the strip is a face of its own, then glue pad and jaw
    # (a strip end at the pad's own end needs no cut: the soft grades' contact with the oil bottle runs to the pad's end)
    ys = [y for y in (strip['y_from'], strip['y_to']) if pad.BoundBox.YMin + 0.05 < y < pad.BoundBox.YMax - 0.05]
    planes = [Part.makePlane(80, 40, FreeCAD.Vector(-20, y, 50), FreeCAD.Vector(0, 1, 0), FreeCAD.Vector(1, 0, 0)) for y in ys]
    pad_cut = SplitAPI.slice(pad, planes, 'CompSolid', 0.0) if planes else pad
    body = SplitAPI.booleanFragments([jaw, pad_cut], 'CompSolid', 0.01)
    obj = add_feature(doc, 'JawPad_%s' % case, body)
    sh = obj.Shape
    jaw_ids = [i for i, s in enumerate(sh.Solids) if s.Volume > 10000.0]
    pad_ids = [i for i, s in enumerate(sh.Solids) if i not in jaw_ids and s.Volume > 1e-6]
    an = ObjectsFem.makeAnalysis(doc, 'Jaw_%s' % case)
    # The aluminium gets no reference shape, so it takes every element that is not TPU. Referencing the jaw solid instead would
    # make FreeCAD test every mesh node against the jaw's geometry one by one, which takes tens of minutes.
    alu = material(doc, an, 'Al6061_jaw_' + case, ALU['E'], ALU['nu'], ALU['rho'])
    tpu = material(doc, an, 'TPU%s_pad_%s' % (PAD_GRADE, case), '%g MPa' % TPU_E[PAD_GRADE], TPU_NU, TPU_RHO,
                   [(obj, tuple('Solid%d' % (i + 1) for i in pad_ids))])
    A, C = DATA['geometry']['A'], DATA['geometry']['C']
    fA = cyl_faces(sh, A[0], A[1], 5.5, 18.5, 27.5); fC = cyl_faces(sh, C[0], C[1], 4.5, 18.5, 27.5)
    # contact strip: the face x = 0 of the pad between the two cuts
    fS = []
    for i, f in enumerate(sh.Faces):
        b = f.BoundBox
        if f.Surface.TypeId == 'Part::GeomPlane' and abs(b.XMin) < 1e-3 and abs(b.XMax) < 1e-3 \
                and b.YMin > strip['y_from'] - 0.01 and b.YMax < strip['y_to'] + 0.01:
            fS.append('Face%d' % (i + 1))
    if len(fA) != 2 or len(fC) != 2 or not fS:
        raise RuntimeError('jaw faces not found: A %s C %s strip %s' % (fA, fC, fS))
    rigid_body(doc, an, 'PinA_%s' % case, obj, fA, d['A']['point'], d['A']['force'], d['A']['moment'])
    rigid_body(doc, an, 'PinC_%s' % case, obj, fC, d['C']['point'], d['C']['force'], d['C']['moment'])
    rigid_body(doc, an, 'Container_%s' % case, obj, fS, strip['centroid'] + [d['pad'].get('z', 23.0)], d['pad']['force'], None, free_r=('x', 'y', 'z'))
    # 3-2-1 point supports on jaw corners away from every loaded face (they carry almost nothing: the loads balance)
    busy = faces_vertices(sh, fA + fC + fS)
    jaw_solid = sh.Solids[jaw_ids[0]]
    def pick(target):
        best = None
        for i, v in enumerate(sh.Vertexes):
            if not any(v.Point.isEqual(q, 1e-6) for q in (w.Point for w in jaw_solid.Vertexes)):
                continue
            if any(v.Point.isEqual(q, 1e-6) for q in busy):
                continue
            dist = (v.Point - FreeCAD.Vector(*target)).Length
            if best is None or dist < best[0]:
                best = (dist, 'Vertex%d' % (i + 1))
        return best[1]
    point_support(doc, an, 'Support_xyz_%s' % case, obj, pick((A[0] + 8.0, A[1], 18.5)), 'xyz')
    point_support(doc, an, 'Support_xz_%s' % case, obj, pick((C[0] - 6.0, C[1], 18.5)), 'xz')
    point_support(doc, an, 'Support_z_%s' % case, obj, pick((8.0, -143.0, 27.5)), 'z')
    m = mesh(doc, an, 'Mesh_Jaw_%s' % case, obj,
             [(MESH_PAD, [(obj, tuple('Solid%d' % (i + 1) for i in pad_ids))]), (MESH_FINE, [(obj, tuple(fA + fC + fS))])])
    # mesh groups named after the two materials: FreeCAD's writer then takes each material's elements from them
    # (FreeCAD 1.0 makes mesh groups only for these objects; see tag_groups for newer versions)
    for mat, ids in ((alu, [i for i in range(len(sh.Solids)) if i not in pad_ids]), (tpu, pad_ids)):
        g = ObjectsFem.makeMeshGroup(doc, m, False, mat.Name + '_elements')
        g.References = [(obj, tuple('Solid%d' % (i + 1) for i in ids))]
    s = solver(doc, an)
    return dict(analysis=an, mesh=m, solver=s, obj=obj, part='jaw', case=case, pad_ids=pad_ids, jaw_ids=jaw_ids, strip_faces=fS, pin_faces=fA + fC,
                materials=(alu.Name, tpu.Name), holes=[(A, 5.5), (C, 4.5)],
                reference=d['result'], strip=strip)


def build_link(doc, case, which):
    d = DATA['cases'][case]['links'][which]
    sh = read_solid('Finger Parts/Link_R.step')
    dz = 0.0 if which == 'Link_R_Front' else -15.0
    if dz:
        sh = sh.copy(); sh.translate(FreeCAD.Vector(0, 0, dz))
    obj = add_feature(doc, 'Shape_%s_%s' % (which, case), sh)
    an = ObjectsFem.makeAnalysis(doc, '%s_%s' % (which, case))
    material(doc, an, 'Al6061_%s_%s' % (which, case), ALU['E'], ALU['nu'], ALU['rho'])
    B, C = DATA['geometry']['B'], DATA['geometry']['C']
    zlo, zhi = (28.0, 33.0) if dz == 0 else (13.0, 18.0)
    fC = cyl_faces(obj.Shape, C[0], C[1], 2.0, zlo, zhi); fB = cyl_faces(obj.Shape, B[0], B[1], 2.5, zlo, zhi)
    if not fC or not fB:
        raise RuntimeError('link holes not found')
    rigid_body(doc, an, 'PinC_%s_%s' % (which, case), obj, fC, d['C']['point'], d['C']['force'], None, free_r=('x', 'y', 'z'))
    fixed(doc, an, 'PivotB_%s_%s' % (which, case), obj, fB)
    m = mesh(doc, an, 'Mesh_%s_%s' % (which, case), obj, [(MESH_FINE, [(obj, tuple(fC + fB))])])
    s = solver(doc, an)
    return dict(analysis=an, mesh=m, solver=s, obj=obj, part=which, case=case, reference=d['result'], holes=[(B, 2.5), (C, 2.0)])


ARM_FILES = {'GearArm_R_Driven_Front': 'DriveTrain Parts/GearArm_R_Driven_Front.step', 'GearArm_R_Driven_Back': 'DriveTrain Parts/GearArm_R_Driven_Back.step',
             'GearArm_L_Idler_Front': 'DriveTrain Parts/GearArm_L_Idler_Front.step', 'GearArm_L_Idler_Back': 'DriveTrain Parts/GearArm_L_Idler_Back.step'}


def build_arm(doc, case, which):
    d = DATA['cases'][case]['gear_arms'][which]
    obj = add_feature(doc, 'Shape_%s_%s' % (which, case), read_solid(ARM_FILES[which]))
    sh = obj.Shape
    an = ObjectsFem.makeAnalysis(doc, '%s_%s' % (which, case))
    material(doc, an, 'Al6061_%s_%s' % (which, case), ALU['E'], ALU['nu'], ALU['rho'])
    zlo, zhi = (28.0, 33.0) if 'Front' in which else (13.0, 18.0)
    Ap, Hp = d['A']['point'], d['hub']['point']
    fA = cyl_faces(sh, Ap[0], Ap[1], 2.0, zlo, zhi); fH = cyl_faces(sh, Hp[0], Hp[1], 3.0, zlo, zhi)
    fS = []
    for sx, sy in d['screws']:
        fS += cyl_faces(sh, sx, sy, 1.2, zlo, zhi) + cyl_faces(sh, sx, sy, 2.2, zlo, zhi)
    if not fA or not fH or len(fS) < 4:
        raise RuntimeError('gear-arm faces not found: A %s hub %s screws %s' % (fA, fH, fS))
    rigid_body(doc, an, 'PinA_%s_%s' % (which, case), obj, fA, Ap, d['A']['force'], None, free_r=('x', 'y', 'z'))
    rigid_body(doc, an, 'Hub_%s_%s' % (which, case), obj, fH, Hp, None, None, fix_t=('x', 'y'), free_r=('x', 'y', 'z'))
    fixed(doc, an, 'Screws_%s_%s' % (which, case), obj, fS)
    m = mesh(doc, an, 'Mesh_%s_%s' % (which, case), obj, [(MESH_FINE, [(obj, tuple(fA + fH + fS))])])
    s = solver(doc, an)
    return dict(analysis=an, mesh=m, solver=s, obj=obj, part=which, case=case, reference=d['result'],
                holes=[(Ap[:2], 2.0), (Hp[:2], 3.0)] + [((sx, sy), 2.2) for sx, sy in d['screws']])


# ------------------------------------------------------------------ mesh, solve, report
def group_nodes(fm, names, prefix=None):
    """Nodes of the mesh groups Gmsh made for the named sub-shapes ('Solid2', 'Face17', ...), or of the volume groups
    whose name starts with prefix: no geometric search. Empty if there are no such groups."""
    names, nodes = set(names), set()
    for g in fm.Groups:
        n = fm.getGroupName(g)
        if n in names or (prefix and n.startswith(prefix) and fm.getGroupElementType(g) == 'Volume'):
            for e in fm.getGroupElements(g):
                nodes.update(fm.getElementNodes(e))
    return nodes


def log(text):
    FreeCAD.Console.PrintMessage(text + '\n')


def tag_groups(analysis):
    """Give FreeCAD's CalculiX writer mesh groups to read the elements of each material and the nodes of each support
    and load from; without them it tests mesh nodes against the geometry one by one, which takes many minutes for the
    pad. Newer FreeCAD (1.1 and later) makes a mesh group for every sub-shape ('Solid2', 'Face17', ...): the groups
    named '<material>_elements' (volumes) and '<constraint>_nodes' (nodes) are built from those. FreeCAD 1.0 makes
    only the groups of the mesh-group objects, so there the jaw's '<material>_elements' groups come from Gmsh and the
    supports' nodes are searched as usual (fast). A new mesh drops these groups: run this again after re-meshing
    (RETAG_OPEN_DOCUMENT = True). Returns 'tagged', 'mesh groups' (FreeCAD 1.0) or '' (nothing to tag)."""
    from femtools.femutils import is_of_type
    meshes = [o for o in analysis.Group if o.isDerivedFrom('Fem::FemMeshObject')]
    if not meshes or not meshes[0].FemMesh.VolumeCount:
        return ''
    fm = meshes[0].FemMesh
    groups = {fm.getGroupName(g): g for g in fm.Groups}
    def subs(obj):
        return [s for _, names in obj.References for s in names]
    mats = [o for o in analysis.Group if is_of_type(o, 'Fem::MaterialCommon')]
    if any(s not in groups for m in mats for s in subs(m)) or (len(mats) > 1 and not any(n.startswith('Solid') for n in groups)):
        ok = len(mats) < 2 or all(any(n.startswith(m.Name + '_') and fm.getGroupElementType(g) == 'Volume'
                                      for n, g in groups.items()) for m in mats)
        return 'mesh groups' if ok else ''
    for g, n in [(g, fm.getGroupName(g)) for g in fm.Groups]:
        if n.endswith('_elements') or n.endswith('_nodes'):
            fm.removeGroup(g)                                     # stale or untyped groups of an earlier run
    groups = {fm.getGroupName(g): g for g in fm.Groups}
    if len(mats) > 1:
        plan, taken = [], set()
        for m in mats:
            if m.References:
                els = [e for s in subs(m) for e in fm.getGroupElements(groups[s])]
                taken.update(els); plan.append((m, els))
        rest = [e for e in fm.Volumes if e not in taken]
        plan += [(m, rest) for m in mats if not m.References]
        for m, els in plan:
            g = fm.addGroup(m.Name + '_elements', 'Volume'); fm.addGroupElements(g, sorted(els))
    for o in analysis.Group:
        if o in mats or o in meshes or not getattr(o, 'References', None):
            continue
        if any(s not in groups for s in subs(o)):
            continue                                              # the writer searches these nodes itself
        nodes = set()
        for s in subs(o):
            for e in fm.getGroupElements(groups[s]):
                nodes.update(fm.getElementNodes(e))
        g = fm.addGroup(o.Name + '_nodes', 'Node'); fm.addGroupElements(g, sorted(nodes))
    added = [n for n in (fm.getGroupName(g) for g in fm.Groups) if n.endswith(('_elements', '_nodes'))]
    return 'tagged' if added else ''


def install_fast_lookup():
    """Let FreeCAD's mesh-set code take a referenced face, edge, vertex or solid's nodes from the group Gmsh made for
    it, when the reference belongs to the shape that mesh was made from; otherwise it searches as before. Same nodes,
    seconds instead of many minutes. Stays on for this FreeCAD session (restart FreeCAD to drop it)."""
    from femmesh import meshtools
    if getattr(meshtools, '_gripper_fast_lookup', False):
        return
    original = meshtools.get_femnodes_by_refshape

    def fast(femmesh, ref):
        obj, names = ref[0], tuple(ref[1])
        groups = None
        for m in obj.Document.Objects:
            if m.isDerivedFrom('Fem::FemMeshObject') and getattr(m, 'Shape', None) == obj:
                f = m.FemMesh
                if (f.NodeCount, f.VolumeCount, f.GroupCount) == (femmesh.NodeCount, femmesh.VolumeCount, femmesh.GroupCount):
                    groups = {femmesh.getGroupName(g): g for g in femmesh.Groups}
                    break
        if groups is None or any(n not in groups for n in names):
            return original(femmesh, ref)
        nodes = []
        for n in names:
            g = groups[n]
            if femmesh.getGroupElementType(g) == 'Node':
                nodes += list(femmesh.getGroupElements(g))
            else:
                s = set()
                for e in femmesh.getGroupElements(g):
                    s.update(femmesh.getElementNodes(e))
                nodes += sorted(s)
        return nodes

    meshtools.get_femnodes_by_refshape = fast
    meshtools._gripper_fast_lookup = True
    log('GripperV5d6_FEM: node lookup from Gmsh mesh groups switched on for this FreeCAD session')


def mesh_now(item):
    from femmesh.gmshtools import GmshTools
    t0 = time.time()
    err = GmshTools(item['mesh']).create_mesh()
    if err:
        FreeCAD.Console.PrintWarning('Gmsh: %s\n' % err)
    fm = item['mesh'].FemMesh
    tag = tag_groups(item['analysis'])
    log('%s: mesh %d nodes, %d volumes, groups: %s (%.0f s)' % (item['analysis'].Name, fm.NodeCount, fm.VolumeCount,
                                                                tag or 'none (FreeCAD searches the nodes itself)', time.time() - t0))


def run(item):
    from femtools import ccxtools
    t0 = time.time(); name = item['analysis'].Name
    if not item['mesh'].FemMesh.VolumeCount:
        mesh_now(item)
    fea = ccxtools.FemToolsCcx(item['analysis'], item['solver'])
    fea.update_objects()
    wd = os.path.join(WORK_DIR, name) if WORK_DIR else ''
    if wd:
        os.makedirs(wd, exist_ok=True)
    fea.setup_working_dir(wd) if wd else fea.setup_working_dir()
    fea.setup_ccx()
    msg = fea.check_prerequisites()
    if msg:
        raise RuntimeError('CalculiX prerequisites: ' + msg)
    fea.write_inp_file(); log('%s: input file written (%.0f s)' % (name, time.time() - t0))
    fea.ccx_run(); log('%s: CalculiX finished (%.0f s)' % (name, time.time() - t0))
    fea.load_results()
    res = [o for o in item['analysis'].Group if o.isDerivedFrom('Fem::FemResultObject')]
    if not res or not res[-1].NodeNumbers:
        raise RuntimeError('no CalculiX result for %s: see the .dat/.sta files and the CalculiX output above' % name)
    r = res[-1]; fm = item['mesh'].FemMesh
    idx = {n: k for k, n in enumerate(r.NodeNumbers)}
    vm, s1, dl, dv = list(r.vonMises), list(r.PrincipalMax), list(r.DisplacementLengths), list(r.DisplacementVectors)
    def peak(nodes=None):
        ks = range(len(vm)) if nodes is None else [idx[n] for n in nodes if n in idx]
        return (max(vm[k] for k in ks), max(s1[k] for k in ks), max(dl[k] for k in ks))
    def where(nodes):
        # position of the node with the highest von Mises stress among 'nodes' (x y z, mm)
        n = max((n for n in nodes if n in idx), key=lambda n: vm[idx[n]])
        v = fm.getNodeById(n)
        return '%.1f %.1f %.1f' % (v.x, v.y, v.z)
    out = dict(part=item['part'], case=item['case'], nodes=fm.NodeCount, seconds=time.time() - t0)
    if item['part'] == 'jaw':
        sh = item['obj'].Shape
        jn = group_nodes(fm, ['Solid%d' % (i + 1) for i in item['jaw_ids']]) or group_nodes(fm, [], item['materials'][0] + '_')
        pn = group_nodes(fm, ['Solid%d' % (i + 1) for i in item['pad_ids']]) or group_nodes(fm, [], item['materials'][1] + '_')
        face_nodes = lambda names: group_nodes(fm, names) or set(n for f in names for n in fm.getNodesByFace(sh.Faces[int(f[4:]) - 1]))
        cand = jn - pn
        out['vm'], out['s1'], out['disp'] = peak(cand)
        out['vm_at'] = where(cand)
        # displacement relative to the two pin pockets (their best-fit rigid motion removed), as in the report
        import numpy as np
        pins, jl = sorted(face_nodes(item['pin_faces'])), sorted(jn - pn)
        xyz = lambda nodes: np.array([(v.x, v.y, v.z) for v in (fm.getNodeById(n) for n in nodes)])
        uvw = lambda nodes: np.array([(v.x, v.y, v.z) for v in (dv[idx[n]] for n in nodes)])
        Xp, Up = xyz(pins), uvw(pins); c = Xp.mean(0); d = Xp - c
        M = np.zeros((3 * len(pins), 6)); M[0::3, 0] = M[1::3, 1] = M[2::3, 2] = 1.0
        M[0::3, 4], M[0::3, 5], M[1::3, 5], M[1::3, 3], M[2::3, 3], M[2::3, 4] = d[:, 2], -d[:, 1], d[:, 0], -d[:, 2], d[:, 1], -d[:, 0]
        sol = np.linalg.lstsq(M, Up.reshape(-1), rcond=None)[0]
        Xj = xyz(jl); Urel = uvw(jl) - (sol[:3] + np.cross(sol[3:], Xj - c))
        out['disp'] = float(np.linalg.norm(Urel, axis=1).max())
        # squeeze: how far the strip moves into the pad (+x), relative to the faces where the pad sits on the jaw
        strip = face_nodes(item['strip_faces'])
        seat = jn & pn
        ux = lambda nodes: [dv[idx[n]].x for n in nodes if n in idx]
        out['squeeze'] = sum(ux(strip)) / max(len(strip), 1) - sum(ux(seat)) / max(len(seat), 1)
    else:
        cand = set(r.NodeNumbers)
        out['vm'], out['s1'], out['disp'] = peak()
    # peaks 2 mm or more from every held or loaded hole: the edges of held faces are stress singularities whose peak
    # depends on the mesh; this value does not
    def far(n):
        v = fm.getNodeById(n)
        return all(math.hypot(v.x - cx, v.y - cy) > rad + HOLE_GAP for (cx, cy), rad in item['holes'])
    farn = [n for n in cand if far(n)]
    pf = peak(farn)
    out['vm_far'], out['s1_far'] = pf[0], pf[1]
    ref = item['reference']
    out.update(ref_vm=ref['vm'], ref_s1=ref['s1'], ref_disp=ref['disp'], ref_vm_far=ref.get('vm_far'), ref_s1_far=ref.get('s1_far'))
    edge_txt = ''
    if item['part'] == 'jaw' and DATA.get('jaw_bond_edge'):
        # also BOND_GAP or more from the edges of the glue line between pad and jaw (the report's points along them)
        E = np.array(DATA['jaw_bond_edge']); e2 = (E ** 2).sum(1); P = xyz(farn); dmin = np.empty(len(P))
        for k in range(0, len(P), 5000):
            p = P[k:k + 5000]
            dmin[k:k + 5000] = np.sqrt(np.maximum(((p ** 2).sum(1)[:, None] + e2[None, :] - 2.0 * p @ E.T).min(1), 0.0))
        fe = [n for n, dd in zip(farn, dmin) if dd > BOND_GAP]
        pe = peak(fe)
        out['vm_far_edge'], out['s1_far_edge'] = pe[0], pe[1]
        out['vm_far_edge_at'] = where(fe)
        out.update(ref_vm_far_edge=ref.get('vm_far_edge'), ref_s1_far_edge=ref.get('s1_far_edge'))
        edge_txt = ' | also %g mm or more from the bond\'s edges: FreeCAD %5.2f / %5.2f, report %5.2f / %5.2f MPa' % (
            BOND_GAP, pe[0], pe[1], ref.get('vm_far_edge', float('nan')), ref.get('s1_far_edge', float('nan')))
    if 'squeeze' in out:
        out['ref_squeeze'] = item['strip']['squeeze_mm']
    line = ('%-24s %-19s %7d nodes %4.0f s | peak von Mises / max principal: FreeCAD %5.2f / %5.2f, report %5.2f / %5.2f MPa'
            ' | %g mm or more from the holes: FreeCAD %5.2f / %5.2f, report %5.2f / %5.2f MPa | displacement: FreeCAD %.4f, report %.4f mm') % (
        item['part'], item['case'], out['nodes'], out['seconds'], out['vm'], out['s1'], ref['vm'], ref['s1'],
        HOLE_GAP, out['vm_far'], out['s1_far'], ref.get('vm_far', float('nan')), ref.get('s1_far', float('nan')), out['disp'], ref['disp'])
    line += edge_txt
    if 'squeeze' in out:
        line += ' | pad squeeze %.3f mm (report, %s: %.3f mm)' % (out['squeeze'], item['strip'].get('squeeze_model', '2D section, plane strain'), item['strip']['squeeze_mm'])
    log(line)
    return out


def main():
    doc = FreeCAD.newDocument('GripperV5d6_FEM')
    items = []
    for case in CASES:
        if 'jaw' in PARTS:
            items.append(build_jaw(doc, case))
        if 'links' in PARTS:
            items += [build_link(doc, case, w) for w in ('Link_R_Front', 'Link_R_Back')]
        if 'gear_arms' in PARTS:
            items += [build_arm(doc, case, w) for w in ARM_FILES]
    doc.recompute()
    log('GripperV5d6_FEM: %d analyses built (%s, TPU %s)' % (len(items), ', '.join(CASES), PAD_GRADE))
    if MESH_NOW or RUN:
        for it in items:
            mesh_now(it)
    results = [run(it) for it in items] if RUN else []
    if RESULTS_CSV and results:
        keys = ['part', 'case', 'nodes', 'seconds', 'vm', 'ref_vm', 's1', 'ref_s1', 'vm_far', 'ref_vm_far', 's1_far', 'ref_s1_far',
                'vm_far_edge', 'ref_vm_far_edge', 's1_far_edge', 'ref_s1_far_edge', 'disp', 'ref_disp', 'squeeze', 'ref_squeeze',
                'vm_at', 'vm_far_edge_at']
        with open(RESULTS_CSV, 'w') as f:
            f.write(','.join(keys) + '\n')
            for r in results:
                f.write(','.join(('%.4g' % r[k]) if isinstance(r.get(k), float) else str(r.get(k, '')) for k in keys) + '\n')
    if SAVE_AS:
        doc.saveAs(SAVE_AS)
    return doc, items, results


def retag_open_document():
    doc = FreeCAD.ActiveDocument
    for an in [o for o in doc.Objects if o.isDerivedFrom('Fem::FemAnalysis')]:
        log('%s: groups: %s' % (an.Name, tag_groups(an) or 'none (mesh it first)'))


if __name__ in ('__main__', 'GripperV5d6_FEM'):
    if FAST_LOOKUP:
        install_fast_lookup()
    retag_open_document() if RETAG_OPEN_DOCUMENT else main()
