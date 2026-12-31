"""Trial02: move the base 15T input pulley and 42mm smart motor outward; retain original central 30T pulley and original geometry otherwise. Based on measured plate datum Z=29.21, old motor X=67.691."""
import sys,pathlib
exec(open(pathlib.Path(sys.argv[1])/'build_actuator_envelope_trial01.py',encoding='utf-8-sig').read().split('# Original CAD motor:')[0])
from OCP.gp import gp_Ax2,gp_Dir,gp_Vec
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder,BRepPrimAPI_MakePrism
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut,BRepAlgoAPI_Fuse
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge,BRepBuilderAPI_MakeWire,BRepBuilderAPI_MakeFace
from OCP.GC import GC_MakeArcOfCircle
import math
R=30*5/(2*math.pi);r=15*5/(2*math.pi);d=R-r
def beltlen(C):return 2*math.sqrt(C*C-d*d)+math.pi*(R+r)+2*d*math.asin(d/C)
lo,hi=50.,140.
for _ in range(70):
 mid=(lo+hi)/2
 if beltlen(mid)<300:lo=mid
 else:hi=mid
C=(lo+hi)/2;delta=C-67.691
# Source original body and belt dimensions from the measured actual arm.
def getsolid(li,si):
 path,loc,sh=allleaves[li];e=TopExp_Explorer(sh.Moved(loc),TopAbs_SOLID);k=1
 while e.More() and k<si:e.Next();k+=1
 return TopoDS.Solid(e.Current())
base=getsolid(393,74);oldbelt=getsolid(393,78)
def box(x,y,z,dx,dy,dz):return BRepPrimAPI_MakeBox(gp_Pnt(x,y,z),dx,dy,dz).Shape()
def cyl(x,y,z,r,h):return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(0,0,1)),r,h).Shape()
def cut(x,y):return BRepAlgoAPI_Cut(x,y).Shape()
def fuse(x,y):return BRepAlgoAPI_Fuse(x,y).Shape()
# Open original motor-end wall only in belt passage; retain roof and lower bridge.
newbase=cut(base,box(85.5,-20,4,5,40,18))
# Join roof extension to original and enclose the longer belt. Roof thickness matches measured original 3.81 mm.
end=C+25.4
for ext in [box(83,-25.4,25.4,end-83,50.8,3.81),box(89,-25.4,0,end-89,3.81,25.4),box(89,21.59,0,end-89,3.81,25.4),box(end-3.81,-25.4,0,3.81,50.8,25.4)]:
 newbase=fuse(newbase,ext)
# Cut new NEMA17 pilot and four M3 clearance holes; mounting plane retained.
newbase=cut(newbase,cyl(C,0,25.2,11.125,4.2))
for sx in [-1,1]:
 for sy in [-1,1]:newbase=cut(newbase,cyl(C+sx*15.5,sy*15.5,25.2,1.7,4.2))
# Exact pitch tangent path: smooth manufacturing-envelope belt, no modeled tooth profile.
def filled(rr,ss):
 nx=(rr-ss)/C;ny=math.sqrt(1-nx*nx);z=8.2
 A=gp_Pnt(rr*nx,rr*ny,z);B=gp_Pnt(C+ss*nx,ss*ny,z);D=gp_Pnt(C+ss*nx,-ss*ny,z);E=gp_Pnt(rr*nx,-rr*ny,z)
 w=BRepBuilderAPI_MakeWire()
 for edge in [BRepBuilderAPI_MakeEdge(A,B).Edge(),BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(B,gp_Pnt(C+ss,0,z),D).Value()).Edge(),BRepBuilderAPI_MakeEdge(D,E).Edge(),BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(E,gp_Pnt(-rr,0,z),A).Value()).Edge()]:w.Add(edge)
 return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(w.Wire()).Face(),gp_Vec(0,0,9)).Shape()
belt=cut(filled(R+1.5,r+1.5),filled(R-1.5,r-1.5))
mv=gp_Trsf();mv.SetTranslation(gp_Vec(delta,0,0));moveloc=TopLoc_Location(mv)
origmotor=allleaves[13][2].Moved(allleaves[13][1]).Moved(moveloc)
origpulley=allleaves[54][2].Moved(allleaves[54][1]).Moved(moveloc)
shaftloc=moveloc.Multiplied(allleaves[13][1])
rear=box(-21,-35.31,-21,42,35.31,42).Moved(shaftloc)
connector=box(-12,-55.31,-10,24,20,20).Moved(shaftloc)
newparts={'Replacement base enclosure, offset 300 mm belt':newbase,'HTD 5M 60T 9mm belt envelope':belt,'Relocated 15T motor pulley':origpulley,'Relocated existing motor shaft and housing proxy':origmotor,'Integrated motor rear packaging envelope':rear,'Motor connector and unplug keep-out':connector}
for sx in [-1,1]:
 for sy in [-1,1]:
  k=f'{sx:+d},{sy:+d}';xx=C+15.5*sx;yy=15.5*sy
  newparts['M3 flat washer '+k]=cut(cyl(xx,yy,24.9,3.5,.5),cyl(xx,yy,24.8,1.6,.7))
  newparts['M3x8 socket head screw '+k]=fuse(cyl(xx,yy,21.9,2.75,3),cyl(xx,yy,24.9,1.5,8))
print('CENTER',C,'old',67.691,'delta',delta,'pitch length',beltlen(C),'old pitch length',beltlen(67.691),flush=True)
outdoc=TDocStd_Document(Ext('MDTV-XCAF'));t=XCAFDoc_DocumentTool.ShapeTool_s(outdoc.Main());rt=t.NewShape();setnm(rt,'Base integrated motor relocation Trial02')
rep=[]
# Screen new motor envelope and connector versus every retained source solid, including source base except replaced solid.
for nm2 in ['Integrated motor rear packaging envelope','Motor connector and unplug keep-out','Replacement base enclosure, offset 300 mm belt','HTD 5M 60T 9mm belt envelope']:
 sh=newparts[nm2];b=bbox(sh);hits=[]
 for i,(path,loc,orig) in enumerate(allleaves):
  if i in (13,54):continue
  e=TopExp_Explorer(orig.Moved(loc),TopAbs_SOLID);k=0
  while e.More():
   q=TopoDS.Solid(e.Current());k+=1;e.Next()
   if (i,k) in ((393,74),(393,78)):continue
   if not broad(b,bbox(q)):continue
   try:
    h=BRepAlgoAPI_Common(sh,q).Shape();v=volume(h) if not h.IsNull() else 0
    if v>0.1:hits.append({'leaf':i,'solid':k,'path':path,'volumeMm3':v})
   except Exception as ex:hits.append({'leaf':i,'solid':k,'path':path,'error':str(ex)})
 print(nm2,'hits',len(hits),hits[:8],flush=True)
 rep.append({'name':nm2,'hits':hits,'valid':BRepCheck_Analyzer(sh).IsValid()})
for nm2,sh in newparts.items():
 lab=t.AddShape(sh,False,False);setnm(lab,nm2);inst=t.AddComponent(rt,lab,TopLoc_Location());setnm(inst,nm2)
t.UpdateAssemblies();w=STEPCAFControl_Writer();w.SetNameMode(True);assert w.Transfer(outdoc,STEPControl_AsIs);out=dir/'6DOF_Base_Integrated_Actuator_Trial02.step';assert w.Write(str(out))==IFSelect_RetDone
report={'centerMm':C,'originalCenterMm':67.691,'shiftMm':delta,'pitchLengthMm':beltlen(C),'originalPitchLengthMm':beltlen(67.691),'mountFaceZMm':29.21,'roofThicknessMm':3.81,'newPartCount':len(newparts),'partValid':{n:BRepCheck_Analyzer(s).IsValid() for n,s in newparts.items()},'reports':rep,'note':'Provisional relocation, exact neutral geometry screen; belt tooth engagement, base structural and combined joint motion verification pending; actual vendor motor CAD unresolved.'}
(dir/'6DOF_Base_Integrated_Actuator_Trial02.fit.json').write_text(json.dumps(report,indent=2));print('WROTE',out,flush=True)

