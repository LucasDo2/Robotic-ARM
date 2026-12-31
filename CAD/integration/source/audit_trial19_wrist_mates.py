import sys,pathlib,json
exec((pathlib.Path(sys.argv[1])/'build_actuator_envelope_trial01.py').read_text(encoding='utf-8-sig').split('# Original CAD motor:')[0])
from OCP.TopAbs import TopAbs_FACE
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder,GeomAbs_Plane
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.TopoDS import TopoDS
def body(i,k):
 p,loc,s=allleaves[i];e=TopExp_Explorer(s.Moved(loc),TopAbs_SOLID)
 for _ in range(k-1):e.Next()
 return TopoDS.Solid(e.Current())
data=[]
for mi,targets in [(103,[(3,1),(19,1),(21,1),(393,24),(393,85)]),(288,[(73,1),(84,1),(287,1),(393,50)])]:
 path,loc,m=allleaves[mi]
 for i,k in targets:
  s=body(i,k).Moved(loc.Inverted());e=TopExp_Explorer(s,TopAbs_FACE);faces=[]
  while e.More():
   f=TopoDS.Face(e.Current());e.Next();ad=BRepAdaptor_Surface(f);prop=GProp_GProps();BRepGProp.SurfaceProperties_s(f,prop);c=prop.CentreOfMass()
   row={'type':str(ad.GetType()),'area':prop.Mass(),'center':[c.X(),c.Y(),c.Z()]}
   if ad.GetType()==GeomAbs_Cylinder:
    cy=ad.Cylinder();ax=cy.Axis();d=ax.Direction();p=ax.Location();row.update(radius=cy.Radius(),axis=[d.X(),d.Y(),d.Z()],location=[p.X(),p.Y(),p.Z()])
   elif ad.GetType()==GeomAbs_Plane:
    pl=ad.Plane();p=pl.Location();d=pl.Axis().Direction();row.update(normal=[d.X(),d.Y(),d.Z()],location=[p.X(),p.Y(),p.Z()])
   faces.append(row)
  data.append({'motorLeaf':mi,'obstacleLeaf':i,'solid':k,'localBounds':bbox(s),'volume':volume(s),'valid':BRepCheck_Analyzer(s).IsValid(),'faces':faces})
  print(mi,i,k,[round(x,3) for x in bbox(s)],round(volume(s),2),'faces',len(faces),flush=True)
(dir/'Trial19_wrist_mating_surface_audit.json').write_text(json.dumps(data,indent=2))


