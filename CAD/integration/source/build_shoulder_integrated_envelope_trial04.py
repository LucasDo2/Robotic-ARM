import sys,pathlib
exec(open(pathlib.Path(sys.argv[1])/'build_actuator_envelope_trial01.py',encoding='utf-8-sig').read().split('# Original CAD motor:')[0])
from OCP.gp import gp_Ax2,gp_Dir,gp_Vec
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut,BRepAlgoAPI_Common,BRepAlgoAPI_Fuse
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopoDS import TopoDS
import math
# Measured original shoulder datum (NEMA24-labelled cycloid has NEMA23 pattern).
mount=[0,-129.331308354,114.3];angle=math.atan2(-.282,.959);cx=math.cos(angle);sx=math.sin(angle)
# local x -> world (cos,0,sin); local y axial positive toward gear; local z -> (-sin,0,cos).
tr=gp_Trsf();tr.SetValues(cx,0,-sx,mount[0],0,1,0,mount[1],sx,0,cx,mount[2]);loc=TopLoc_Location(tr)
def box(x,y,z,dx,dy,dz):return BRepPrimAPI_MakeBox(gp_Pnt(x,y,z),dx,dy,dz).Shape()
def cyl(x,y,z,r,L,d=gp_Dir(0,1,0)):return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),d),r,L).Shape()
def cut(a,b):return BRepAlgoAPI_Cut(a,b).Shape()
def common(a,b):return BRepAlgoAPI_Common(a,b).Shape()
def fuse(a,b):return BRepAlgoAPI_Fuse(a,b).Shape()
# Candidate vendor dimensional proxy, not manufacturer-exact interior. 96mm body, 57.2 square.
body=box(-28.6,-96,-28.6,57.2,96,57.2)
for sx2 in [-1,1]:
 for sz2 in [-1,1]:body=cut(body,cyl(sx2*23.57,-96.2,sz2*23.57,2.65,96.4))
pilot=cyl(0,0,0,19.05,2.0)
shaft=common(cyl(0,2,0,4.0,19),box(-6,1.9,-3.5,12,19.2,10))
plug=box(-14,-116,-11,28,20,22)
parts={'iCL57-23 shoulder integrated body envelope':body.Moved(loc),'38.1 mm pilot proxy':pilot.Moved(loc),'8 mm D-shaft projection proxy':shaft.Moved(loc),'Shoulder connector and unplug reserve':plug.Moved(loc)}
obs=[]
for i,(path,location,sh) in enumerate(allleaves):
 e=TopExp_Explorer(sh.Moved(location),TopAbs_SOLID);j=0
 while e.More():
  q=TopoDS.Solid(e.Current());j+=1;e.Next()
  if (i,j)==(260,2):continue
  obs.append((i,j,path,q,bbox(q)))
result=[]
for n,s in parts.items():
 bb=bbox(s);hits=[]
 for i,j,path,q,b in obs:
  if not broad(bb,b):continue
  try:
   z=common(s,q);v=0 if z.IsNull() else abs(volume(z))
   if v>.02:hits.append({'leaf':i,'solid':j,'path':path,'overlapMm3':v})
  except Exception as ex:hits.append({'leaf':i,'solid':j,'path':path,'error':str(ex)})
 result.append({'name':n,'bounds':bb,'valid':BRepCheck_Analyzer(s).IsValid(),'hits':hits})
 print(n,'hits',len(hits),hits[:8],flush=True)
newdoc=TDocStd_Document(Ext('MDTV-XCAF'));t=XCAFDoc_DocumentTool.ShapeTool_s(newdoc.Main());rt=t.NewShape();setnm(rt,'Shoulder integrated NEMA23 candidate Trial04')
for n,s in parts.items():
 lab=t.AddShape(s,False,False);setnm(lab,n);ins=t.AddComponent(rt,lab,TopLoc_Location());setnm(ins,n)
t.UpdateAssemblies();w=STEPCAFControl_Writer();w.SetNameMode(True);assert w.Transfer(newdoc,STEPControl_AsIs);out=dir/'6DOF_Shoulder_iCL57_23_Envelope_Trial04.step';assert w.Write(str(out))==IFSelect_RetDone
(dir/'6DOF_Shoulder_iCL57_23_Envelope_Trial04.fit.json').write_text(json.dumps({'mountCenterMm':mount,'patternMm':47.14,'bodyLengthMm':96,'shaftDiameterMm':8,'shaftProjectionMm':21,'originalRearExtentMm':127.7,'sourceReplacedLeafSolid':[260,2],'results':result,'note':'Candidate geometry from datasheet plus measured face; pilot projection and connector reserve are packaging approximations; verify actual motor CAD/shaft flat and running torque. Neutral only.'},indent=2))
print('WROTE',out,flush=True)
