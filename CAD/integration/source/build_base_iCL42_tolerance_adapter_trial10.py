import sys,pathlib,itertools
src=(pathlib.Path(sys.argv[1])/'build_base_Dshaft_hex_adapter_trial03.py').read_text(encoding='utf-8-sig')
# Reuse original measured pulley/hex geometry but change the aperture to meet the documented iCL42 tolerance envelope.
exec(src.split('results={')[0].replace('box(C-5,-1.95,4.4,10,7,19)','box(C-5,-2.15,4.4,10,7.3,19)'))
# Worst candidate manufactured adapter aperture (5.10�.025 diameter, flat offset2.15�.025).
minimum_bore=BRepAlgoAPI_Common(cyl(C,0,4.5,5.075/2,18.5),box(C-5,-2.125,4.4,10,7.3,19)).Shape()
minimum_adapter=cut(fuse(hexbody,collar),minimum_bore);minimum_adapter=cut(minimum_adapter,cyl(C,-8.1,20.775,1.25,6.25,gp_Dir(0,1,0)))
checks=[]
for dia,across,proj in itertools.product([4.988,5.0],[4.4,4.6],[23,25]):
 flat=across-dia/2
 s=BRepAlgoAPI_Common(cyl(C,0,29.21-proj,dia/2,proj),box(C-6,-flat,29.21-proj-.1,12,8,proj+.2)).Shape()
 checks.append({'diameterMm':dia,'DacrossMm':across,'flatOffsetMm':flat,'shaftProjectionMm':proj,'tipZMm':29.21-proj,'overlapMinimumAdapterMm3':common_volume(minimum_adapter,s),'overlapPulleyMm3':common_volume(pulley,s)})
print('tolerance corners',checks,flush=True)
nd=TDocStd_Document(Ext('MDTV-XCAF'));t=XCAFDoc_DocumentTool.ShapeTool_s(nd.Main());root=t.NewShape();setnm(root,'Base D shaft vendor tolerance correction Trial10')
for n,sh in [('5.10mm D-bore adapter, flat 2.15mm',adapter),('M3x6 adjustable set screw envelope',screw)]:
 lab=t.AddShape(sh,False,False);setnm(lab,n);i=t.AddComponent(root,lab,TopLoc_Location());setnm(i,n)
t.UpdateAssemblies();wr=STEPCAFControl_Writer();wr.SetNameMode(True);assert wr.Transfer(nd,STEPControl_AsIs);out=dir/'6DOF_Base_iCL42_Tolerance_Adapter_Trial10.step';assert wr.Write(str(out))==IFSelect_RetDone
report={'vendorDrawing':'StepperOnline iCL42-06 A3446 https://files.omc-stepperonline.com/iCL42-06_Full_Datasheet.pdf','candidateDiameterRangeMm':[4.988,5.0],'candidateDacrossRangeMm':[4.4,4.6],'candidateProjectionRangeMm':[23,25],'boreDiameterNominalMm':5.10,'boreFlatNominalMm':2.15,'assumedMachiningToleranceMm':.025,'minBoreDiameterMm':5.075,'minFlatOffsetMm':2.125,'maxShaftFlatMm':2.106,'minimumFlatMarginMm':.019,'fullToleranceChecks':checks,'adapterPulleyOverlapMm3':common_volume(adapter,pulley),'adapterValid':BRepCheck_Analyzer(adapter).IsValid(),'note':'Tolerance corner CAD screening only; intended adjustable set screw contact after tightening, torque/backlash, actual machining/runout, supplier and physical assembly tests pending.'}
(dir/'6DOF_Base_iCL42_Tolerance_Adapter_Trial10.fit.json').write_text(json.dumps(report,indent=2));print('WROTE',out,flush=True)

