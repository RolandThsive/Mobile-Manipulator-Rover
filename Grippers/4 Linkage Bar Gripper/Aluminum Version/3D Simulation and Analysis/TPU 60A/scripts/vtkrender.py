"""Offscreen VTK renders of CadQuery shapes and triangle meshes (EGL), for the step-by-step pictures."""
import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray

def tri_polydata(P, F):
    pts = vtk.vtkPoints(); pts.SetData(numpy_to_vtk(np.ascontiguousarray(P, dtype=np.float64), deep=True))
    F = np.asarray(F, dtype=np.int64); cells = np.hstack([np.full((len(F), 1), 3, dtype=np.int64), F]).ravel()
    ca = vtk.vtkCellArray(); ca.SetCells(len(F), numpy_to_vtkIdTypeArray(cells, deep=True))
    pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(ca)
    return pd

def shape_polydata(shape, tol=0.03, ang=0.15, feature_angle=35.0):
    vs, tris = shape.tessellate(tol, ang)
    P = np.array([[v.x, v.y, v.z] for v in vs]); F = np.array(tris)
    pd = tri_polydata(P, F)
    nf = vtk.vtkPolyDataNormals(); nf.SetInputData(pd); nf.SetFeatureAngle(feature_angle); nf.SplittingOn(); nf.ConsistencyOn()
    nf.AutoOrientNormalsOff(); nf.Update()
    return nf.GetOutput()

def render(items, path, size=(900, 900), azimuth=35.0, elevation=22.0, zoom=1.0, focus=None, view_up=(0, 0, 1),
           parallel=False, background=(1, 1, 1), view_angle=18.0, clip=None, anchors=None):
    """items: list of (polydata, rgba). Writes a PNG. focus: (cx, cy, cz, radius) to frame a detail.
    anchors: 3D points whose pixel positions (x right, y down, in the PNG) are returned with the path."""
    rw = vtk.vtkRenderWindow(); rw.SetOffScreenRendering(1); rw.SetSize(*size); rw.SetAlphaBitPlanes(1); rw.SetMultiSamples(0)
    ren = vtk.vtkRenderer(); rw.AddRenderer(ren); ren.SetBackground(*background)
    ren.SetUseDepthPeeling(1); ren.SetMaximumNumberOfPeels(8); ren.SetOcclusionRatio(0.0)
    for pd, rgba in items:
        mp = vtk.vtkPolyDataMapper(); mp.SetInputData(pd); mp.ScalarVisibilityOff()
        a = vtk.vtkActor(); a.SetMapper(mp); pr = a.GetProperty()
        pr.SetColor(*rgba[:3]); pr.SetOpacity(rgba[3] if len(rgba) > 3 else 1.0)
        pr.SetInterpolationToPhong(); pr.SetAmbient(0.18); pr.SetDiffuse(0.78); pr.SetSpecular(0.35); pr.SetSpecularPower(40)
        ren.AddActor(a)
    kit = vtk.vtkLightKit(); kit.SetKeyLightIntensity(0.85); kit.AddLightsToRenderer(ren)
    cam = ren.GetActiveCamera(); cam.SetViewUp(*view_up); cam.SetViewAngle(view_angle)
    ren.ResetCamera()
    if focus is not None:
        cx, cy, cz, r = focus
        cam.SetFocalPoint(cx, cy, cz)
        d = r / np.tan(np.radians(view_angle / 2))
        cam.SetPosition(cx + d, cy, cz)
    else:
        b = ren.ComputeVisiblePropBounds(); c = [(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2]
        r = 0.5 * np.linalg.norm([b[1] - b[0], b[3] - b[2], b[5] - b[4]])
        cam.SetFocalPoint(*c); d = r / np.tan(np.radians(view_angle / 2)); cam.SetPosition(c[0] + d, c[1], c[2])
    cam.SetViewUp(*view_up); cam.Azimuth(azimuth); cam.Elevation(elevation); cam.OrthogonalizeViewUp()
    if parallel:
        cam.ParallelProjectionOn()
    cam.Zoom(zoom); ren.ResetCameraClippingRange()
    rw.Render()
    pix = []
    for p in (anchors or []):
        ren.SetWorldPoint(float(p[0]), float(p[1]), float(p[2]), 1.0); ren.WorldToDisplay()
        dx, dy, _ = ren.GetDisplayPoint(); pix.append((dx, size[1] - dy))
    w2i = vtk.vtkWindowToImageFilter(); w2i.SetInput(rw); w2i.SetInputBufferTypeToRGB(); w2i.ReadFrontBufferOff(); w2i.Update()
    wr = vtk.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(w2i.GetOutputPort()); wr.Write()
    rw.Finalize()
    return (path, pix) if anchors is not None else path

def halfcut(shape, normal=(0, -1, 0)):
    """Cut a shape in half with the plane through the z axis (keeps the side the normal points away from)."""
    import cadquery as cq
    bb = shape.BoundingBox(); s = 2 * max(bb.xlen, bb.ylen, bb.zlen) + 10
    n = np.array(normal, float)
    blk = cq.Workplane('XY').box(s, s, s).translate(tuple(n * s / 2 + np.array([0, 0, (bb.zmin + bb.zmax) / 2]))).val()
    return shape.cut(blk)
