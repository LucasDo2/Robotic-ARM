import sys,pathlib
# Import only the setup and source geometry definitions from Trial04.
src=(pathlib.Path(sys.argv[1])/'build_shoulder_integrated_envelope_trial04.py').read_text(encoding='utf-8-sig')
exec(src.split('# Candidate vendor dimensional proxy')[0])
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut,BRepAlgoAPI_Common,BRepAlgoAPI_Fuse
from OCP.gp import gp_Ax2,gp_Dir,gp_Vec
def getsolid(i,j):
 path,lc,s=allleaves[i];ex=TopExp_Explorer(s.Moved(lc),TopAbs_SOLID)
 for _ in range(j-1):ex.Next()
 from OCP.TopoDS import TopoDS
 return TopoDS.Solid(ex.Current())
# 3.2mm adapter: female rear recess Ø38.2, annular male front pilot Ø38.1, center aperture Ø13.2.
# Move the original 21mm motor shaft away to achieve 17.8mm insertion, clearing original 19.4mm deep bore.
offset=3.2
spacer=box(-28.6,-offset,-28.6,57.2,offset,57.2)
spacer=cut(spacer,cyl(0,-offset-.1,0,19.10,2.25))
spacer=cut(spacer,cyl(0,-offset-.1,0,6.60,offset+2))
male=cut(cyl(0,0,0,19.05,1.5),cyl(0,-.1,0,6.60,1.7))
spacer=fuse(spacer,male)
for ii in [-1,1]:
 for jj in [-1,1]:spacer=cut(spacer,cyl(ii*23.57,-offset-.1,jj*23.57,2.65,offset+.2))
body=box(-28.6,-96-offset,-28.6,57.2,96,57.2)
for ii in [-1,1]:
 for jj in [-1,1]:body=cut(body,cyl(ii*23.57,-96-offset-.2,jj*23.57,2.65,96.4))
pilot=cyl(0,-offset,0,19.05,2.0)
shaft=common(cyl(0,2-offset,0,4.0,19),box(-6,1.9-offset,-6,12,19.2,9.5))
plug=box(-14,-116-offset,-11,28,20,22)
oldhub=getsolid(260,25)
# Existing hole has positive-z flat at 3.475mm: increase clearance to 3.6mm only along 18mm coupling zone.
drill=common(cyl(0,-.1,0,4.075,18.4),box(-6,-.2,-6,12,18.7,9.6)).Moved(loc)
hub=cut(oldhub,drill)
parts={'iCL57-23 shoulder integrated body envelope':body.Moved(loc),'38.1 mm rear pilot proxy':pilot.Moved(loc),'8 mm D-shaft projection clocked to input flat':shaft.Moved(loc),'Shoulder connector and unplug reserve':plug.Moved(loc),'NEMA23 registered 3.2mm shoulder spacer':spacer.Moved(loc),'Revised shoulder input coupler clearance Trial05':hub}
def intervol(a,b):
 z=common(a,b);return 0 if z.IsNull() else abs(volume(z))
# Only compare candidate interfaces plus actual retained geometry; original motor and original hub replaced.
obs=[]
for i,(path,lc,sh) in enumerate(allleaves):
 ex=TopExp_Explorer(sh.Moved(lc),TopAbs_SOLID);j=0
 while ex.More():
  q=TopoDS.Solid(ex.Current());j+=1;ex.Next()
  if (i,j) in ((260,2),(260,25)):continue
  obs.append((i,j,path,q,bbox(q)))
report=[]
for n,s in parts.items():
 hits=[];bb=bbox(s)
 for i,j,path,q,qb in obs:
  if not broad(bb,qb):continue
  try:
   v=intervol(s,q)
   if v>.02:hits.append({'leaf':i,'solid':j,'path':path,'overlapMm3':v})
  except Exception as ex:hits.append({'leaf':i,'solid':j,'path':path,'error':str(ex)})
 report.append({'name':n,'hits':hits,'valid':BRepCheck_Analyzer(s).IsValid()});print(n,len(hits),hits[:6],flush=True)
pair=[]
for i,(n,a) in enumerate(parts.items()):
 for m,b in list(parts.items())[i+1:]:
  if broad(bbox(a),bbox(b)):pair.append({'a':n,'b':m,'mm3':intervol(a,b)})
print('candidate pairs',pair,flush=True)
nd=TDocStd_Document(Ext('MDTV-XCAF'));t=XCAFDoc_DocumentTool.ShapeTool_s(nd.Main());root=t.NewShape();setnm(root,'Shoulder motor and registered spacer Trial05')
for n,s in parts.items():
 lab=t.AddShape(s,False,False);setnm(lab,n);ins=t.AddComponent(root,lab,TopLoc_Location());setnm(ins,n)
t.UpdateAssemblies();w=STEPCAFControl_Writer();w.SetNameMode(True);assert w.Transfer(nd,STEPControl_AsIs);out=dir/'6DOF_Shoulder_Registered_Spacer_Trial05.step';assert w.Write(str(out))==IFSelect_RetDone
met={'offsetMm':offset,'shaftInsertionMm':21-offset,'existingBoreDepthMm':19.4,'nominalEndClearanceMm':19.4-(21-offset),'femalePilotDiameterMm':38.2,'malePilotDiameterMm':38.1,'couplerReliefFlatMm':3.6,'candidateReports':report,'candidatePairIntersections':pair,'note':'Corrects inherited original motor/coupler overlap, no physical strength tolerance or load rating. Actual vendor pilot and shaft dimensions/bolt route need qualification.'}
(dir/'6DOF_Shoulder_Registered_Spacer_Trial05.fit.json').write_text(json.dumps(met,indent=2));print('WROTE',out,flush=True)
