##"""
##from qshot import Path

##"""
##
####def dingDong(name)
####	import maya.OpenMaya as api
####	import maya.OpenMayaUI as apiUI
####
####	# Grab the last active 3d viewport (use p.setFocus(modelPanel) to select a specific one)
####	view = apiUI.M3dView.active3dView()
####
####	# read the color buffer from the view, and save the MImage to disk
####	image = api.MImage()
####	view.readColorBuffer(image, True)
####	image.writeToFile('C:/qvisten_pipeline/test.png', 'png')
####"""
##blastPanel = 'modelPanel4'
##def getBlastPanel(silent=False): # getBlastPanel()
##	panel = p.getPanel(wf=1)
##	if 'modelPanel' not in panel:
##		panels = [panel for panel in p.mel.getVisiblePanels() if 'modelPanel' in panel]
##		if not panels:
##			if silent:
##				return
##			message = 'Could not find a 3d view to use for blasting. Make sure one is visible'
##			p.confirmDialog(t='Error', m=message)
##			raise Exception(message)
##		panel = panels[0]
##	return panel
##
##def tryToFocusShit():
##	p.mel.eval('modelEditor -edit -displayAppearance "smoothShaded" -displayTextures off  -displayLights "default" %s;'%blastPanel)
##	p.mel.eval('modelEditor -e -grid  0 %s;'%blastPanel)
##
##	p.SCENE.defaultResolution.width.set(1280)
##	p.SCENE.defaultResolution.height.set(1280)
##	p.mel.SelectAllPolygonGeometry()
##	#p.mel.setDisplaySmoothness(1)
##	p.setFocus(blastPanel)
##	p.mel.eval('fitPanel -selected')
##	p.SCENE.perspShape.focalLength.set(85)
##	p.SCENE.persp.r.set(-4, -15, 0)
##	p.viewFit(p.lookThru(blastPanel, q=True), animate=1)
##	p.modelEditor(blastPanel, e=True, allObjects=False)
##	p.modelEditor(blastPanel, e=True, polymeshes=True, nurbsSurfaces=1)
##
##
##def doBlast(name, thumbdir=''):
##	thumbdir = thumbdir or ROOT
##	p.select(cl=1)
##	cam = p.SCENE.persp
##	p.fileInfo['asset_thumbnail'] = '%s/%s' \
##		% (','.join(map(str, (cam.tx.get(),cam.ty.get(),cam.tz.get()))),
##		   ','.join(map(str, (cam.tx.get(),cam.ty.get(),cam.tz.get()))) )
##	gubbe = p.playblast(startTime=1,
##				endTime=1,
##				format='image',
##				filename=thumbdir+name,
##				viewer=0,
##				showOrnaments=0,
##				fp=0,
##				offScreen=1,
##				percent=100,
##				#widthHeight=(720,720),
##				compression="png",
##				quality=99)
##	targetfile = Path(thumbdir+name+'.png')
##	if targetfile.exists():
##		targetfile.remove()
##	targetfile = Path(thumbdir+name+'.1.png').rename(thumbdir+name+'.png')
##	return targetfile
##
### i = 0
##thumbdir = 'E:/sync/N/kukk/kukk/'
##
##
##doBlast(FILES[i].stem, thumbdir)
##i += 1
##p.mel.eval('file -f -o "%s"' % FILES[i])
##tryToFocusShit()
##doBlast(FILES[i].stem, thumbdir)
##
##
##
##
##
##
##
##"""
### E:/sync/N/kukk/kukk/Set/KurtHouseInt/Bedroom/Bedroom2014.mb

"""
from qshot.sql.model import Asset, Project
kurt = Project.find_one(Project.code=='kurt')
from qshot import Path

import maya.OpenMaya as api
import maya.OpenMayaUI as apiUI

path = Path(p.sceneName())
code = path.stem.replace('_Fg','')
ass = Asset.find(Asset.code==code, Asset.projectname=='kurt')
if not ass:
	ass = Asset(code=code, project=kurt, type='prop', subtype='extracted')
	Asset.session.add(ass)
	print 'NEW ASSET'
else:
	ass = ass['0']

ass.path_ref = path
ass.path_root = path.parent
Asset.commit()

# Grab the last active 3d viewport (use p.setFocus(modelPanel) to select a specific one)
view = apiUI.M3dView.active3dView()

# read the color buffer from the view, and save the MImage to disk
image = api.MImage()
view.readColorBuffer(image, True)
image.writeToFile(r'R:/feature/kurt/F113_kurt/Asset/thumbnails/%s.png'%code, 'png')
"""