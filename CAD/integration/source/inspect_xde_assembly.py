"""Inspect an XDE STEP assembly as original occurrences, not duplicated display mesh."""
import pathlib, json, sys, collections
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool
from OCP.TDF import TDF_Label
from OCP.collections import Sequence_TDF_Label as TDF_LabelSequence
from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
file=pathlib.Path(sys.argv[1]); doc=TDocStd_Document(TCollection_ExtendedString('MDTV-XCAF'))
reader=STEPCAFControl_Reader();reader.SetNameMode(True);reader.SetColorMode(True)
if reader.ReadFile(str(file))!=IFSelect_RetDone:raise RuntimeError('Read not done')
if not reader.Transfer(doc):raise RuntimeError('Transfer failed')
tool=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
roots=TDF_LabelSequence();tool.GetFreeShapes(roots)
def get_name(l):
    a=TDataStd_Name()
    return a.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(),a) else ''
def bounds(shape):
    b=Bnd_Box();BRepBndLib.AddOptimal_s(shape,b,False,False);return None if b.IsVoid() else [b.CornerMin().X(),b.CornerMin().Y(),b.CornerMin().Z(),b.CornerMax().X(),b.CornerMax().Y(),b.CornerMax().Z()]
def matrix(loc):
    t=loc.Transformation();return [[t.Value(i,j) for j in range(1,5)] for i in range(1,4)]
leaves=[];assemblies=[];cache={}
def visit(l,loc,chain):
    ref=TDF_Label()
    if XCAFDoc_ShapeTool.GetReferredShape_s(l,ref):
        loc=loc.Multiplied(XCAFDoc_ShapeTool.GetLocation_s(l)); comp_name=get_name(l); definition=ref
    else:definition=l;comp_name=get_name(l)
    prod=get_name(definition); p=chain+[comp_name or prod or '?']
    if XCAFDoc_ShapeTool.IsAssembly_s(definition):
        ch=TDF_LabelSequence();XCAFDoc_ShapeTool.GetComponents_s(definition,ch,False)
        assemblies.append({'path':p,'definition':prod,'count':ch.Length(),'transform':matrix(loc)})
        for i in range(1,ch.Length()+1):visit(ch.Value(i),loc,p)
    else:
        sh=XCAFDoc_ShapeTool.GetShape_s(definition)
        if sh.IsNull():return
        world=sh.Moved(loc); props=GProp_GProps();BRepGProp.VolumeProperties_s(world,props)
        e=TopExp_Explorer(world,TopAbs_SOLID); cnt=0
        while e.More():cnt+=1;e.Next()
        leaves.append({'path':p,'definition':prod,'transform':matrix(loc),'localBoundsMm':bounds(sh),'worldBoundsMm':bounds(world),'solids':cnt,'volumeMm3':props.Mass(),'centroidMm':[props.CentreOfMass().X(),props.CentreOfMass().Y(),props.CentreOfMass().Z()] if cnt else None,'valid':BRepCheck_Analyzer(sh).IsValid()})
for i in range(1,roots.Length()+1):visit(roots.Value(i),TopLoc_Location(),[])
out={'source':str(file.name),'rootCount':roots.Length(),'assemblyOccurrenceCount':len(assemblies),'leafOccurrenceCount':len(leaves),'solidCount':sum(l['solids'] for l in leaves),'invalidLeafOccurrences':sum(not l['valid'] for l in leaves),'assemblies':assemblies,'leaves':leaves}
dest=file.with_suffix('.xde_inventory.json');dest.write_text(json.dumps(out,indent=2))
print({k:v for k,v in out.items() if k not in ('assemblies','leaves')},flush=True)
for row in assemblies[:14]:print('Assembly',row['path'],row['count'],flush=True)
print('Most common leaf names:',collections.Counter(x['definition'] for x in leaves).most_common(20),flush=True)


