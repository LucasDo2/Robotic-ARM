"""Trial19: registered spacer and minimum D relief at four inherited couplings. Test, do not accept until exact fits and retention validated."""
import sys,pathlib,json,math,itertools
d=pathlib.Path(sys.argv[1]);src=(d/'build_costdown_nema17_trial16.py').read_text(encoding='utf-8-sig');exec(src.split('nd=TDocStd_Document')[0])
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
off=3.2;face=37-off
def translated(s,off):
 tr=gp_Trsf();tr.SetTranslation(gp_Vec(0,-off,0));return s.Moved(TopLoc_Location(tr))
def commonvol(a,b):
 op=BRepAlgoAPI_Common(a,b);op.Build()
 if not op.IsDone():raise RuntimeError('Common failed')
 q=op.Shape();return 0 if q.IsNull() else abs(volume(q))
def body_instance(i,k):
 p,lc,s=allleaves[i];e=TopExp_Explorer(s.Moved(lc),TopAbs_SOLID)
 for _ in range(k-1):e.Next()
 return TopoDS.Solid(e.Current())
def dshaft(dia,across,L,flatlen,clock):
 dep=across-dia/2
 a=cy(0,face+2,0,dia/2,L-2)
 a=cut(a,box(-3,face+L-flatlen,-3,6,flatlen+.1,3-dep))
 return rot(a,clock)
# From shaft drawing A0491: projection 23.5�.5, D length20�.2, diameter5 -0.012, across4.5�.1.
prox_end=face+24-19.8+.1;tip_end=face+24+.15
round_relief=cy(0,face+1.75,0,2.575,prox_end-(face+1.75))
drel=cy(0,prox_end-.05,0,2.575,tip_end-(prox_end-.05))
drel=cut(drel,box(-4,prox_end-.1,-4,8,tip_end-prox_end+.3,4-2.15))
# Registered adapter, actual O22 pilot on motor, male ring slightly undersized for original receiver.
sp=box(-21.15,face,-21.15,42.3,off,42.3)
sp=cut(sp,cy(0,face-.1,0,11.10,2.45))
sp=cut(sp,cy(0,face-.1,0,6.60,off+1.4))
male=cut(cy(0,37,0,10.9,1.1),cy(0,36.9,0,6.6,1.3))
sp=fuse(sp,male)
for x in [-15.5,15.5]:
 for z in [-15.5,15.5]:
  sp=cut(sp,cy(x,face-.1,z,1.7,off+.2))
target={14:(76,1),103:(393,85),288:(393,50),304:(355,1)}
nd=TDocStd_Document(Ext('MDTV-XCAF'));t=XCAFDoc_DocumentTool.ShapeTool_s(nd.Main());root=t.NewShape();setnm(root,'Zero-overlap-seeking cost-down motor interfaces Trial19')
reports=[]
def add(n,s,loc):
 l=t.AddShape(s,False,False);setnm(l,n);i=t.AddComponent(root,l,loc);setnm(i,n)
def audit_except(s,loc,motor,target):
 world=s.Moved(loc);bb=bbox(world);hits=[]
 for j,k,p,b,bnd in obs:
  if j==motor or (j,k)==target or not broad(bb,bnd):continue
  try:
   v=commonvol(world,b)
   if v>.02:hits.append({'leaf':j,'solid':k,'mm3':v,'path':p})
  except Exception as ex:hits.append({'leaf':j,'solid':k,'error':str(ex)})
 return hits
for idx,(p,lc,old) in motors:
 if idx not in target:continue
 key=target[idx];h=body_instance(*key).Moved(lc.Inverted())
 opts=[]
 for clock in [0,90,180,270]:
  hnew=cut(cut(h,round_relief),rot(drel,clock))
  loss=volume(h)-volume(hnew)
  cs=[]
  for dia,across,L,fl in itertools.product([4.988,5.0],[4.4,4.6],[23.0,24.0],[19.8,20.2]):
   sh=dshaft(dia,across,L,fl,clock);cs.append({'dia':dia,'across':across,'projection':L,'Dlength':fl,'hubMm3':commonvol(sh,hnew),'spacerMm3':commonvol(sh,sp)})
  opts.append((max(c['hubMm3']+c['spacerMm3'] for c in cs),loss,clock,hnew,cs))
 best=min(opts,key=lambda o:(o[0]>.02,o[1],o[0]))
 maxhit,loss,clock,hnew,corners=best
 pieces={'body':translated(body,off),'pilot':translated(pilot,off),'shaft':dshaft(5,4.5,23.5,20,clock),'registered spacer':sp,'modified coupling':hnew}
 for n,s in pieces.items():add(f'Leaf{idx} {n}',s,lc)
 shapechecks={n:{'valid':BRepCheck_Analyzer(s).IsValid(),'retainedHits':audit_except(s,lc,idx,key)} for n,s in pieces.items()}
 pairchecks=[]
 for (n,a),(m,b) in itertools.combinations(pieces.items(),2):
  if broad(bbox(a),bbox(b)):
   v=commonvol(a,b)
   if v>.02:pairchecks.append({'pair':[n,m],'mm3':v})
 reports.append({'motorLeaf':idx,'couplingLeafSolid':key,'offsetMm':off,'clock':clock,'couplingOriginalVolumeMm3':volume(h),'couplingMaterialRemovalMm3':loss,'removedPercent':100*loss/volume(h),'corners':corners,'shapeChecks':shapechecks,'candidatePairHits':pairchecks,'clockOptions':[{'clock':x[2],'maxHit':x[0],'removedMm3':x[1]} for x in opts]})
 print(idx,'clock',clock,'volume removed',round(loss,3),'pct',round(100*loss/volume(h),3),'cornerMax',maxhit,'retained',[len(x['retainedHits']) for x in shapechecks.values()],'pair',pairchecks,flush=True)
t.UpdateAssemblies();w=STEPCAFControl_Writer();w.SetNameMode(True);assert w.Transfer(nd,STEPControl_AsIs);out=d/'6DOF_CostDown_Couplings_Trial19.step';assert w.Write(str(out))==IFSelect_RetDone
(d/'6DOF_CostDown_Couplings_Trial19.fit.json').write_text(json.dumps({'source':source.name,'offsetMm':off,'reports':reports,'note':'Static BREP test; inspect spacer and hub collisions; do not waive any positive volume. Original holes, shaft torsional capacity, bolt bearing and physical fit/strength still require checked engineering.'},indent=2));print('WROTE',out,flush=True)

