"""Trial20: correct wrist shaft exterior geometry against actual gear bore clocks and rounded bearings."""
import sys,pathlib,json,math,itertools
d=pathlib.Path(sys.argv[1]);S=(d/'build_costdown_couplings_trial19.py').read_text(encoding='utf-8-sig');exec(S.split('for idx,(p,lc,old) in motors:')[0])
aud=json.loads((d/'Trial19_wrist_mating_surface_audit.json').read_text())
def gearclock(mi,gi):
 rr=next(x for x in aud if x['motorLeaf']==mi and x['obstacleLeaf']==gi)
 fs=[x for x in rr['faces'] if 'normal'in x and abs(x['normal'][1])<.001 and x['normal'][0]>.8 and math.hypot(x['center'][0],x['center'][2])<7.]
 f=max(fs,key=lambda x:x['normal'][0]);return math.degrees(math.atan2(-f['normal'][2],f['normal'][0])),abs(f['normal'][0]*f['center'][0]+f['normal'][2]*f['center'][2])
def cliphex(s,clock,af,y0,y1):
 q=s
 # Trim flats relative to six measured gear-bore normals with nominal across-flat 12.60mm.
 for i in range(6):
  tool=rot(box(af/2,y0,-20,20,y1-y0,40),clock+60*i)
  q=cut(q,tool)
 return q
def sp_variant(rad,sw,pad,sites):
 shape=cy(0,face,0,rad,off)
 for x,z in sites:
  shape=fuse(shape,cy(x,face,z,pad,off))
  # spokes to pads; local positive-x direction, rotate to diagonal
  ang=math.degrees(math.atan2(-z,x))
  shape=fuse(shape,rot(box(rad-1,face,-sw/2,math.hypot(x,z)-rad+1,off,sw),ang))
 # registered features retained from Trial19 via intersection with existing spacer body
 return common_shape(shape,sp)
def common_shape(a,b):
 op=BRepAlgoAPI_Common(a,b);op.Build();assert op.IsDone();return op.Shape()
W={103:(393,85,19),288:(393,50,84)}
reps=[]
for idx,(p,lc,old) in motors:
 if idx not in W:continue
 i,k,g=W[idx];key=(i,k);h=body_instance(i,k).Moved(lc.Inverted());bb=bbox(h);gclock,gapothem=gearclock(idx,g);print(idx,'gear clock',gclock,'gear apothem',gapothem,flush=True)
 # Preserve complete source shape and rotate to actual tooth/hub clock. Turn corners to O13.70 vs O13.75 bearing bore.
 hrot=rot(h,gclock);hround=common_shape(hrot,cy(0,bb[1]-.1,0,6.85,bb[4]-bb[1]+.2))
 hrough=cliphex(hround,gclock,12.60,bb[1]-.1,bb[4]+.1)
 opts=[]
 for clock in [0,90,180,270]:
  hn=cut(cut(hrough,round_relief),rot(drel,clock));cs=[]
  for dia,across,L,fl in itertools.product([4.988,5.0],[4.4,4.6],[23.,24.],[19.8,20.2]):
   sh=dshaft(dia,across,L,fl,clock);cs.append({'dia':dia,'across':across,'projection':L,'Dlength':fl,'hubMm3':commonvol(sh,hn),'spacerMm3':commonvol(sh,sp)})
  opts.append((max(c['hubMm3']+c['spacerMm3'] for c in cs),volume(hrough)-volume(hn),clock,hn,cs))
 mh,loss,clock,hn,corners=min(opts,key=lambda x:(x[0]>.02,x[1],x[0]))
 spopts=[]
 sites=[(-15.5,-15.5),(-15.5,15.5),(15.5,-15.5),(15.5,15.5)]
 # Preserve male ring by fusing after clipping the peripheral spacer material.
 for rad in [13.,14.5]:
  for sw in [4.,6.]:
   for subset in [sites,[x for x in sites if x !=(15.5,-15.5)]]:
    candidate=sp_variant(rad,sw,3.75,subset);candidate=fuse(candidate,male)
    hits=audit_except(candidate,lc,idx,key)
    spopts.append({'rad':rad,'spokeW':sw,'sites':subset,'valid':BRepCheck_Analyzer(candidate).IsValid(),'hits':hits,'shape':candidate})
 can=min(spopts,key=lambda x:(bool(x['hits']),len(x['hits']),sum(h.get('mm3',1e6) for h in x['hits']),-len(x['sites']),not x['valid']))
 chosen=can['shape'] if idx==103 else sp
 parts={'body':translated(body,off),'pilot':translated(pilot,off),'shaft':dshaft(5,4.5,23.5,20,clock),'registered spacer':chosen,'rounded clocked shaft coupling':hn}
 checks={n:{'valid':BRepCheck_Analyzer(s).IsValid(),'retainedHits':audit_except(s,lc,idx,key)} for n,s in parts.items()}
 pair=[]
 for (n,a),(m,b) in itertools.combinations(parts.items(),2):
  if broad(bbox(a),bbox(b)):
   v=commonvol(a,b)
   if v>.02:pair.append({'pair':[n,m],'mm3':v})
 for n,s in parts.items():add(f'Wrist {idx} {n}',s,lc)
 reps.append({'motorLeaf':idx,'gearLeaf':g,'gearClockDeg':gclock,'actualGearApothemMm':gapothem,'shaftAfMm':12.6,'shaftCornerDiaMm':13.70,'cornerTestMaxMm3':mh,'couplerOriginalVolumeMm3':volume(h),'couplerFinalVolumeMm3':volume(hn),'removalPercent':100*(volume(h)-volume(hn))/volume(h),'DshaftClock':clock,'checks':checks,'pairHits':pair,'spacerBest':{k:v for k,v in can.items() if k!='shape'},'spacerOptions':[{k:v for k,v in x.items() if k!='shape'} for x in spopts]})
 print(idx,'cornerMax',mh,'removed%',round(100*(volume(h)-volume(hn))/volume(h),3),'retained hits',[(n,len(c['retainedHits'])) for n,c in checks.items()],'pairs',pair,'spacer sites',len(can['sites']),flush=True)
t.UpdateAssemblies();w=STEPCAFControl_Writer();w.SetNameMode(True);assert w.Transfer(nd,STEPControl_AsIs);out=d/'6DOF_CostDown_Wrist_Trial20.step';assert w.Write(str(out))==IFSelect_RetDone
(d/'6DOF_CostDown_Wrist_Trial20.fit.json').write_text(json.dumps({'reports':reps,'note':'Static exact geometric candidate, clocked original shaft and 13.70mm round corners with 12.60mm AF. Axial endplay, retention, support, fatigue, backlash and dynamic motion not qualified; a 3-site spacer is not a qualified mounting design.'},indent=2))
print('WROTE',out,flush=True)

