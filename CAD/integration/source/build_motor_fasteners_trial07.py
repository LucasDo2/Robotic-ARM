import sys,pathlib
src=(pathlib.Path(sys.argv[1])/'build_motor_fasteners_trial06.py').read_text(encoding='utf-8-sig')
exec(src.split('# Native audit indexed')[0])
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.TopAbs import TopAbs_FACE
from OCP.TopoDS import TopoDS
configs=[(14,111,1,4.0,'Upper link'),(103,393,24,3.81,'Wrist A'),(288,393,24,3.81,'Wrist B'),(304,319,1,4.0,'100 to 1 drive')]
plates={(li,si):getsolid(li,si) for _,li,si,_,_ in configs};newparts={};reports=[]
obs=[]
for i,(path,loc,sh) in enumerate(allleaves):
 ex=TopExp_Explorer(sh.Moved(loc),TopAbs_SOLID);j=0
 while ex.More():
  q=TopoDS.Solid(ex.Current());j+=1;ex.Next();obs.append((i,j,path,q,bbox(q)))
for mi,li,si,th,name in configs:
 path,loc,sh=allleaves[mi];key=(li,si);plate=plates[key]
 # Actual mounting-hole surface bounds transformed to motor's local coordinates.
 orig=plates[key].Moved(loc.Inverted());e=TopExp_Explorer(orig,TopAbs_FACE);bores=[]
 while e.More():
  f=TopoDS.Face(e.Current());s=BRepAdaptor_Surface(f);e.Next()
  if s.GetType()!=GeomAbs_Cylinder:continue
  c=s.Cylinder();a=c.Axis().Direction();o=c.Location()
  if abs(a.Y())>.999 and abs(c.Radius()-1.5)<.16:bores.append([o.X(),o.Z(),bbox(f)[1],bbox(f)[4]])
 typical=[b[3] for b in bores if min(abs(b[0]-15.5),abs(b[0]+15.5))<.10 and min(abs(b[1]-15.5),abs(b[1]+15.5))<.10 and 39<b[3]<43]
 nominal=sorted(typical)[len(typical)//2] if typical else 37+th
 for u,v in [(-1,-1),(-1,1),(1,-1),(1,1)]:
  x=u*15.5;z=v*15.5;match=[b for b in bores if abs(b[0]-x)<.1 and abs(b[1]-z)<.1 and 39<b[3]<43]
  outer=max(b[3] for b in match) if match else nominal;label=f'{name} mount {u:+d},{v:+d}'
  best=None
  # Select real hole face; allow a DIN433 small washer only if 80% planar seat exists.
  for rad in (3.5,3.0):
   ring=cut(cyl(x,outer-.22,z,rad,.18),cyl(x,outer-.25,z,1.65,.25)).Moved(loc);support=commonvol(ring,plate)/volume(ring)
   if best is None or support>best[0]:best=(support,rad)
   if support>=.8:break
  support,rad=best;bossAdded=False;candidatePlate=plate
  if support<.8 and not match:
   # A separate integral boss can support a missing hole only when solid connection and clearance are demonstrated.
   boss=cyl(x,37,z,5.5,max(outer-37,3.81)).Moved(loc);joint=commonvol(plate,boss)
   if joint>20:
    bp=fuse(plate,boss)
    if BRepCheck_Analyzer(bp).IsValid():
     # Require zero interference of added boss against all retained other source solids.
     hits0=[]
     for ii,jj,pp,q,qb in obs:
      if ii==mi or (ii,jj)==key or not broad(bbox(boss),qb):continue
      try:
       vol=commonvol(boss,q)
       if vol>.02:hits0.append((ii,jj,vol))
      except Exception as ex:hits0.append((ii,jj,str(ex)))
     if not hits0:
      candidatePlate=bp;bossAdded=True;rad=3.0;ring=cut(cyl(x,outer-.22,z,rad,.18),cyl(x,outer-.25,z,1.65,.25)).Moved(loc);support=commonvol(ring,bp)/volume(ring)
  if support<.8:
   reports.append({'label':label,'motorLeaf':mi,'plate':[li,si],'actualOuterY':outer,'ringSupport':support,'accepted':False,'reason':'No sufficient native seating/support, boss not cleared'})
   print(label,'support fail',round(support,3),'outer',outer,flush=True);continue
  hole=cyl(x,36.8,z,1.65,max(outer-36.8+.25,4.5)).Moved(loc);newplate=cut(candidatePlate,hole)
  washer=cut(cyl(x,outer,z,rad,.5),cyl(x,outer-.1,z,1.6,.7)).Moved(loc)
  screw=fuse(cyl(x,outer+.5,z,2.75,3),cyl(x,outer+.5,z,1.5,8,-1)).Moved(loc)
  hits=[]
  for nn,t in [('washer',washer),('screw',screw)]:
   bb=bbox(t)
   for ii,jj,pp,q,qb in obs:
    if ii==mi or (ii,jj)==key or not broad(bb,qb):continue
    try:
     val=commonvol(t,q)
     if val>.015:hits.append({'part':nn,'leaf':ii,'solid':jj,'path':pp,'overlapMm3':val})
    except Exception as ex:hits.append({'part':nn,'leaf':ii,'solid':jj,'path':pp,'error':str(ex)})
  overlapPlate=commonvol(screw,newplate);engagement=8-(outer-37)-.5
  accepted=BRepCheck_Analyzer(newplate).IsValid() and not hits and overlapPlate<.015 and 3<=engagement<7
  reports.append({'label':label,'motorLeaf':mi,'plate':[li,si],'actualOuterY':outer,'ringSupport':support,'washerODmm':rad*2,'bossAdded':bossAdded,'screwPlateOverlapMm3':overlapPlate,'hits':hits,'accepted':accepted,'engagementMm':engagement})
  print(label,'support',round(support,3),'outer',round(outer,3),'hits',len(hits),'accepted',accepted,hits[:2],flush=True)
  if accepted:
   plate=newplate;plates[key]=plate;newparts[label+' M3 flat washer']=washer;newparts[label+' M3x8 socket screw']=screw
for (i,j),sh in plates.items():newparts[f'Revised source mount leaf{i} solid{j}']=sh
nd=TDocStd_Document(Ext('MDTV-XCAF'));t=XCAFDoc_DocumentTool.ShapeTool_s(nd.Main());rt=t.NewShape();setnm(rt,'6DOF arm measured motor mounting hardware Trial07')
for n,s in newparts.items():
 l=t.AddShape(s,False,False);setnm(l,n);c=t.AddComponent(rt,l,TopLoc_Location());setnm(c,n)
t.UpdateAssemblies();w=STEPCAFControl_Writer();w.SetNameMode(True);assert w.Transfer(nd,STEPControl_AsIs);out=dir/'6DOF_Motor_Fasteners_Trial07.step';assert w.Write(str(out))==IFSelect_RetDone
(dir/'6DOF_Motor_Fasteners_Trial07.fit.json').write_text(json.dumps({'reports':reports,'acceptedCount':sum(x['accepted'] for x in reports),'total':len(reports),'parts':len(newparts),'note':'Actual cylinder face bounds determine washer plane. Solid seating and candidate static intersections checked; physical tap depth and strength remain pending.'},indent=2))
print('WROTE',out,flush=True)

