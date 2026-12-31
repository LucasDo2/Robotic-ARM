"""Render actual assembled STEP geometry to a CAD portfolio image (no synthetic physical render)."""
import sys,pathlib
src=(pathlib.Path(sys.argv[1])/'build_integrated_prototype_Trial15.py').read_text(encoding='utf-8-sig');exec(src.split('original=read')[0])
import numpy as np,vtk
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRep import BRep_Tool
from OCP.TopAbs import TopAbs_FACE,TopAbs_REVERSED
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
file=D/'Robotic_ARM_B1_Integrated_Prototype_Trial15.step';arr=read(file)
def category(path):
 n=' '.join(path).lower()
 if any(k in n for k in ['pedestal top support','pedestal bottom','enclosure side','enclosure panel','front removable panel']):return 'Cabinet'
 if 'pcb' in n or 'board substrate' in n:return 'PCB'
 if any(k in n for k in ['header','jst','controller reserve','interface module','field-input','distribution terminal','safety relay','logic converter']):return 'Electronics'
 if 'motor' in n or 'nema' in path[-1].lower():return 'Motors'
 if any(k in n for k in ['gear','pulley','bearing','screw','washer','adapter','shaft','coupler','retention']):return 'Hardware'
 if 'wheel' in n or 'roller' in n:return 'Rollers'
 return 'Structure'
colors={'Cabinet':(.34,.44,.55),'PCB':(.10,.48,.33),'Electronics':(.14,.38,.62),'Motors':(.09,.25,.46),'Hardware':(.72,.75,.78),'Rollers':(.17,.20,.25),'Structure':(.23,.28,.34)}
geom={};skips=[];N=0
for i,(path,loc,s) in enumerate(arr):
 try:
  BRepMesh_IncrementalMesh(s,.6,False,.45,True).Perform()
  cat=category(path);xyz,tris=geom.setdefault(cat,([],[]))
  e=TopExp_Explorer(s,TopAbs_FACE);fcount=0
  while e.More():
   face=TopoDS.Face(e.Current());e.Next();fl=TopLoc_Location();t=BRep_Tool.Triangulation_s(face,fl)
   if t is None or t.NbTriangles()==0:continue
   begin=len(xyz);ft=fl.Transformation();wt=loc.Transformation()
   for j in range(1,t.NbNodes()+1):
    p=t.Node(j).Transformed(ft).Transformed(wt);xyz.append((p.X(),p.Y(),p.Z()))
   rev=face.Orientation()==TopAbs_REVERSED
   for j in range(1,t.NbTriangles()+1):
    tri=t.Triangle(j);a,b,c=[begin+tri.Value(k)-1 for k in (1,2,3)]
    tris.append((a,c,b) if rev else (a,b,c))
   fcount+=1
  if not fcount:skips.append('/'.join(path))
  N+=1
 except Exception as ex:skips.append('/'.join(path)+': '+str(ex))
 if i%100==0:print('Meshed',i+1,'/',len(arr),flush=True)
ren=vtk.vtkRenderer();ren.SetBackground(.95,.97,1);ren.SetBackground2(.70,.78,.88);ren.GradientBackgroundOn()
rw=vtk.vtkRenderWindow();rw.SetOffScreenRendering(1);rw.SetSize(1500,1000);rw.AddRenderer(ren);rw.SetMultiSamples(8)
actors={}
for cat,(xyz,tris) in geom.items():
 if not tris:continue
 pts=vtk.vtkPoints();pts.SetData(numpy_to_vtk(np.asarray(xyz,dtype=np.float32),deep=True))
 cells=vtk.vtkCellArray();cells.SetData(numpy_to_vtkIdTypeArray(np.arange(0,3*(len(tris)+1),3,dtype=np.int64),deep=True),numpy_to_vtkIdTypeArray(np.array(tris,dtype=np.int64).ravel(),deep=True))
 data=vtk.vtkPolyData();data.SetPoints(pts);data.SetPolys(cells)
 normals=vtk.vtkPolyDataNormals();normals.SetInputData(data);normals.ConsistencyOn();normals.SplittingOff();normals.Update()
 mapper=vtk.vtkPolyDataMapper();mapper.SetInputConnection(normals.GetOutputPort());actor=vtk.vtkActor();actor.SetMapper(mapper)
 actor.GetProperty().SetColor(*colors[cat]);actor.GetProperty().SetAmbient(.25);actor.GetProperty().SetDiffuse(.8);actor.GetProperty().SetSpecular(.25);actor.GetProperty().SetSpecularPower(25);ren.AddActor(actor);actors[cat]=actor
# Cabinet semitransparent for electronics visibility; original mechanical geometry actual.
actors['Cabinet'].GetProperty().SetOpacity(.30)
camera=ren.GetActiveCamera();camera.SetFocalPoint(-90,-10,175);camera.SetPosition(770,-1060,705);camera.SetViewUp(0,0,1);camera.ParallelProjectionOn();camera.SetParallelScale(370)
ren.ResetCameraClippingRange()
rw.Render();out=D/'Robotic_ARM_B1_Integrated_Trial15_cover.png';base=vtk.vtkWindowToImageFilter();base.SetInput(rw);base.Update();writer=vtk.vtkPNGWriter();writer.SetFileName(str(out));writer.SetInputConnection(base.GetOutputPort());writer.Write()
(D/'Robotic_ARM_B1_Integrated_Trial15_render.json').write_text(json.dumps({'source':file.name,'renderedLeaves':N,'totalLeaves':len(arr),'skipped':skips,'triangles':sum(len(z[1]) for z in geom.values()),'note':'Original and candidate CAD geometry, translucent cabinet visualization; not a physical test image.'},indent=2))
print('WROTE',out,out.stat().st_size,'rendered',N,'skips',len(skips),flush=True)


