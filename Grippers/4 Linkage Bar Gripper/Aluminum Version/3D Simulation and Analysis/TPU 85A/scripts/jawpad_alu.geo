// Aluminium Version: Jaw_R (aluminium 6061-T6) + TPU_Pad_Dome_R (wrap-around TPU pad, 13 mm tall), closed pose, gripper frame:
// one conforming tetra mesh with a shared interface (the pad taken as glued to the jaw).
// Fine where the containers touch the pad (skin and the ribs behind it), coarser in the rest of the pad and the jaw.
SetFactory("OpenCASCADE");
DefineConstant[ PIN = 0.8, PADSIZE = 1.1, FINE = 0.6, SKIN = 0.45, JAWMAX = 2.5, OUT = "jawpad_alu.msh" ];   // pad sizes coarser than the PETG mesh: the pad is 1.9 x larger
Geometry.OCCFixDegenerated = 0; Geometry.OCCFixSmallEdges = 0; Geometry.OCCFixSmallFaces = 0;   // the automatic fixes break the shared faces of the wrap-around pad
Geometry.ToleranceBoolean = 0.001;
v1() = ShapeFromFile("jaw.brep");
v2() = ShapeFromFile("pad_cut.brep");
f() = BooleanFragments{ Volume{v1()}; Delete; }{ Volume{v2()}; Delete; };
Printf("fragments: %g volumes", #f());
Mesh.MeshSizeExtendFromBoundary = 0; Mesh.MeshSizeFromPoints = 0; Mesh.MeshSizeFromCurvature = 0;
// joint pockets A and C
Field[1] = Box; Field[1].VIn = PIN; Field[1].VOut = JAWMAX; Field[1].XMin = 35.0; Field[1].XMax = 49.2; Field[1].YMin = -43.7; Field[1].YMax = -29.3; Field[1].ZMin = 17; Field[1].ZMax = 29; Field[1].Thickness = 2.5;
Field[2] = Box; Field[2].VIn = PIN; Field[2].VOut = JAWMAX; Field[2].XMin = 20.0; Field[2].XMax = 32.8; Field[2].YMin = -75.2; Field[2].YMax = -62.4; Field[2].ZMin = 17; Field[2].ZMax = 29; Field[2].Thickness = 2.5;
// the pad and the jaw around it
Field[3] = Box; Field[3].VIn = PADSIZE; Field[3].VOut = JAWMAX; Field[3].XMin = -0.5; Field[3].XMax = 29.5; Field[3].YMin = -153.0; Field[3].YMax = -88.5; Field[3].ZMin = 16; Field[3].ZMax = 30; Field[3].Thickness = 3.0;
// contact zones: round containers near the pad centre, the square bottle's corner at the palm end (skin and ribs)
Field[4] = Box; Field[4].VIn = FINE; Field[4].VOut = JAWMAX; Field[4].XMin = -0.5; Field[4].XMax = 10.0; Field[4].YMin = -134.0; Field[4].YMax = -113.0; Field[4].ZMin = 16; Field[4].ZMax = 30; Field[4].Thickness = 2.0;
Field[5] = Box; Field[5].VIn = FINE; Field[5].VOut = JAWMAX; Field[5].XMin = -0.5; Field[5].XMax = 13.0; Field[5].YMin = -101.0; Field[5].YMax = -88.5; Field[5].ZMin = 16; Field[5].ZMax = 30; Field[5].Thickness = 2.0;
Field[6] = Box; Field[6].VIn = SKIN; Field[6].VOut = JAWMAX; Field[6].XMin = -0.5; Field[6].XMax = 1.7; Field[6].YMin = -133.0; Field[6].YMax = -114.0; Field[6].ZMin = 16; Field[6].ZMax = 30; Field[6].Thickness = 1.0;
Field[7] = Box; Field[7].VIn = SKIN; Field[7].VOut = JAWMAX; Field[7].XMin = -0.5; Field[7].XMax = 1.7; Field[7].YMin = -100.5; Field[7].YMax = -88.5; Field[7].ZMin = 16; Field[7].ZMax = 30; Field[7].Thickness = 1.0;
// the pad sizes apply in the pad (volume 2) and on its surfaces; the jaw grades out from the interface
ps() = Boundary{ Volume{2}; };
For k In {3:7}
  Field[10 + k] = Restrict; Field[10 + k].InField = k; Field[10 + k].VolumesList = {2}; Field[10 + k].SurfacesList = {ps()};
EndFor
Field[8] = Min; Field[8].FieldsList = {1, 2, 13, 14, 15, 16, 17};
Background Field = 8;
Mesh.CharacteristicLengthMax = JAWMAX; Mesh.CharacteristicLengthMin = 0.25;
Mesh.Algorithm = 6; Mesh.Algorithm3D = 1; Mesh.Optimize = 1; Mesh.ElementOrder = 1;
Mesh.SaveAll = 0;
Physical Volume("all", 1) = Volume{:};
Mesh 3;
Mesh.MshFileVersion = 4.1;
Save Str(OUT);
