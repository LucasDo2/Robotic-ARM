"""Create native editable arm IO patch PCB and matching schematic. Passive point-to-point only; active sinks, isolated NC receivers, independent safety/brake circuits and motor power are off-board."""
import pathlib,uuid,math,json,csv,sys
import pcbnew as p
D=pathlib.Path(sys.argv[1]);K=pathlib.Path(sys.argv[2]);B=D/'pcb'/'Arm_IO_Patch_RevA';B.mkdir(parents=True,exist_ok=True)
S='Arm_IO_Patch_RevA';lib='Connector_JST';fp_path=K/'share/kicad/footprints/Connector_JST.pretty';root=str(uuid.uuid4())
def uid():return str(uuid.uuid4())
def q(s):return json.dumps(str(s))
def mm(a):return p.FromMM(a)
def pt(x,y):return p.VECTOR2I(mm(x),mm(y))
def fx(s=.85,hide=False):return f'(effects (font (size {s} {s})) '+('(hide yes)' if hide else '')+')'
def prop(k,v,x,y,hide=False):return f'(property {q(k)} {q(v)} (at {x:.5f} {y:.5f} 0) {fx(.85,hide)})'
sig=['PUL_V','PUL_K','DIR_V','DIR_K','ENA_V','ENA_K','ALM_C','ALM_E'];lim=['HOME_FEED','HOME_RET','MIN_FEED','MIN_RET','MAX_FEED','MAX_RET']
parts=[];pairs=[]
for axis in range(1,7):
 c=(axis-1)%3;row=(axis-1)//3;bx=10+35*c;by=9+48*row; sx=55+180*c;sy=51+170*row
 for bank,count,nets,y,ry,inner,outer in [('SIGNAL',8,sig,by,sy,100,200),('FIELD',6,lim,by+23,sy+68,300,400)]:
  pn=[f'J{axis}_{n}' for n in nets]
  ff=f'JST_XH_B{count}B-XH-A_1x{count:02d}_P2.50mm_Vertical'
  ia=f'J{inner+axis}';oa=f'J{outer+axis}'
  a={'ref':ia,'val':f'J{axis}_{bank}_IN','fp':ff,'pin':pn,'at':(bx,y),'sch':(round(sx/1.27)*1.27,round(ry/1.27)*1.27),'uuid':uid(),'axis':axis,'bank':bank}
  z={'ref':oa,'val':f'J{axis}_{bank}_OUT','fp':ff,'pin':pn,'at':(bx,y+12),'sch':(round((sx+82)/1.27)*1.27,round(ry/1.27)*1.27),'uuid':uid(),'axis':axis,'bank':bank}
  parts.extend([a,z]);pairs.append((a,z))
syms=[];placed=[];symbol_defs={}
for count in (6,8):
 name=f'XH_{count}';h=(count+1)*1.27;w=10.16
 base=f'(symbol {q("ArmIO:"+name)} (pin_names (offset .508)) (exclude_from_sim no) (in_bom yes) (on_board yes) {prop("Reference","J",0,h+3.81)} {prop("Value",name,0,h+1.27)} (symbol {q(name+"_0_1")} (rectangle (start {-w} {h}) (end {w} {-h}) (stroke (width .254) (type default)) (fill (type background)))) (symbol {q(name+"_1_1")} '
 for j in range(count):
  yy=(count-1)*1.27-j*2.54;base+=f'(pin passive line (at {-w-2.54} {yy:.5f} 0) (length 2.54) (name {q("PIN"+str(j+1))} {fx()}) (number {q(str(j+1))} {fx()}))'
 base+='))';syms.append(base);symbol_defs[count]=name
for a in parts:
 count=len(a['pin']);name=symbol_defs[count];x,y=a['sch'];h=(count+1)*1.27;sid=a['uuid']
 fields=prop('Reference',a['ref'],x,y-h-3.81)+prop('Value',a['val'],x,y-h-1.27)+prop('Footprint',lib+':'+a['fp'],x,y,True)
 pins=''.join(f'(pin {q(str(j+1))} (uuid {q(uid())}))' for j in range(count))
 placed.append(f'(symbol (lib_id {q("ArmIO:"+name)}) (at {x} {y} 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid {q(sid)}) {fields} {pins} (instances (project {q(S)} (path {q("/"+root)} (reference {q(a["ref"])}) (unit 1)))))')
 for j,net in enumerate(a['pin']):
  yy=y-((count-1)*1.27-j*2.54); xx=x-12.7;end=xx-12.7
  placed.append(f'(wire (pts (xy {xx:.5f} {yy:.5f}) (xy {end:.5f} {yy:.5f})) (stroke (width 0) (type default)) (uuid {q(uid())}))')
  placed.append(f'(label {q(net)} (at {end:.5f} {yy:.5f} 0) (effects (font (size .85 .85)) (justify left bottom)) (uuid {q(uid())}))')
# Standalone editable symbol library matches embedded symbols. 
(B/'ArmIO.kicad_sym').write_text('(kicad_symbol_lib (version 20241209) (generator "arm_io_patch") '+ ' '.join(s.replace('"ArmIO:XH_','"XH_') for s in syms)+')',encoding='utf-8')
(B/'sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "ArmIO") (type "KiCad") (uri "${KIPRJMOD}/ArmIO.kicad_sym") (options "") (descr "Passive Arm IO patch connectors")))',encoding='utf-8')
(B/(S+'.kicad_sch')).write_text(f'(kicad_sch (version 20260206) (generator "eeschema") (uuid {q(root)}) (paper "A2") (title_block (title "Robotic ARM — passive signal and field patch panel") (rev "A") (comment 1 "No motor power, safety relays or actuator drivers on PCB")) (lib_symbols {" ".join(syms)}) {" ".join(placed)} (sheet_instances (path "/" (page "1"))))',encoding='utf-8')
board=p.BOARD();board.SetCopperLayerCount(2)
nets={}
for a in parts:
 for n in a['pin']:
  if n not in nets:ni=p.NETINFO_ITEM(board,"/"+n);board.Add(ni);nets[n]=ni
for a in parts:
 fp=p.FootprintLoad(str(fp_path),a['fp']);assert fp
 fp.SetFPID(p.LIB_ID(lib,a['fp']));fp.SetReference(a['ref']);fp.SetValue(a['val']);fp.SetPath(p.KIID_PATH('/'+root+'/'+a['uuid']));fp.SetPosition(pt(*a['at']))
 fp.Value().SetVisible(False)
 board.Add(fp)
 for pad in fp.Pads():
  n=a['pin'][int(pad.GetNumber())-1];pad.SetNet(nets[n])
# Straight isolated front-layer traces for every paired contact.
for a,b in pairs:
 for j,n in enumerate(a['pin']):
  x=a['at'][0]+j*2.5;y1=a['at'][1];y2=b['at'][1];tr=p.PCB_TRACK(board);tr.SetStart(pt(x,y1));tr.SetEnd(pt(x,y2));tr.SetWidth(mm(.30));tr.SetLayer(p.F_Cu);tr.SetNet(nets[n]);board.Add(tr)
for x,y,x2,y2 in [(0,0,112,0),(112,0,112,104),(112,104,0,104),(0,104,0,0)]:
 s=p.PCB_SHAPE(board);s.SetShape(p.SHAPE_T_SEGMENT);s.SetStart(pt(x,y));s.SetEnd(pt(x2,y2));s.SetWidth(mm(.05));s.SetLayer(p.Edge_Cuts);board.Add(s)
# mounting holes: standalone mechanical holes, not electrically connected.
for i,(x,y) in enumerate([(4,4),(108,4),(4,100),(108,100)],1):
 fp=p.FootprintLoad(str(K/'share/kicad/footprints/MountingHole.pretty'),'MountingHole_3.2mm_M3');fp.SetFPID(p.LIB_ID('MountingHole','MountingHole_3.2mm_M3'));fp.SetReference('H'+str(i));fp.SetValue('3.2 mm M3 NPTH');fp.SetPosition(pt(x,y));fp.Value().SetVisible(False);fp.Reference().SetVisible(False);fp.SetAttributes(fp.GetAttributes()|p.FP_BOARD_ONLY);board.Add(fp)
# Mark each wiring axis and protection boundaries. These labels are not authorization to connect power.
for ax in range(1,7):
 c=(ax-1)%3;rw=(ax-1)//3;bx=10+35*c;by=9+48*rw
 for txt,x,y in [(f'AXIS {ax} - 5V SIGNAL',bx+8.75,by+6),(f'AXIS {ax} - 24V FIELD',bx+6.25,by+29)]:
  t=p.PCB_TEXT(board);t.SetText(txt);t.SetPosition(pt(x,y));t.SetTextSize(pt(1,1));t.SetTextThickness(mm(.15));t.SetLayer(p.F_SilkS);board.Add(t)
p.SaveBoard(str(B/(S+'.kicad_pcb')),board)
(B/(S+'.kicad_dru')).write_text('(version 1)\n(rule "Connector signals" (constraint clearance (min 0.25mm)))\n(rule "Track minimum" (constraint track_width (min 0.25mm)))\n(rule "Copper edge" (constraint edge_clearance (min 0.5mm)))\n')
pro={'meta':{'filename':S+'.kicad_pro','version':1},'board':{'design_settings':{'rules':{'min_clearance':.25,'min_track_width':.25,'min_copper_edge_clearance':.5}}},'net_settings':{'meta':{'version':4},'classes':[{'name':'Default','clearance':.25,'track_width':.30,'via_diameter':.6,'via_drill':.3,'microvia_diameter':.30,'microvia_drill':.1,'wire_width':6.,'bus_width':12.,'pcb_color':'rgba(0, 0, 0, 0.000)','schematic_color':'rgba(0, 0, 0, 0.000)'}],'netclass_assignments':{},'netclass_patterns':[]}}
(B/(S+'.kicad_pro')).write_text(json.dumps(pro,indent=2))
with (B/'pin_map.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['axis','domain','internal_connector','pin','external_connector','net'])
 for a,b in pairs:
  for j,n in enumerate(a['pin'],1):w.writerow([a['axis'],a['bank'],a['ref'],j,b['ref'],n])
(B/'README.md').write_text('# Arm IO Patch Rev A\n\nPassive 2-layer low-voltage point-to-point patch panel for 6 axes, 84 individual nets (48 signal and 36 isolated field switch connections), 24 polarized JST XH headers. Every named net connects exactly one internal and one external pin. External 5 V command sink and alarm circuits, 24 V protected/isolated limit receiver circuits, ESP32-S3, motor drivers and independent stop/brake controls remain external. Motor supply, brakes, mains, safety contacts and gripper power must NOT be carried through this patch PCB. Keyed polarized connector positions differentiate 8-pin signal and 6-pin field domains; axis labels and continuity checks still required. Connector part numbers and current/pinouts must be validated before ordering. No physical electrical, environmental or safety certification. The board is optional modular wiring convenience, not a complete robot controller.\n',encoding='utf-8')
print('WROTE',str(B),'nets',len(nets),'connectors',len(parts),'tracks',len(nets))

