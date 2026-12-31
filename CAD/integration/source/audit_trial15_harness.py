import pathlib,sys,json,math
D=pathlib.Path(sys.argv[1])
exec((D/'build_integrated_prototype_trial08.py').read_text(encoding='utf-8-sig').split("original=read(")[0])
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepCheck import BRepCheck_Analyzer
rows=[]
allparts=read(D/'Robotic_ARM_B1_Integrated_Prototype_Trial15.step')
for path,loc,shape in allparts:
 s=shape.Moved(loc); rows.append((path[-1],path,s,bnds(s)))
def broad(a,b):return all(min(a[i+3],b[i+3])-max(a[i],b[i])>1e-5 for i in range(3))
def iswire(n,p):return 'Candidate routed harness' in '/'.join(p) and ('sleeve' in n.lower() and 'grommet' not in n.lower() or 'internal' in n.lower())
results=[]
for i,(name,path,shape,b) in enumerate(rows):
 if not iswire(name,path):continue
 hits=[];tested=0
 for j,(n,pa,s,bb) in enumerate(rows):
  if i==j or not broad(b,bb):continue
  if iswire(n,pa) and j<i:continue
  tested+=1
  try:
   op=BRepAlgoAPI_Common(shape,s); op.Build(); c=op.Shape()
   if not op.IsDone():hits.append({'other':n,'status':'boolean_failed'})
   elif not c.IsNull():
    v=vol(c)
    if v>0.01:hits.append({'other':n,'volumeMm3':v,'otherIsCable':iswire(n,pa)})
  except Exception as e:hits.append({'other':n,'error':str(e)})
 result={'name':name,'valid':BRepCheck_Analyzer(shape).IsValid(),'candidates':tested,'positiveVolumeIntersections':hits}
 results.append(result);print(name,'tested',tested,'hits',len(hits),flush=True)
(D/'Trial15_harness_exact_neutral_audit.json').write_text(json.dumps({'results':results,'note':'Exact BREP common on broadphase candidates, junctions not automatically waived. Static neutral only; functional terminal interfaces and dynamic motion review pending.'},indent=2));print('DONE',len(results),flush=True)

