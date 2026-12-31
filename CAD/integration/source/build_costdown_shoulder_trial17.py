"""Candidate 23HS32-4004S shoulder: vendor A1214 shaft extremes, registered spacer, revised round entry."""
import sys,pathlib,itertools
S=(pathlib.Path(sys.argv[1])/'build_shoulder_registered_spacer_trial05.py').read_text(encoding='utf-8-sig')
exec(S.split('# 3.2mm adapter')[0])
off=3.2
spacer=box(-28.7,-off,-28.7,57.4,off,57.4)
# Seat pilot relief 38.20 nominal, 2.15 deep; registered 38.00 front male.
spacer=cut(spacer,cyl(0,-off-.1,0,19.10,2.25));spacer=cut(spacer,cyl(0,-off-.1,0,6.6,off+2))
male=cut(cyl(0,0,0,19.00,1.5),cyl(0,-.1,0,6.6,1.7));spacer=fuse(spacer,male)
for ii in [-1,1]:
 for jj in [-1,1]:spacer=cut(spacer,cyl(ii*23.57,-off-.1,jj*23.57,2.65,off+.2))
# Conservative max body width/length, clearance holes only in front mounting flange.
body=box(-28.7,-83-off,-28.7,57.4,83,57.4)
for ii in [-1,1]:
 for jj in [-1,1]:body=cut(body,cyl(ii*23.57,-off-5.1,jj*23.57,2.50,5.2))
pilot=cyl(0,-off,0,19.05,1.6)
def shaft(d,across,L,flatlen):
 flat=across-d/2
 s=cyl(0,-off+1.6,0,d/2,L-1.6)
 # A1214 D cut at distal end, clock to actual positive-z flat.
 return cut(s,box(-6,L-flatlen-off,flat,12,flatlen+.1,6-flat))
snom=shaft(8,7.5,21,15)
# Round lead from shaft's proximal cylindrical region, then D flat clearance. 
oldhub=getsolid(260,25)
drillRound=cyl(0,-.1,0,4.075,4.4).Moved(loc)
drillD=common(cyl(0,4.25,0,4.075,14.75),box(-6,4.2,-6,12,14.85,9.65)).Moved(loc)
hub=cut(cut(oldhub,drillRound),drillD)
# Reuse prior source-grounded fit evaluator.
evalcode=S[S.index('def intervol'):S.index('nd=TDocStd_Document')]
wire=box(-10,-83-off,-38.7,20,10,10)
service=box(-12,-85-off,-53.7,24,14,15)
parts={'23HS32-4004S 82mm body max envelope':body.Moved(loc),'38.1mm motor pilot':pilot.Moved(loc),'nominal 8mm motor D shaft':snom.Moved(loc),'rear side lead reserve':wire.Moved(loc),'lead service reserve':service.Moved(loc),'3.2 mm registered spacer':spacer.Moved(loc),'revised input coupler round lead and D relief':hub}
exec(evalcode)
corners=[]
for d,across,L,fl in itertools.product([7.988,8.0],[7.4,7.6],[20,22],[14.7,15.3]):
 s=shaft(d,across,L,fl).Moved(loc);corners.append({'shaftDia':d,'acrossD':across,'projection':L,'Dlength':fl,'valid':BRepCheck_Analyzer(s).IsValid(),'hubOverlapMm3':intervol(s,hub),'spacerOverlapMm3':intervol(s,spacer.Moved(loc))})
print('corner checks',len(corners),'peak hub overlap',max(c['hubOverlapMm3'] for c in corners),flush=True)
nd=TDocStd_Document(Ext('MDTV-XCAF'));t=XCAFDoc_DocumentTool.ShapeTool_s(nd.Main());root=t.NewShape();setnm(root,'Low-cost shoulder candidate Trial17')
for n,s in parts.items():
 lab=t.AddShape(s,False,False);setnm(lab,n);ins=t.AddComponent(root,lab,TopLoc_Location());setnm(ins,n)
t.UpdateAssemblies();w=STEPCAFControl_Writer();w.SetNameMode(True);assert w.Transfer(nd,STEPControl_AsIs);out=dir/'6DOF_CostDown_Shoulder_Trial17.step';assert w.Write(str(out))==IFSelect_RetDone
met={'vendorDrawing':'23HS32-4004S A1214','motorBodyNominalMm':82,'offsetMm':off,'shaftInsertionRangeMm':[16.8,18.8],'existingBoreDepthMm':19.4,'minimumNominalEndClearanceMm':.6,'femalePilotDiameterMm':38.2,'malePilotDiameterMm':38.0,'couplerRoundEntryDepthMm':4.3,'couplerDFlatMm':3.65,'candidateReports':report,'candidatePairIntersections':pair,'toleranceCorners':corners,'note':'Candidate packaging geometry at static neutral; actual shaft load, machining tolerance, clamp retention and torque capacity remain unqualified. No purchase.'}
(dir/'6DOF_CostDown_Shoulder_Trial17.fit.json').write_text(json.dumps(met,indent=2));print('WROTE',out,flush=True)

