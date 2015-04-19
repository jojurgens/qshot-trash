""" A few helper scripts for batch adding assets, creating thumbnails, etc"""

# MAYA BATCH THUMBNAIL

##"""
##SKIP = True
##START_AT = 'AH1WSuperCobra.mb'
##sys.path.insert(0, r'C:\qvisten_pipeline\qshot-dev')
##from qshot import Path
##FILES = []
##for f in Path(r'S:\pipeline\resources\MayaRigs').walk():
##	if f.ext in ('.ma','.mb'):
##		if SKIP and f.name!=START_AT:
##			continue
##		SKIP = False
##		print f
##		FILES.append(f)
##"""
##
##
##def bloink(scene='', focalLength=False, startfile=True):
##	if scene:
##		fileType = ['mayaBinary','mayaAscii'][scene.ext=='.ma']
##		p.mel.eval(('file -f -options "v=0" -loadReferenceDepth "none"  '
##		            '-typ "%s" -o "%s"') % (fileType,scene))
##		p.setFocus('modelPanel4')
##		p.mel.switchModelView('persp')
##		p.mel.eval("""
##			modelEditor -edit -grid false  -hud false -displayAppearance "smoothShaded" -displayTextures off
##               		 	-displayLights "default" -allObjects 0 modelPanel4;
##             modelEditor -e -polymeshes 1  -nurbsCurves 1 modelPanel4;""")
##
##
##	p.mel.eval("""
##		$currentPanel= `getPanel -withFocus`;
##		string $panelType = `getPanel -to $currentPanel`;
##		if($panelType=="modelPanel")
##		  {modelEditor -e -grid 0 $currentPanel;}
##		  """)
##	if focalLength:
##		p.mel.eval('setAttr "perspShape.focalLength" 85;')
##
##	path = '%s_qshot_preview' % p.sceneName().splitext()[0]
##	p.mel.eval(('playblast -startTime 0 -endTime 0  -format image -filename "%s" -sequenceTime 0 -clearCache 1 '
##	            '-viewer 0 -showOrnaments 1 -fp 0 -percent 100 -compression "png" -quality 99 -widthHeight 720 720;') % path)
##	if startfile:
##		os.startfile(path + '.0.png')
##
##	"""
##	p.mel.eval('setAttr "perspShape.focalLength" 85;')
##	path = '%s_qshot_gallery1' % p.sceneName().splitext()[0]
##	p.mel.eval(('playblast -startTime 0 -endTime 0  -format image -filename "%s" -sequenceTime 0 -clearCache 1 '
##		'-viewer 0 -showOrnaments 1 -fp 0 -percent 100 -compression "png" -quality 99 -widthHeight 720 720;') % path)
##	os.startfile(path + '.0.png')
##	"""
##
##
##
###Y = 65; len(FILES)
##
##print FILES[Y]
##bloink(startfile=0)
##Y += 1
##bloink(FILES[Y].fslash, True, True)
##
##
##
