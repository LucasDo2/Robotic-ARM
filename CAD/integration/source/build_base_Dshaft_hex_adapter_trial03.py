import sys,pathlib
exec(open(pathlib.Path(sys.argv[1])/'build_actuator_envelope_trial01.py',encoding='utf-8-sig').read().split('# Original CAD motor:')[0])
from OCP.gp import gp_Ax2,gp_Dir,gp_Vec
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder,BRepPrimAPI_MakePrism
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut,BRepAlgoAPI_Fuse
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
import math
C=92.98276335959349;shift=C-67.691
tr=gp_Trsf();tr.SetTranslation(gp_Vec(shift,0,0));lc=TopLoc_Location(tr)
pulley=allleaves[54][2].Moved(allleaves[54][1]).Moved(lc)
motor=allleaves[13][2].Moved(allleaves[13][1]).Moved(lc)
def box(x,y,z,dx,dy,dz):return BRepPrimAPI_MakeBox(gp_Pnt(x,y,z),dx,dy,dz).Shape()
def cyl(x,y,z,r,h,d=gp_Dir(0,0,1)):return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),d),r,h).Shape()
def cut(x,y):return BRepAlgoAPI_Cut(x,y).Shape()
def fuse(x,y):return BRepAlgoAPI_Fuse(x,y).Shape()
def common_volume(a,b):
 q=BRepAlgoAPI_Common(a,b).Shape();return 0 if q.IsNull() else abs(volume(q))
# 12.60 mm across flats: 0.10 mm diametral allowance vs catalog 12.7 mm hex.
af=12.60;rr=af/(2*math.cos(math.pi/6))
def hexprism(theta):
 w=BRepBuilderAPI_MakePolygon()
 for i in range(6):
  ang=math.radians(theta+60*i);w.Add(gp_Pnt(C+rr*math.cos(ang),rr*math.sin(ang),4.65))
 w.Close();return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(w.Wire()).Face(),gp_Vec(0,0,14.1)).Shape()
angles=[math.degrees(math.atan2(-.34821069497932633,.9374162959443445))+k for k in (0,30,15,45)]
screen=[]
for a in angles:
 sh=hexprism(a);v=common_volume(sh,pulley);screen.append((a,v));print('hex angle',a,'interference',v,flush=True)
 if v<0.001:break
angle=min(screen,key=lambda z:z[1])[0];hexbody=hexprism(angle)
# Raised collar below the motor shaft flat end, with radial M3 grub screw tap drill.
collar=cyl(C,0,18.75,8.0,4.05)
adapter=fuse(hexbody,collar)
bore=BRepAlgoAPI_Common(cyl(C,0,4.5,2.55,18.5),box(C-5,-1.95,4.4,10,7,19)).Shape()
adapter=cut(adapter,bore);adapter=cut(adapter,cyl(C,-8.1,20.775,1.25,6.25,gp_Dir(0,1,0)))
screw=cyl(C,-8.0,20.775,1.5,6.0,gp_Dir(0,1,0))
results={'candidateBaseCenterMm':C,'outerAFmm':af,'dBoreDiameterMm':5.10,'dFlatAtYmm':-1.95,'originalMotorFlatYmm':-1.9,'adapterMinZMm':4.65,'collarZMm':[18.75,22.8],'hexAngleDeg':angle,'angleScreen':screen,'adapterPulleyOverlapMm3':common_volume(adapter,pulley),'adapterMotorOverlapMm3':common_volume(adapter,motor),'screwMotorOverlapMm3':common_volume(screw,motor),'adapterValid':BRepCheck_Analyzer(adapter).IsValid(),'screwValid':BRepCheck_Analyzer(screw).IsValid(),'note':'D flat is measured original NEMA17 geometry; actual chosen iCL shaft and tolerance require verification. Screw threads intentionally not modeled; no physical torque/load rating.'}
outdoc=TDocStd_Document(Ext('MDTV-XCAF'));t=XCAFDoc_DocumentTool.ShapeTool_s(outdoc.Main());root=t.NewShape();setnm(root,'Base D-shaft to FRC hex pulley adapter Trial03')
for n,sh in [('Custom 5mm D-bore 1/2in hex adapter',adapter),('M3x6 radial set screw envelope',screw)]:
 lab=t.AddShape(sh,False,False);setnm(lab,n);inst=t.AddComponent(root,lab,TopLoc_Location());setnm(inst,n)
t.UpdateAssemblies();w=STEPCAFControl_Writer();w.SetNameMode(True);assert w.Transfer(outdoc,STEPControl_AsIs);out=dir/'6DOF_Base_Dshaft_Hex_Adapter_Trial03.step';assert w.Write(str(out))==IFSelect_RetDone
(dir/'6DOF_Base_Dshaft_Hex_Adapter_Trial03.fit.json').write_text(json.dumps(results,indent=2));print(results,flush=True)
