"""Offset search for actual 38mm cost-down NEMA17 interfaces; preserve base placement."""
import pathlib,sys,json
d=pathlib.Path(sys.argv[1]);src=(d/'build_costdown_nema17_trial16.py').read_text(encoding='utf-8-sig');exec(src.split('nd=TDocStd_Document')[0])
def translated(s,off):
 tr=gp_Trsf();tr.SetTranslation(gp_Vec(0,-off,0));return s.Moved(TopLoc_Location(tr))
reports=[]
for idx,(path,lc,old) in motors:
 if idx==13:continue
 for off in [2.4,3.2,4.0,5.0]:
  pieces={'body':translated(body,off),'pilot':translated(pilot,off),'shaft':translated(shaft,off)}
  rows={n:audit(s,lc,idx) for n,s in pieces.items()}
  pbest=min([{'clock':angle,'port':audit(translated(rot(rawport,angle),off),lc,idx),'service':audit(translated(rot(rawservice,angle),off),lc,idx)} for angle in [0,90,180,270]],key=lambda v:len(v['port']['hits'])+len(v['service']['hits']))
  report={'motorLeaf':idx,'offsetMm':off,'shapeAudit':rows,'bestPort':pbest}
  reports.append(report);print(idx,off,'hits',[(n,len(x['hits']),round(sum(k.get('mm3',0) for k in x['hits']),3)) for n,x in rows.items()],'port/service',len(pbest['port']['hits']),len(pbest['service']['hits']),flush=True)
(d/'Trial18_costdown_motor_offset_sweep.json').write_text(json.dumps({'reports':reports,'note':'Exact static sweep only. No new spacer installed; confirm axial spline engagement, registration, shaft radial load, stronger mounting, and physical tests.'},indent=2))

