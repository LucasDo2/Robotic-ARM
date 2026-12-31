"""Original named-bearing audit; exact overlap and bounding position, not a quantity-removal instruction."""
import sys,pathlib,json,itertools
exec((pathlib.Path(sys.argv[1])/'build_actuator_envelope_trial01.py').read_text(encoding='utf-8-sig').split('# Original CAD motor:')[0])
rows=[]
for i,(p,l,s) in enumerate(allleaves):
 if 'Bearing' not in p[-1]:continue
 w=s.Moved(l);rows.append((i,p[-1],w,bbox(w),volume(w)))
hits=[];tests=0
for (i,n,s,b,v),(j,m,q,c,u) in itertools.combinations(rows,2):
 if not broad(b,c):continue
 tests+=1
 op=BRepAlgoAPI_Common(s,q);op.Build();x=op.Shape()
 if not op.IsDone():hits.append({'leaves':[i,j],'names':[n,m],'booleanFailed':True});continue
 a=0 if x.IsNull() else abs(volume(x))
 if a>.02:hits.append({'leaves':[i,j],'names':[n,m],'commonMm3':a,'fractionSmaller':a/min(abs(v),abs(u))})
report={'source':source.name,'namedBearingCount':len(rows),'broadCandidates':tests,'positiveOverlaps':hits,'note':'Exact volume intersection; overlap is an inconsistency to investigate rather than proof that a purchasable item can be removed.'}
(dir/'Original_Bearing_Duplicate_Audit.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2),flush=True)

