"""Trial21: re-clock three original hex spacers and step unsupported motor interface pads to true mounting datum."""
import sys,pathlib,json,itertools
d=pathlib.Path(sys.argv[1]);S=(d/'build_costdown_couplings_trial19.py').read_text(encoding='utf-8-sig');exec(S.split('for idx,(p,lc,old) in motors:')[0])
# Reopen actual Trial20 digital source.
r=STEPCAFControl_Reader();doc2=TDocStd_Document(Ext('MDTV-XCAF'));assert r.ReadFile(str(d/'6DOF_CostDown_Wrist_Trial20.step'))==IFSelect_RetDone and r.Transfer(doc2)
t2=XCAFDoc_DocumentTool.ShapeTool_s(doc2.Main());rs=Sequence_TDF_Label();t2.GetFreeShapes(rs)
raw=list(leaves(rs.Value(1),TopLoc_Location(),[]))
parts={}
for p,lc,s in raw:
 n=p[-1];w=s.Moved(lc)
 if n=='Wrist 103 registered spacer':
  inv=allleaves[103][1].Inverted();m=w.Moved(inv)
  # Three supported source plate pad planes lie at local y36.725, not y37.000.
  for x,z in [(15.5,15.5),(-15.5,-15.5),(-15.5,15.5)]:m=cut(m,box(x-5,36.725,z-5,10,0.40,10))
  w=m.Moved(allleaves[103][1]);n='Wrist 103 stepped registered spacer (3 actual seat planes)'
 parts[n]=w
# Three original round-exterior hex bore spacers with O19.05 exterior, 12.7635mm AF bore, 1.27 thickness.
for mi,si,ang in [(103,73,-24.024964878979493),(288,9,-14.030889505286167),(288,63,-14.030889505286167)]:
 lc=allleaves[mi][1];w=body_instance(393,si);parts[f'Wrist {mi} existing spacer {si} re-clock {ang:.4f}deg']=rot(w.Moved(lc.Inverted()),ang).Moved(lc)
exclude={(393,85),(393,50),(393,73),(393,9),(393,63)}
reports=[]
for n,s in parts.items():
 hit=[];bb=bbox(s)
 for j,k,p,b,bnd in obs:
  if j in (103,288) or (j,k) in exclude or not broad(bb,bnd):continue
  try:
   v=commonvol(s,b)
   if v>.02:hit.append({'leaf':j,'solid':k,'name':p[-1],'mm3':v})
  except Exception as ex:hit.append({'leaf':j,'solid':k,'error':str(ex)})
 reports.append({'name':n,'valid':BRepCheck_Analyzer(s).IsValid(),'retainedHits':hit})
 print(n,'retained',len(hit),hit[:4],flush=True)
pair=[]
for (n,a),(m,b) in itertools.combinations(parts.items(),2):
 if not broad(bbox(a),bbox(b)):continue
 v=commonvol(a,b)
 if v>.02:pair.append({'pair':[n,m],'mm3':v})
print('pair hits',pair,flush=True)
nd=TDocStd_Document(Ext('MDTV-XCAF'));t=XCAFDoc_DocumentTool.ShapeTool_s(nd.Main());root=t.NewShape();setnm(root,'Cost-down wrist corrected mating surfaces Trial21')
for n,s in parts.items():add(n,s,TopLoc_Location())
t.UpdateAssemblies();w=STEPCAFControl_Writer();w.SetNameMode(True);assert w.Transfer(nd,STEPControl_AsIs);out=d/'6DOF_CostDown_Wrist_Trial21.step';assert w.Write(str(out))==IFSelect_RetDone
(d/'6DOF_CostDown_Wrist_Trial21.fit.json').write_text(json.dumps({'reports':reports,'pairHits':pair,'note':'Static exact digital verification only. Three originally round exterior spacers rotated without material removal. Wrist-A stepped nominal pad plane 36.725mm; fourth unsupported screw seat requires independent load/retention engineering. Machining, real dynamic travel and electrical safety not qualified.'},indent=2));print('WROTE',out,flush=True)

