import sys,pathlib,json
d=pathlib.Path(sys.argv[1]);exec((d/'build_costdown_nema17_trial16.py').read_text(encoding='utf-8-sig').split('nd=TDocStd_Document')[0])
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString as Ext
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.collections import Sequence_TDF_Label
rd2=STEPCAFControl_Reader();doc2=TDocStd_Document(Ext('MDTV-XCAF'));assert rd2.ReadFile(str(d/'6DOF_CostDown_Wrist_Trial20.step'))==IFSelect_RetDone and rd2.Transfer(doc2)
t2=XCAFDoc_DocumentTool.ShapeTool_s(doc2.Main());rs=Sequence_TDF_Label();t2.GetFreeShapes(rs);new=list(leaves(rs.Value(1),TopLoc_Location(),[]))
def srcsol(i,k):
 p,l,s=allleaves[i];e=TopExp_Explorer(s.Moved(l),TopAbs_SOLID)
 for _ in range(k-1):e.Next()
 return TopoDS.Solid(e.Current())
checks=[(103,'registered spacer',393,24),(103,'rounded clocked shaft coupling',393,73),(288,'rounded clocked shaft coupling',393,9),(288,'rounded clocked shaft coupling',393,63)]
reports=[]
for mi,n,i,k in checks:
 nm2=f'Wrist {mi} {n}';p,l,s=next(v for v in new if v[0][-1]==nm2);shape=s.Moved(l);srcs=srcsol(i,k);mloc=allleaves[mi][1]
 op=BRepAlgoAPI_Common(shape,srcs);op.Build();c=op.Shape();e=TopExp_Explorer(c,TopAbs_SOLID);bs=[]
 while e.More():
  q=TopoDS.Solid(e.Current()).Moved(mloc.Inverted());bs.append({'bounds':bbox(q),'volume':volume(q)});e.Next()
 report={'motor':mi,'part':n,'obstacle':[i,k],'obstacleLocalBounds':bbox(srcs.Moved(mloc.Inverted())),'intersections':bs}
 reports.append(report);print(json.dumps(report),flush=True)
(d/'Trial20_wrist_collision_localization.json').write_text(json.dumps(reports,indent=2))

