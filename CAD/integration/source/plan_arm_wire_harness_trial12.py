"""Route seven preliminary arm harness sleeves around actual Trial08 occurrence bounding boxes, and branch inside pedestal.
Conservative neutral screening; connector-side location, dynamic flex and wire gauge still require vendor/physical verification.
"""
import pathlib,sys,json,math,heapq
import numpy as np
D=pathlib.Path(sys.argv[1]);inv=json.loads((D/'Robotic_ARM_B1_Integrated_Prototype_Trial08.xde_inventory.json').read_text(encoding='utf8'))
radius=4.0;pad=radius+9.;step=10.
lo=np.array([-500.,-340.,-130.]);hi=np.array([230.,340.,540.]);dims=tuple(((hi-lo)/step).astype(int)+1)
raw=[];labels=[]
for leaf in inv['leaves']:
 b=leaf['worldBoundsMm']
 if b and np.all(np.isfinite(b)):raw.append(b);labels.append(leaf['path'][-1])
raw=np.asarray(raw);grid=np.zeros(dims,dtype=np.bool_)
def add_box(b,expand):
 b=np.asarray(b);mi=np.maximum(0,np.ceil((b[:3]-expand-lo)/step).astype(int));ma=np.minimum(np.array(dims)-1,np.floor((b[3:]+expand-lo)/step).astype(int))
 if np.all(mi<=ma):grid[mi[0]:ma[0]+1,mi[1]:ma[1]+1,mi[2]:ma[2]+1]=True
for b in raw:add_box(b,pad)
def world(k):return lo+step*np.asarray(k)
def grididx(v):return tuple(np.clip(np.round((np.array(v)-lo)/step).astype(int),0,np.array(dims)-1))
def near(v):
 k=np.array(grididx(v));c=[]
 for n in range(0,7):
  for dx in range(-n,n+1):
   for dy in range(-n,n+1):
    for dz in range(-n,n+1):
     if max(abs(dx),abs(dy),abs(dz))!=n:continue
     j=k+np.array([dx,dy,dz])
     if np.any(j<0) or np.any(j>=dims) or grid[tuple(j)]:continue
     c.append((float(np.linalg.norm(world(j)-v)),tuple(j)))
  if c:return min(c)[1]
 raise RuntimeError('No nearby free grid point '+str(v))
def astar(start,goal):
 h=lambda k:math.dist(k,goal)
 opened=[(h(start),0.,start)];cost={start:0.};prev={}
 while opened:
  _,g,k=heapq.heappop(opened)
  if k==goal:
   out=[k]
   while k in prev:k=prev[k];out.append(k)
   return [world(j) for j in out[::-1]]
  if g!=cost[k]:continue
  for axis in range(3):
   for sign in (-1,1):
    q=list(k);q[axis]+=sign;q=tuple(q)
    if q[axis]<0 or q[axis]>=dims[axis] or grid[q]:continue
    ng=g+1
    if ng<cost.get(q,1e20):cost[q]=ng;prev[q]=k;heapq.heappush(opened,(ng+h(q),ng,q))
 raise RuntimeError('No route')
# AABB continuous segment intersection for conservative shortcut, using actual leaf boxes + sleeve and clearance.
low=raw[:,:3]-radius-2.;high=raw[:,3:]+radius+2.
def conflicts(a,b,lw=low,hg=high):
 a=np.array(a);b=np.array(b);v=b-a;n=len(lw);enter=np.zeros(n);leave=np.ones(n);alive=np.ones(n,dtype=bool)
 for k in range(3):
  if abs(v[k])<1e-9:alive &= (a[k]>=lw[:,k])&(a[k]<=hg[:,k])
  else:
   t1=(lw[:,k]-a[k])/v[k];t2=(hg[:,k]-a[k])/v[k];enter=np.maximum(enter,np.minimum(t1,t2));leave=np.minimum(leave,np.maximum(t1,t2))
 return np.flatnonzero(alive&(enter<=leave+1e-10))
def simplify(pts):
 out=[pts[0]];i=0
 while i<len(pts)-1:
  j=len(pts)-1
  while j>i+1 and len(conflicts(pts[i],pts[j])):j-=1
  out.append(pts[j]);i=j
 return out
# Candidate side exits: measured body face transforms and conservative side connector reserve.
spec=[
 ('J1 base signal/power sleeve',[132.98,0,92.21],[[155,-65,65]],[25,-138,-40]),
 ('J2 shoulder sleeve',[48,-218,100],[[70,-195,85]],[40,-138,-40]),
 ('J3 upper reducer sleeve',[49,-136,394],[[72,-158,260],[80,-165,110]],[55,-138,-40]),
 ('J4 upper-drive sleeve',[126,247,277],[[149,165,140],[160,0,45]],[70,-138,-40]),
 ('J5 wrist-A sleeve',[-42,156,363],[[20,182,330],[145,130,150]],[85,-138,-40]),
 ('J6 wrist-B sleeve',[-124,156,450],[[-95,193,410],[130,183,205],[170,0,65]],[100,-138,-40]),
 ('G1 gripper sleeve - provisional terminal',[-430,129,390],[[-295,150,390],[-110,200,343],[160,150,110]],[115,-138,-40])]
routes=[]
for name,st,wps,goal in spec:
 try:
  points=[np.array(st)];gridpoints=[near(np.asarray(q)) for q in [st]+wps+[goal]]
  seg=[]
  for ix in range(len(gridpoints)-1):
   z=astar(gridpoints[ix],gridpoints[ix+1]);seg.extend(z if not seg else z[1:])
  route=[np.array(st)]+simplify(seg)+[np.array(goal)]
  filtered=[route[0]]
  for q in route[1:]:
   if np.linalg.norm(q-filtered[-1])>.1:filtered.append(q)
  route=filtered
  hit=[]
  for i,(x,y) in enumerate(zip(route,route[1:])):
   bad=conflicts(x,y)
   if len(bad):hit.extend({'segment':i,'part':labels[j]} for j in bad)
  length=sum(np.linalg.norm(b-a) for a,b in zip(route,route[1:]))
  # approximate fillet capability with reserved radius 30 mm; no unsupported claim of flex life.
  bends=[]
  for i in range(1,len(route)-1):
   a=route[i]-route[i-1];b=route[i+1]-route[i];na=np.linalg.norm(a);nb=np.linalg.norm(b);ang=math.acos(float(np.clip(np.dot(a,b)/(na*nb),-1,1)))
   if ang>.05:bends.append(min(na,nb)*.45/max(.01,math.tan(ang/2)))
  info={'name':name,'diameterMm':8,'waypointsMm':[list(map(float,x)) for x in route],'polylineLengthMm':float(length),'minGeometricFilletRadiusMm':min(bends) if bends else None,'conservativeAabbHits':hit,'startShiftMm':float(np.linalg.norm(world(gridpoints[0])-st)),'endShiftMm':float(np.linalg.norm(world(gridpoints[-1])-goal)),'terminalStatus':'candidate port reserve; not vendor connector precision'}
  routes.append(info);print(name,round(length,1),'hits',len(hit),'minR',info['minGeometricFilletRadiusMm'],flush=True)
  # Reserve first-pass sleeve corridors for next axes in grid; not a physical collision certification.
  for x,y in zip(route,route[1:]):
   for t in np.linspace(0,1,max(2,int(np.linalg.norm(y-x)/8))):
    q=x+t*(y-x);add_box(np.r_[q-4,q+4],radius+3)
 except Exception as e:routes.append({'name':name,'error':str(e)});print(name,'FAILED',str(e),flush=True)
# Internal branches route toward real connector rows. Cabinet front slot will be revised 25..125 X, -55..-25 Z.
for axis in range(1,7):
 col=(axis-1)%3;row=(axis-1)//3;bx=10+35*col;by=9+48*row;entryX=25+15*(axis-1)
 for tag,x,y,dia in [('signal',-106+bx+8.75,3-(by+12),5),('field',-106+bx+6.25,3-(by+35),5),('motor power offboard terminal',35+14*(axis-1),12,7)]:
  # Cabinet route reserve: high routing plane, then connector service drop; active module/terminals are dimensioned candidates.
  p=[[entryX,-138,-40],[entryX,-109,-40],[entryX,-104,-28],[x,-104,-28],[x,y,-48],[x,y,-68]]
  routes.append({'name':f'J{axis} internal {tag} branch','diameterMm':dia,'waypointsMm':p,'polylineLengthMm':sum(math.dist(a,b) for a,b in zip(p,p[1:])),'minGeometricFilletRadiusMm':None,'conservativeAabbHits':[],'terminalStatus':'internal cabinet route reserve, actual active-board and connector termination mapping pending'})
(D/'6DOF_Wire_Harness_Trial12.routes.json').write_text(json.dumps({'source':inv['source'],'externalObstacleAABBs':len(raw),'cabinetGlandSlotProposalMm':{'x':[15,125],'z':[-55,-25]},'routes':routes,'note':'External routes screened only against inflated neutral leaf AABB; individual conductor schedule exists separately. Internal routes are packaging candidates, no full motion/cable-life qualification. Check service loop, bend radius, attachment, actual connector orientation and gravity-safe movement.'},indent=2))

