import json, sys, pathlib, collections
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool as X
from OCP.TDF import TDF_Label
from OCP.collections import Sequence_TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Plane, GeomAbs_Cylinder
from OCP.TopAbs import TopAbs_FACE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
file=pathlib.Path(sys.argv[1]);doc=TDocStd_Document(TCollection_ExtendedString('MDTV-XCAF'));rd=STEPCAFControl_Reader();rd.SetNameMode(True)
assert rd.ReadFile(str(file))==IFSelect_RetDone and rd.Transfer(doc)
tool=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); roots=Sequence_TDF_Label();tool.GetFreeShapes(roots)
def nm(l):
 a=TDataStd_Name();return a.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(),a) else ''
def xyz(p):return [round(p.X(),5),round(p.Y(),5),round(p.Z(),5)]
done=set();out=[]
def rec(l,path):
 refer=TDF_Label();df=refer if X.GetReferredShape_s(l,refer) else l;n=nm(l) or nm(df);path=path+[n]
 if X.IsAssembly_s(df):
  seq=Sequence_TDF_Label();X.GetComponents_s(df,seq,False)
  for i in range(1,seq.Length()+1):rec(seq.Value(i),path)
 else:
  sh=X.GetShape_s(df)
  if not ('Nema 17 (37)' in n or ('NEMA 24' in '/'.join(path) and any(k in n.lower() for k in ['nema','motor','part 7','part 1']))):return
  key=n
  if key in done:return
  done.add(key);planes=[];cyls=[]
  e=TopExp_Explorer(sh,TopAbs_FACE)
  while e.More():
   f=TopoDS.Face(e.Current()); a=BRepAdaptor_Surface(f); props=GProp_GProps();BRepGProp.SurfaceProperties_s(f,props)
   if a.GetType()==GeomAbs_Plane:
    q=a.Plane();planes.append({'location':xyz(q.Location()),'normal':xyz(q.Axis().Direction()),'area':round(props.Mass(),4),'centroid':xyz(props.CentreOfMass())})
   elif a.GetType()==GeomAbs_Cylinder:
    q=a.Cylinder();cyls.append({'loc':xyz(q.Location()),'axis':xyz(q.Axis().Direction()),'radius':round(q.Radius(),5),'area':round(props.Mass(),4),'centroid':xyz(props.CentreOfMass())})
   e.Next()
  out.append({'path':path,'planes':sorted(planes,key=lambda p:-p['area'])[:60],'cylinders':sorted(cyls,key=lambda p:-p['area'])[:80]})
for i in range(1,roots.Length()+1):rec(roots.Value(i),[])
file.with_suffix('.motor_surface_audit.json').write_text(json.dumps(out,indent=2))
for row in out:print(row['path'],row['planes'][:8],row['cylinders'][:8],flush=True)
