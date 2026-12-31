"""Integrate the selected arm trials into a separate editable XDE assembly. Original Skeleton B1 STEP remains untouched. No physical test claims."""
import sys,pathlib,json,math,collections
from OCP.STEPCAFControl import STEPCAFControl_Reader,STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString as Ext
from OCP.XCAFDoc import XCAFDoc_DocumentTool,XCAFDoc_ShapeTool as X
from OCP.TDF import TDF_Label
from OCP.collections import Sequence_TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
from OCP.gp import gp_Pnt,gp_Dir,gp_Ax2,gp_Trsf,gp_Vec
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox,BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.ShapeFix import ShapeFix_Shape
D=pathlib.Path(sys.argv[1]); docs=[]
def nm(l):
 a=TDataStd_Name();return a.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(),a) else ''
def setnm(l,n):TDataStd_Name.Set_s(l,Ext(n))
def read(p):
 doc=TDocStd_Document(Ext('MDTV-XCAF'));r=STEPCAFControl_Reader();r.SetNameMode(True);r.SetColorMode(True)
 assert r.ReadFile(str(p))==IFSelect_RetDone and r.Transfer(doc),str(p)
 docs.append(doc);t=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main());roots=Sequence_TDF_Label();t.GetFreeShapes(roots)
 def rec(l,loc,chain):
  ref=TDF_Label();rr=X.GetReferredShape_s(l,ref);di=ref if rr else l
  if rr:loc=loc.Multiplied(X.GetLocation_s(l))
  path=chain+[nm(l) or nm(di)]
  if X.IsAssembly_s(di):
   ch=Sequence_TDF_Label();X.GetComponents_s(di,ch,False)
   for i in range(1,ch.Length()+1):yield from rec(ch.Value(i),loc,path)
  else:
   s=X.GetShape_s(di)
   if not s.IsNull():yield path,loc,s
 arr=[]
 for i in range(1,roots.Length()+1):arr.extend(rec(roots.Value(i),TopLoc_Location(),[]))
 return arr
def sol(sh):
 e=TopExp_Explorer(sh,TopAbs_SOLID);out=[]
 while e.More():out.append(TopoDS.Solid(e.Current()));e.Next()
 return out
def box(x,y,z,dx,dy,dz):return BRepPrimAPI_MakeBox(gp_Pnt(x,y,z),dx,dy,dz).Shape()
def cyl(x,y,z,r,h):return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(0,0,1)),r,h).Shape()
def cut(a,b):return BRepAlgoAPI_Cut(a,b).Shape()
def bnds(s):
 b=Bnd_Box();BRepBndLib.Add_s(s,b,False);a,z=b.CornerMin(),b.CornerMax();return [a.X(),a.Y(),a.Z(),z.X(),z.Y(),z.Z()]
def vol(s):
 p=GProp_GProps();BRepGProp.VolumeProperties_s(s,p);return p.Mass()
original=read(D/'baseline/Robotic_ARM_B1_Original_Visible.step')
assert len(original)==394
newdoc=TDocStd_Document(Ext('MDTV-XCAF'));tool=XCAFDoc_DocumentTool.ShapeTool_s(newdoc.Main());root=tool.NewShape();setnm(root,'Robotic ARM B1 - integrated electronics prototype neutral')
groups={};defs={};heal=[];counts=collections.Counter()
def group(name):
 if name not in groups:
  l=tool.NewShape();setnm(l,name);groups[name]=l
 return groups[name]
def add(groupName,n,s,loc=TopLoc_Location(),healing=False):
 if s.IsNull():return
 # Preserve imported source validity, optionally heal narrowly and check volume and bounds before accepting.
 if healing and not BRepCheck_Analyzer(s).IsValid():
  before=bnds(s);v0=vol(s);fix=ShapeFix_Shape(s);fix.Perform();trial=fix.Shape()
  if not trial.IsNull():
   b=bnds(trial);v=vol(trial)
   diff=max(abs(x-y) for x,y in zip(before,b));vd=abs(v-v0)
   good=BRepCheck_Analyzer(trial).IsValid() and diff<.01 and vd<max(.02,abs(v0)*1e-4)
   heal.append({'part':n,'acceptedHealing':good,'boundsDeltaMm':diff,'volumeDeltaMm3':vd,'originalValid':False})
   if good:s=trial
 l=tool.AddShape(s,False,False);setnm(l,n);i=tool.AddComponent(group(groupName),l,loc);setnm(i,n);counts[groupName]+=1
# Preserve all original leaf geometry except explicit replacement components. Split compound only where specific source solids need replacement or inspection.
skipLeaves={13,54,111,319};skipConstit={260:{2,25},393:{24,74,78}}
for i,(path,loc,s) in enumerate(original):
 if i in skipLeaves:continue
 g='Original mechanical - '+(path[1] if len(path)>2 else 'Root body')
 n=path[-1] or f'Original occurrence {i+1}'
 pieces=sol(s)
 if i in skipConstit:
  for j,x in enumerate(pieces,1):
   if j in skipConstit[i]:continue
   add(g,f'{n} original body {j}',x,loc,False)
 else:
  # Preserve leaf and original selection; native repair only for four flagged single Part5 leaves.
  add(g,n+f' [{i+1}]',s,loc,healing=(n=='Part 5'))
 if i%100==0:print('source occurrences',i,flush=True)
# Candidate replacements: only selected physically meaningful solids; route-envelope volumes remain separate.
for file,g,skip in [
 ('6DOF_Base_Integrated_Actuator_Trial02.step','Base relocation and retention',('keep-out',)),
 ('6DOF_Base_Dshaft_Hex_Adapter_Trial03.step','Base relocation and retention',()),
 ('6DOF_Shoulder_Registered_Spacer_Trial05.step','Shoulder motor and registered adapter',('reserve',)),
 ('6DOF_Motor_Fasteners_Trial07.step','Revised motor mounts and accepted fasteners',()),
 ('6DOF_Integrated_Actuator_Envelope_Trial01.step','Integrated smaller-axis motor envelopes',('Axis candidate 1','Connector and unplug reserve'))]:
 for path,loc,s in read(D/file):
  n=path[-1]
  if any(k.lower() in n.lower() for k in skip):continue
  add(g,n,s,loc)
# Keep control electronics stationary below rotating base. Cabinet nominal outer 260x230x110,
# top independent 6 mm load-spreading deck, bottom/control carrier below; no load rating yet.
g='Stationary electronics pedestal - packaging candidate'
# 4 drawn walls and accessible removable top/bottom; cabinet uses enclosure geometry, not proof of structural capacity.
for name,s in [('Pedestal top support deck',box(-125,-115,-6,260,230,6)),('Pedestal bottom panel',box(-125,-115,-110,260,230,3)),('Left enclosure side',box(-125,-115,-107,3,230,101)),('Right enclosure side',box(132,-115,-107,3,230,101)),('Rear enclosure panel',box(-122,112,-107,254,3,101)),('Front removable panel with cable gland reserve',cut(box(-122,-115,-107,254,3,101),box(94,-116,-42,24,5,24)))]:add(g,name,s)
# Place actual exported board substrate. KiCad export origin uses negative Y. Translate bounding minima to cabinet interior.
board_path=D/'pcb/Arm_IO_Patch_RevA/Arm_IO_Patch_RevA_Board.step'
bs=read(board_path); assert bs
name,loc,s=bs[0];world=s.Moved(loc);b=bnds(world);t=gp_Trsf();t.SetTranslation(gp_Vec(-106-b[0],-101-b[1],-91-b[2]));pp=world.Moved(TopLoc_Location(t));add(g,'Actual KiCad Arm IO patch board substrate 112x104mm',pp)
for x in [-102,2]:
 for y in [-97,-1]:add(g,'M3 PCB standoff envelope',cyl(x,y,-107,3.3,16))
# Connector envelopes follow real board footprint placement; board local Y reflected on export. 
for axis in range(1,7):
 col=(axis-1)%3;row=(axis-1)//3;bx=10+35*col;by=9+48*row
 for tag,count,yy in [('signal',8,by),('field',6,by+23)]:
  for side,ypos in [('in',yy),('out',yy+12)]:
   # footprint body dimensions bounded by nominal pitch and shroud; actual mating height and wiring service still to verify.
   x=-106+bx-2.5; y=-101+104-ypos-3.2
   add(g,f'Axis {axis} {tag} {side} JST XH {count} position housing proxy',box(x,y,-89.4,(count-1)*2.5+5,6.4,8))
# Keep all off-board driver, isolated sensing and protection modules visibly labelled as packaging reserves, not fabricated PCB.
for name,s in [('ESP32-S3 DevKitC-1 controller reserve',box(20,-94,-91,54.4,27.9,13)),('Active command-sink interface module reserve',box(14,-60,-91,108,54,18)),('Field-input isolation and expander module reserve',box(-106,15,-91,108,54,18)),('Protected DC distribution terminal rail reserve',box(14,9,-95,110,35,35)),('Independent safety relay and brake circuit space reserve',box(14,50,-95,110,55,78)),('Protected logic converter space reserve',box(-106,76,-95,100,30,40))]:add(g,name,s)
for n,l in groups.items():
 i=tool.AddComponent(root,l,TopLoc_Location());setnm(i,n)
tool.UpdateAssemblies();w=STEPCAFControl_Writer();w.SetNameMode(True);w.SetColorMode(True);assert w.Transfer(newdoc,STEPControl_AsIs)
out=D/'Robotic_ARM_B1_Integrated_Prototype_Trial08.step';assert w.Write(str(out))==IFSelect_RetDone
(D/'Robotic_ARM_B1_Integrated_Prototype_Trial08.manifest.json').write_text(json.dumps({'source': 'Robotic_ARM_B1_Original_Visible.step','selectedTrials':[1,2,3,5,7],'originalSourceLeafCount':394,'groupCounts':dict(counts),'healing':heal,'notes':'Original baseline never modified, explicit replacement components only. Stationary pedestal and electronics envelopes are packaging candidates; independent stop, load rating, harness and actual moving clearances require qualification.'},indent=2))
print('WROTE',out,out.stat().st_size,dict(counts),heal,flush=True)

