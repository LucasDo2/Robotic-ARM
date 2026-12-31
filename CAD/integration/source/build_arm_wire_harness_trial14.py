import pathlib,sys
src=(pathlib.Path(sys.argv[1])/'build_arm_wire_harness_trial13.py').read_text(encoding='utf-8-sig')
# Add individual trunk-to-cabinet entry, avoid duplicate branch volumes through the gland.
src=src.replace("parts={};reports=[]","""parts={};reports=[]
for idx,r in enumerate(data['routes']):
 if 'error' in r:continue
 pts=r['waypointsMm']
 if idx<7:
  r['diameterMm']=10
  end=pts[-1]
  # Extend the trunk through its dedicated panel hole to an internal breakout.
  pts.extend([[end[0],-119,-40],[end[0],-104,-40]])
 else:
  entryX=pts[0][0]
  if 'signal' in r['name']: start=[entryX-2.5,-103,-37.5]
  elif 'field' in r['name']:start=[entryX+2.5,-103,-37.5]
  else:start=[entryX,-103,-42.5];pts[-1][2]=-58
  r['waypointsMm']=[start]+pts[2:]
""")
src=src.replace("insert=cut(insert,cy(x,-117.1,-40,5,5.2))","insert=cut(insert,cy(x,-117.1,-40,6.05,5.2))")
src=src.replace("cut(cy(x,-119,-40,6.25,8),cy(x,-119.1,-40,4.25,8.2))","cut(cy(x,-119,-40,7.0,8),cy(x,-119.1,-40,5.15,8.2))")
src=src.replace('Trial13','Trial14').replace('8mm external jacketed','10mm external jacketed').replace('grommets are not proof','branches split inside cabinet rather than creating multiple overlapping cables through one hole; grommets are not proof')
exec(src)

