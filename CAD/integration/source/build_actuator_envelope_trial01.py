"""Root CAD integration: preserve the original assembly and add provisional integrated-drive envelopes at measured NEMA17 motor datums. Exact neutral interference screen; no physical qualification."""
import sys,pathlib,json,math
from OCP.STEPCAFControl import STEPCAFControl_Reader, STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString as Ext
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool as X
from OCP.TDF import TDF_Label
from OCP.collections import Sequence_TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
from OCP.gp import gp_Pnt,gp_Trsf
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
dir=pathlib.Path(sys.argv[1]); source=dir/'baseline/Robotic_ARM_B1_Original_Visible.step'
doc=TDocStd_Document(Ext('MDTV-XCAF'));rd=STEPCAFControl_Reader();rd.SetNameMode(True);rd.SetColorMode(True)
assert rd.ReadFile(str(source))==IFSelect_RetDone and rd.Transfer(doc)
tool=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); roots=Sequence_TDF_Label();tool.GetFreeShapes(roots)
def nm(l):
 a=TDataStd_Name();return a.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(),a) else ''
def setnm(l,n):TDataStd_Name.Set_s(l,Ext(n))
def bbox(sh):
 b=Bnd_Box();BRepBndLib.Add_s(sh,b,False);p1,p2=b.CornerMin(),b.CornerMax()
 return [p1.X(),p1.Y(),p1.Z(),p2.X(),p2.Y(),p2.Z()]
def broad(a,b):
 return all(min(a[i+3],b[i+3])-max(a[i],b[i])>0.0001 for i in range(3))
def volume(sh):
 p=GProp_GProps();BRepGProp.VolumeProperties_s(sh,p);return p.Mass()
def leaves(l,loc,chain):
 ref=TDF_Label();referred=X.GetReferredShape_s(l,ref);d=ref if referred else l
 if referred:loc=loc.Multiplied(X.GetLocation_s(l))
 n=nm(l) or nm(d);path=chain+[n]
 if X.IsAssembly_s(d):
  c=Sequence_TDF_Label();X.GetComponents_s(d,c,False)
  for i in range(1,c.Length()+1):yield from leaves(c.Value(i),loc,path)
 else:
  sh=X.GetShape_s(d)
  if not sh.IsNull():yield path,loc,sh
allleaves=list(leaves(roots.Value(1),TopLoc_Location(),[]))
names=['J1 base','JX elbow/forearm motor','JX wrist path A','JX wrist path B','JX 100:1 drive']
motors=[(i,x) for i,x in enumerate(allleaves) if x[0][-1]=='Nema 17 (37)']
assert len(motors)==5,len(motors)
# Original CAD motor: rear y=0, face y=37; candidate body 72.31 long. 
# Reserve ONLY; do not claim vendor housing/connector is exact. Keep original shaft proxy and create extension behind measured mounting plane.
candidates=[];solidrows=[];compounds=[]
for i,(path,loc,sh) in enumerate(allleaves):
 e=TopExp_Explorer(sh.Moved(loc),TopAbs_SOLID);k=0
 while e.More():
  s=TopoDS.Solid(e.Current()); k+=1
  box=bbox(s);solidrows.append((i,path,k,s,box))
  if path[-1].startswith('=>'):
   dims=[box[k+3]-box[k] for k in range(3)];compounds.append({'leafIndex':i,'path':path,'solidIndex':k,'bounds':box,'dims':[round(v,3) for v in dims]})
  e.Next()
for number,(i,(path,loc,sh)) in enumerate(motors,1):
 ext=72.31-37
 for kind,shape in [('Integrated motor rear envelope',BRepPrimAPI_MakeBox(gp_Pnt(-21,-ext,-21),42,ext,42).Shape()),('Connector and unplug reserve',BRepPrimAPI_MakeBox(gp_Pnt(-12,-ext-20,-10),24,20,20).Shape())]:
  world=shape.Moved(loc);bb=bbox(world);findings=[]
  for ii,pp,si,ss,bs in solidrows:
   if ii==i or not broad(bb,bs):continue
   try:
    op=BRepAlgoAPI_Common(world,ss);hit=op.Shape();v=volume(hit) if not hit.IsNull() else 0
    if v>0.02:findings.append({'leaf':ii,'name':'/'.join(pp),'solid':si,'overlapMm3':v})
   except Exception as ex:findings.append({'leaf':ii,'name':'/'.join(pp),'solid':si,'error':str(ex)})
  candidates.append({'label':f'Axis candidate {number}: {kind}','motorOccurrence':i,'path':path,'bounds':bb,'overlaps':findings,'shape':shape,'loc':loc,'valid':BRepCheck_Analyzer(shape).IsValid()})
  print(candidates[-1]['label'],len(findings),findings[:4],flush=True)
# New XDE document for editable addition geometry, not altering original.
adddoc=TDocStd_Document(Ext('MDTV-XCAF'));t=XCAFDoc_DocumentTool.ShapeTool_s(adddoc.Main());root=t.NewShape();setnm(root,'6DOF arm integrated actuator packaging screen')
for cand in candidates:
 lab=t.AddShape(cand['shape'],False,False);setnm(lab,cand['label']);inst=t.AddComponent(root,lab,cand['loc']);setnm(inst,cand['label'])
t.UpdateAssemblies();wr=STEPCAFControl_Writer();wr.SetNameMode(True)
assert wr.Transfer(adddoc,STEPControl_AsIs)
out=dir/'6DOF_Integrated_Actuator_Envelope_Trial01.step';assert wr.Write(str(out))==IFSelect_RetDone
rep={'source':source.name,'bodyLengthCandidateMm':72.31,'originalBodyLengthMm':37,'motorPatternMm':31,'motorShaftDiameterMm':5,'candidateExtensionMm':35.31,'note':'Packaging reserve, not motor manufacturer solid. Original shaft/front face retained as proxy; not yet motion validated.','candidates':[{k:v for k,v in x.items() if k not in ('shape','loc')} for x in candidates],'compoundSolidBounds':compounds}
(dir/'6DOF_Integrated_Actuator_Envelope_Trial01.fit.json').write_text(json.dumps(rep,indent=2));print('WROTE',str(out),len(candidates),len(compounds),flush=True)
