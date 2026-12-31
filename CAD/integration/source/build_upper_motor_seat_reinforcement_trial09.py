import sys,pathlib
src=(pathlib.Path(sys.argv[1])/'build_motor_fasteners_trial06.py').read_text(encoding='utf-8-sig')
exec(src.split('# Native audit indexed')[0])
configs=[(14,111,1,'Upper link'),(304,319,1,'100 to 1 drive')]
parts={};rep=[];obs=[]
for i,(path,loc,sh) in enumerate(allleaves):
 ex=TopExp_Explorer(sh.Moved(loc),TopAbs_SOLID);j=0
 while ex.More():
  q=TopoDS.Solid(ex.Current());j+=1;ex.Next();obs.append((i,j,path,q,bbox(q)))
for mi,li,si,name in configs:
 path,loc,ms=allleaves[mi];orig=getsolid(li,si);plate=orig
 for u,v in [(-1,-1),(-1,1),(1,-1),(1,1)]:
  x=u*15.5;z=v*15.5;label=f'{name} mount {u:+d},{v:+d}';accepted=False;attempt=[]
  for h in (1.5,1.0,.75):
   # Reinforce a reduced original seating ledge with a circular boss fused through 1mm of real mount.
   boss=cyl(x,40,z,4.2,1+h).Moved(loc);seat=41+h
   union=fuse(plate,boss);hole=cyl(x,36.75,z,1.65,seat-36.75+.3).Moved(loc);candidate=cut(union,hole)
   washer=cut(cyl(x,seat,z,3.5,.5),cyl(x,seat-.1,z,1.6,.7)).Moved(loc)
   screw=fuse(cyl(x,seat+.5,z,2.75,3),cyl(x,seat+.5,z,1.5,10,-1)).Moved(loc)
   joint=commonvol(plate,boss);hits=[]
   for nn,t in [('boss',boss),('washer',washer),('screw',screw)]:
    bb=bbox(t)
    for ii,jj,pp,q,qb in obs:
     if ii==mi or (ii,jj)==(li,si) or not broad(bb,qb):continue
     try:
      val=commonvol(t,q)
      if val>.015:hits.append({'part':nn,'leaf':ii,'solid':jj,'path':pp,'overlapMm3':val})
     except Exception as ex:hits.append({'part':nn,'leaf':ii,'solid':jj,'path':pp,'error':str(ex)})
   plateHit=commonvol(screw,candidate);eng=10-(seat-37)-.5
   aa={'bossHeightMm':h,'fusionOverlapMm3':joint,'screwPlateOverlapMm3':plateHit,'engagementMm':eng,'hits':hits,'valid':BRepCheck_Analyzer(candidate).IsValid()}
   attempt.append(aa)
   if joint>15 and aa['valid'] and not hits and plateHit<.015 and 3<=eng<=7:
    accepted=True;plate=candidate;parts[label+' M3 flat washer']=washer;parts[label+' M3x10 socket screw']=screw;break
  rep.append({'label':label,'accepted':accepted,'attempts':attempt});print(label,accepted,attempt[-1],flush=True)
 parts[f'Revised source mount leaf{li} solid{si}']=plate
nd=TDocStd_Document(Ext('MDTV-XCAF'));t=XCAFDoc_DocumentTool.ShapeTool_s(nd.Main());rt=t.NewShape();setnm(rt,'Reinforced upper motor washer seats Trial09')
for n,s in parts.items():
 l=t.AddShape(s,False,False);setnm(l,n);c=t.AddComponent(rt,l,TopLoc_Location());setnm(c,n)
t.UpdateAssemblies();w=STEPCAFControl_Writer();w.SetNameMode(True);assert w.Transfer(nd,STEPControl_AsIs);f=dir/'6DOF_Upper_Motor_Seat_Reinforcement_Trial09.step';assert w.Write(str(f))==IFSelect_RetDone
(dir/'6DOF_Upper_Motor_Seat_Reinforcement_Trial09.fit.json').write_text(json.dumps({'acceptedCount':sum(x['accepted'] for x in rep),'total':len(rep),'reports':rep,'note':'Integral washer land candidate geometry, static clearance only. Actual print material, strength, screw engagement and service tool fit still require qualification.'},indent=2))
print('WROTE',f,flush=True)

