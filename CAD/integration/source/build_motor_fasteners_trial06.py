import sys,pathlib
exec(open(pathlib.Path(sys.argv[1])/'build_actuator_envelope_trial01.py',encoding='utf-8-sig').read().split('# Original CAD motor:')[0])
from OCP.gp import gp_Ax2,gp_Dir
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut,BRepAlgoAPI_Common,BRepAlgoAPI_Fuse
def getsolid(i,j):
 path,lc,s=allleaves[i];ex=TopExp_Explorer(s.Moved(lc),TopAbs_SOLID)
 for _ in range(j-1):ex.Next()
 return TopoDS.Solid(ex.Current())
def cyl(x,y,z,r,h,sign=1):return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(0,sign,0)),r,h).Shape()
def cut(x,y):return BRepAlgoAPI_Cut(x,y).Shape()
def fuse(x,y):return BRepAlgoAPI_Fuse(x,y).Shape()
def commonvol(x,y):
 q=BRepAlgoAPI_Common(x,y).Shape();return 0. if q.IsNull() else abs(volume(q))
# Native audit indexed zero-based. Two wrist motors share support 393/24.
configs=[(14,111,1,4.0,'Upper link'),(103,393,24,3.81,'Wrist A'),(288,393,24,3.81,'Wrist B'),(304,319,1,4.0,'100 to 1 drive')]
plates={(li,si):getsolid(li,si) for _,li,si,_,_ in configs}
newparts={};reports=[]
obs=[]
for i,(path,loc,sh) in enumerate(allleaves):
 ex=TopExp_Explorer(sh.Moved(loc),TopAbs_SOLID);j=0
 while ex.More():
  q=TopoDS.Solid(ex.Current());j+=1;ex.Next();obs.append((i,j,path,q,bbox(q)))
for mi,li,si,th,name in configs:
 path,loc,sh=allleaves[mi];key=(li,si);plate=plates[key]
 for u,v in [(-1,-1),(-1,1),(1,-1),(1,1)]:
  x=u*15.5;z=v*15.5;outer=37+th
  hole=cyl(x,36.9,z,1.65,th+.3).Moved(loc)
  seating= cut(cyl(x,outer-.2,z,3.5,.2),cyl(x,outer-.25,z,1.65,.3)).Moved(loc)
  support=commonvol(seating,plate)/volume(seating)
  removed=commonvol(hole,plate)
  label=f'{name} mount {u:+d},{v:+d}'
  if support<.80:
   reports.append({'label':label,'motorLeaf':mi,'plate':[li,si],'ringSupport':support,'holeRemovalMm3':removed,'accepted':False,'reason':'Incomplete seating support; no hole or screw added'})
   print(label,'support fail',support,flush=True)
   continue
  proposed=cut(plate,hole)
  washer=cut(cyl(x,outer,z,3.5,.5),cyl(x,outer-.1,z,1.6,.7)).Moved(loc)
  screw=fuse(cyl(x,outer+.5,z,2.75,3),cyl(x,outer+.5,z,1.5,8,-1)).Moved(loc)
  hits=[]
  for n,t in [('washer',washer),('screw',screw)]:
   bb=bbox(t)
   for ii,jj,pp,q,qb in obs:
    if ii==mi or (ii,jj)==key or not broad(bb,qb):continue
    try:
     val=commonvol(t,q)
     if val>.015:hits.append({'part':n,'leaf':ii,'solid':jj,'path':pp,'overlapMm3':val})
    except Exception as ex:hits.append({'part':n,'leaf':ii,'solid':jj,'path':pp,'error':str(ex)})
  overlapPlate=commonvol(screw,proposed)
  accepted=BRepCheck_Analyzer(proposed).IsValid() and not hits and overlapPlate<.015
  reports.append({'label':label,'motorLeaf':mi,'plate':[li,si],'ringSupport':support,'holeRemovalMm3':removed,'screwPlateOverlapMm3':overlapPlate,'hits':hits,'accepted':accepted,'engagementMm':8-th-.5})
  print(label,'support',round(support,3),'hits',len(hits),'plate',overlapPlate,'ACCEPTED',accepted,hits[:2],flush=True)
  if accepted:
   plate=proposed;plates[key]=plate
   newparts[label+' M3 flat washer']=washer;newparts[label+' M3x8 socket screw']=screw
for (i,j),sh in plates.items():newparts[f'Revised source mount leaf{i} solid{j}']=sh
nd=TDocStd_Document(Ext('MDTV-XCAF'));t=XCAFDoc_DocumentTool.ShapeTool_s(nd.Main());rt=t.NewShape();setnm(rt,'6DOF arm integrated motor mounting hardware Trial06')
for n,s in newparts.items():
 l=t.AddShape(s,False,False);setnm(l,n);c=t.AddComponent(rt,l,TopLoc_Location());setnm(c,n)
t.UpdateAssemblies();w=STEPCAFControl_Writer();w.SetNameMode(True);assert w.Transfer(nd,STEPControl_AsIs);out=dir/'6DOF_Motor_Fasteners_Trial06.step';assert w.Write(str(out))==IFSelect_RetDone
(dir/'6DOF_Motor_Fasteners_Trial06.fit.json').write_text(json.dumps({'reports':reports,'acceptedCount':sum(x['accepted'] for x in reports),'total':len(reports),'parts':len(newparts),'note':'M3 screw geometry threads intentionally smooth; nominal tap depth and physical locking/strength must be measured. No screw inserted if seating support or interference inadequate.'},indent=2))
print('WROTE',out,flush=True)
