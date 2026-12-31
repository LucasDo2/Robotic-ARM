import sys,pathlib,json,math
import numpy as np
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString as Ext
from OCP.TDataStd import TDataStd_Name
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
from OCP.TopLoc import TopLoc_Location
from OCP.gp import gp_Pnt,gp_Dir,gp_Ax2,gp_Circ
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge,BRepBuilderAPI_MakeWire,BRepBuilderAPI_MakeFace
from OCP.BRepOffsetAPI import BRepOffsetAPI_MakePipe
from OCP.GC import GC_MakeArcOfCircle
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox,BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
D=pathlib.Path(sys.argv[1]);data=json.loads((D/'6DOF_Wire_Harness_Trial12.routes.json').read_text())
inventory=json.loads((D/'Robotic_ARM_B1_Integrated_Prototype_Trial08.xde_inventory.json').read_text())
labels=[];boxes=[]
for l in inventory['leaves']:
 b=l['worldBoundsMm']
 if b and np.all(np.isfinite(b)):labels.append(l['path'][-1]);boxes.append(b)
boxes=np.asarray(boxes);lower=boxes[:,:3];upper=boxes[:,3:]
def vec(v):return np.asarray(v,float)
def pn(v):return gp_Pnt(*list(map(float,v)))
def dv(v):return gp_Dir(*list(map(float,v)))
def hitseg(a,b,r):
 v=b-a;low=lower-r-1;hi=upper+r+1;inside=np.ones(len(low),dtype=bool);enter=np.zeros(len(low));leave=np.ones(len(low))
 for k in range(3):
  if abs(v[k])<1e-10:inside&=(a[k]>=low[:,k])&(a[k]<=hi[:,k])
  else:
   t1=(low[:,k]-a[k])/v[k];t2=(hi[:,k]-a[k])/v[k];enter=np.maximum(enter,np.minimum(t1,t2));leave=np.minimum(leave,np.maximum(t1,t2))
 return np.flatnonzero(inside&(enter<=leave))
def setname(l,n):TDataStd_Name.Set_s(l,Ext(n))
def tube(route,desired=30.):
 pts=[vec(x) for x in route['waypointsMm']];rad=route['diameterMm']/2
 # Remove short grid artifacts only where direct connector-to-next segment does not introduce an additional obstacle.
 changed=True
 while changed and len(pts)>2:
  changed=False
  for i in range(1,len(pts)-1):
   a,b,c=pts[i-1:i+2]
   if min(np.linalg.norm(b-a),np.linalg.norm(c-b))<18:
    h0=set(hitseg(a,b,rad))|set(hitseg(b,c,rad));h1=set(hitseg(a,c,rad))
    if h1.issubset(h0):
     del pts[i];changed=True;break
 corners={};minR=[]
 for i in range(1,len(pts)-1):
  a,b,c=pts[i-1:i+2];u=b-a;v=c-b;du=np.linalg.norm(u);dv2=np.linalg.norm(v);u/=du;v/=dv2
  cos=np.clip(np.dot(u,v),-1,1);theta=math.acos(cos)
  if theta<.025:continue
  if theta>math.pi-.025:continue
  R=min(desired,.42*min(du,dv2)/math.tan(theta/2))
  n=(v-cos*u)/math.sin(theta);distance=R*math.tan(theta/2)
  p1=b-u*distance;p2=b+v*distance;center=p1+n*R
  mid=center+(-n*math.cos(theta/2)+u*math.sin(theta/2))*R
  sample=[center+(-n*math.cos(t)+u*math.sin(t))*R for t in np.linspace(0,theta,max(6,int(R*theta/1.5)+1))]
  corners[i]=(p1,p2,mid,sample,R,theta);minR.append(R)
 wire=BRepBuilderAPI_MakeWire();last=pts[0];segments=[];length=0.
 for i in range(1,len(pts)-1):
  if i in corners:
   a,b,mid,samples,R,theta=corners[i]
   if np.linalg.norm(a-last)>.001:wire.Add(BRepBuilderAPI_MakeEdge(pn(last),pn(a)).Edge());segments.append((last,a));length+=np.linalg.norm(a-last)
   wire.Add(BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(pn(a),pn(mid),pn(b)).Value()).Edge())
   for p0,p1 in zip(samples,samples[1:]):segments.append((p0,p1))
   length+=R*theta;last=b
  else:
   if np.linalg.norm(pts[i]-last)>.001:wire.Add(BRepBuilderAPI_MakeEdge(pn(last),pn(pts[i])).Edge());segments.append((last,pts[i]));length+=np.linalg.norm(pts[i]-last)
   last=pts[i]
 if np.linalg.norm(pts[-1]-last)>.001:wire.Add(BRepBuilderAPI_MakeEdge(pn(last),pn(pts[-1])).Edge());segments.append((last,pts[-1]));length+=np.linalg.norm(pts[-1]-last)
 tangent=segments[0][1]-segments[0][0]
 profile=BRepBuilderAPI_MakeFace(BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(pn(pts[0]),dv(tangent)),rad)).Edge()).Wire()).Face()
 shape=BRepOffsetAPI_MakePipe(wire.Wire(),profile).Shape()
 allhits=set()
 for a,b in segments:allhits|=set(hitseg(a,b,rad))
 return shape,{'name':route['name'],'lengthMm':float(length),'minFilletRadiusMm':min(minR) if minR else None,'geometryValid':BRepCheck_Analyzer(shape).IsValid(),'neutralAabbHits':[labels[i] for i in sorted(allhits)],'internalRoute':('internal' in route['name']),'originalLeadTerminalStatus':route.get('terminalStatus')}
nd=TDocStd_Document(Ext('MDTV-XCAF'));t=XCAFDoc_DocumentTool.ShapeTool_s(nd.Main());root=t.NewShape();setname(root,'6DOF arm routed harness and gland panel Trial13')
parts={};reports=[]
for r in data['routes']:
 if 'error' in r:reports.append(r);continue
 try:
  sh,report=tube(r);parts[r['name']]=sh;reports.append(report);print(report['name'],'valid',report['geometryValid'],'length',round(report['lengthMm'],1),'R',report['minFilletRadiusMm'],'hits',len(report['neutralAabbHits']),flush=True)
 except Exception as ex:reports.append({'name':r['name'],'error':str(ex)});print('FAILED',r['name'],str(ex),flush=True)
# The cabinet front panel needs a larger service opening for all seven distinct harness sleeves.
def box(x,y,z,dx,dy,dz):return BRepPrimAPI_MakeBox(gp_Pnt(x,y,z),dx,dy,dz).Shape()
def cy(x,y,z,rr,h):return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(0,1,0)),rr,h).Shape()
def cut(x,y):return BRepAlgoAPI_Cut(x,y).Shape()
panel=cut(box(-122,-115,-107,254,3,101),box(15,-116,-55,110,5,30))
insert=box(10,-117,-60,120,5,40)
for x in [25,40,55,70,85,100,115]:
 insert=cut(insert,cy(x,-117.1,-40,5,5.2))
 parts[f'Sleeve port x{x} grommet packaging proxy']=cut(cy(x,-119,-40,6.25,8),cy(x,-119.1,-40,4.25,8.2))
for x in (15,125):
 for z in (-57,-23):
  panel=cut(panel,cy(x,-116,z,2.2,5));insert=cut(insert,cy(x,-118,z,2.2,7))
parts['Replacement front removable panel with multi-harness gland opening']=panel
parts['Seven-harness removable gland insert, 4 M4 holes']=insert
for n,s in parts.items():
 l=t.AddShape(s,False,False);setname(l,n);i=t.AddComponent(root,l,TopLoc_Location());setname(i,n)
t.UpdateAssemblies();wr=STEPCAFControl_Writer();wr.SetNameMode(True);assert wr.Transfer(nd,STEPControl_AsIs);out=D/'6DOF_Wire_Harness_Trial13.step';assert wr.Write(str(out))==IFSelect_RetDone
(D/'6DOF_Wire_Harness_Trial13.fit.json').write_text(json.dumps({'reports':reports,'partCount':len(parts),'note':'Candidate 8mm external jacketed sleeve routes and smaller internal branches; each conductor termination is in wiring CSV. Rounded geometric path, actual vendor bend radius, clamping/strain relief, inter-harness overlap, and full joint motion pending. Gland panel slot allows 7 separate entries; grommets are not proof of strain relief.'},indent=2))
print('WROTE',str(out),flush=True)


