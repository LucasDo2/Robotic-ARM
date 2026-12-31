"""Cost-down trial: open-loop 17HE15-1504S dimensional envelopes, original mounting faces and pulley centers retained."""
import sys,pathlib,math
exec((pathlib.Path(sys.argv[1])/'build_actuator_envelope_trial01.py').read_text(encoding='utf-8-sig').split('# Original CAD motor:')[0])
from OCP.gp import gp_Ax1,gp_Ax2,gp_Dir,gp_Vec
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut,BRepAlgoAPI_Fuse
def box(x,y,z,dx,dy,dz):return BRepPrimAPI_MakeBox(gp_Pnt(x,y,z),dx,dy,dz).Shape()
def cy(x,y,z,r,h):return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(0,1,0)),r,h).Shape()
def cut(x,y):return BRepAlgoAPI_Cut(x,y).Shape()
def fuse(x,y):return BRepAlgoAPI_Fuse(x,y).Shape()
def rot(s,deg):
 tr=gp_Trsf();tr.SetRotation(gp_Ax1(gp_Pnt(0,0,0),gp_Dir(0,1,0)),math.radians(deg));return s.Moved(TopLoc_Location(tr))
body=box(-21.15,-1,-21.15,42.3,38,42.3)
for x in [-15.5,15.5]:
 for z in [-15.5,15.5]:
  body=cut(body,cy(x,32.9,z,1.25,4.2))
pilot=cy(0,37,0,11,2)
shaft=cy(0,39,0,2.5,21.5)
shaft=cut(shaft,box(-3,40.5,-3,6,20.2,1))
# Manufacturer front-view connector is on a body side, rear 10 mm band. Add service reserve independently.
rawport=box(-8,-1,-27.65,16,10,6.5)
rawservice=box(-10,-3,-37.65,20,14,10)
obs=[]
for j,(p,loc,s) in enumerate(allleaves):
 e=TopExp_Explorer(s.Moved(loc),TopAbs_SOLID);k=0
 while e.More():
  b=TopoDS.Solid(e.Current());k+=1;e.Next();obs.append((j,k,p,b,bbox(b)))
def audit(shape,loc,exclude):
 world=shape.Moved(loc);bb=bbox(world);hits=[];tested=0
 for j,k,p,b,bnd in obs:
  if j==exclude or not broad(bb,bnd):continue
  tested+=1
  try:
   op=BRepAlgoAPI_Common(world,b);op.Build();c=op.Shape()
   if not op.IsDone():hits.append({'leaf':j,'solid':k,'path':p,'error':'boolean failed'})
   elif not c.IsNull():
    v=abs(volume(c))
    if v>.02:hits.append({'leaf':j,'solid':k,'path':p,'mm3':v})
  except Exception as ex:hits.append({'leaf':j,'solid':k,'path':p,'error':str(ex)})
 return {'tested':tested,'hits':hits,'valid':BRepCheck_Analyzer(world).IsValid()}
nd=TDocStd_Document(Ext('MDTV-XCAF'));t=XCAFDoc_DocumentTool.ShapeTool_s(nd.Main());root=t.NewShape();setnm(root,'Trial16 low-cost NEMA17 motor packaging candidate')
reports=[]
def add(n,s,loc):
 l=t.AddShape(s,False,False);setnm(l,n);i=t.AddComponent(root,l,loc);setnm(i,n)
for axis,(idx,(path,loc,old)) in enumerate(motors,1):
 base=audit(old,loc,idx);basehits={(x['leaf'],x['solid']):x.get('mm3',0) for x in base['hits']}
 partchecks={n:audit(s,loc,idx) for n,s in [('body',body),('pilot',pilot),('shaft',shaft)]}
 for n,r in partchecks.items():
  for h in r['hits']:h['baselineOverlapMm3']=basehits.get((h['leaf'],h['solid']),0)
 options=[]
 for angle in [0,90,180,270]:
  q=rot(rawport,angle);r=rot(rawservice,angle)
  qa=audit(q,loc,idx);ra=audit(r,loc,idx)
  options.append({'angle':angle,'port':qa,'service':ra})
 best=min(options,key=lambda o:(len(o['port']['hits'])+len(o['service']['hits']),sum(x.get('mm3',1e6) for k in ['port','service'] for x in o[k]['hits'])))
 for n,s in [('body',body),('pilot',pilot),('D-shaft',shaft),('connector reserve',rot(rawport,best['angle'])),('unplug reserve',rot(rawservice,best['angle']))]:add(f'Original motor occurrence {idx} {n}',s,loc)
 reports.append({'axisCandidate':axis,'originalLeaf':idx,'baseline':base,'partChecks':partchecks,'connectorOptions':options,'bestClockDeg':best['angle']})
 print(idx,'body/pilot/shaft hits',[len(r['hits']) for r in partchecks.values()],'best port angle',best['angle'],'port',len(best['port']['hits']),'service',len(best['service']['hits']),flush=True)
t.UpdateAssemblies();w=STEPCAFControl_Writer();w.SetNameMode(True);assert w.Transfer(nd,STEPControl_AsIs);out=dir/'6DOF_CostDown_NEMA17_Trial16.step';assert w.Write(str(out))==IFSelect_RetDone
report={'source':source.name,'candidate':'17HE15-1504S','bodyLengthMm':38,'bodyMaxWidthMm':42.3,'pilotDiaMm':22,'pilotHeightMm':2,'shaftDiaMm':5,'projectionMm':23.5,'connectorSideAndRearBandMm':[16,6.5,10],'reports':reports,'note':'Conservative rectangular body and connector reserves from supplier drawing A0491, original motor mounting plane preserved. Shaft tolerances/loads and pin mapping remain gates. Position feedback and full dynamic joint checks are not included. Candidate motor only, no purchase or build approval.'}
(dir/'6DOF_CostDown_NEMA17_Trial16.fit.json').write_text(json.dumps(report,indent=2))
print('WROTE',out,flush=True)

