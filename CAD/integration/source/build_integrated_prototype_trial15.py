import sys,pathlib
o=(pathlib.Path(sys.argv[1])/'build_integrated_prototype_trial08.py').read_text(encoding='utf-8-sig')
o=o.replace('6DOF_Base_Dshaft_Hex_Adapter_Trial03.step','6DOF_Base_iCL42_Tolerance_Adapter_Trial10.step')
o=o.replace("('6DOF_Motor_Fasteners_Trial07.step','Revised motor mounts and accepted fasteners',()),","('6DOF_Motor_Fasteners_Trial07.step','Revised wrist motor mount and six accepted fasteners',('leaf111','leaf319')), ('6DOF_Upper_Motor_Seat_Reinforcement_Trial09.step','Reinforced upper and 100 to 1 motor seats',()), ('6DOF_Wire_Harness_Trial14.step','Candidate routed harness and gland service panel',()),")
# Remove obsolete single-entry front cover. The revised Trial14 panel is part of the harness group.
o=o.replace(",('Front removable panel with cable gland reserve',cut(box(-122,-115,-107,254,3,101),box(94,-116,-42,24,5,24)))","")
o=o.replace('Robotic_ARM_B1_Integrated_Prototype_Trial08','Robotic_ARM_B1_Integrated_Prototype_Trial15')
o=o.replace("'selectedTrials':[1,2,3,5,7]","'selectedTrials':[1,2,5,7,9,10,14]")
o=o.replace('independent stop, load rating, harness and actual moving clearances require qualification','wire geometry valid individually; port and neutral sleeve layout candidate, bend radius and inter-harness motion clearance, independent stop and load rating require qualification')
exec(o)

