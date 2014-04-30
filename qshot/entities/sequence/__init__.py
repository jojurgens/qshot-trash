"""
 
 
from qshot.lib.qpath import Path
asses = []
for ass in Path(r'N:\asset_library\EXTW_rigs\Main Characters').files('*.ma'):
	name = ass.stem.split('_Rig')[0]	
	asses.append(['Main Characters', name, ass])
for ass in Path(r'N:\asset_library\EXTW_rigs\Background Characters').files('*.ma'):
	name = ass.stem.split('_Rig')[0]	
	asses.append(['Background Characters', name, ass])
for ass in Path(r'N:\asset_library\EXTW_rigs\Old School Characters').files('*.ma'):
	name = ass.stem.split('_Rig')[0]	
	asses.append(['Old School Characters', name, ass])
for ass in Path(r'N:\asset_library\EXTW_rigs\Object Characters').files('*.ma'):
	name = ass.stem.split('_Rig')[0]	
	asses.append(['Object Characters', name, ass])
	
print '\t'.join(('Asset Name', 'Description', 'Path Ref', 'Path Root', 'Path Thumbnail'))
	
	
for cat, name, path in asses:
	print '\t'.join((name, cat, path, path.parent, path.parent+name+'.png'))

ASSETS = Path(r'N:\asset_library\EXTW_rigs\Background Characters').files('*.ma')

def getBlastPanel(silent=False): # getBlastPanel()
	panel = p.getPanel(wf=1)
	if 'modelPanel' not in panel:
		panels = [panel for panel in p.mel.getVisiblePanels() if 'modelPanel' in panel]
		if not panels:
			if silent:
				return
			message = 'Could not find a 3d view to use for blasting. Make sure one is visible'
			p.confirmDialog(t='Error', m=message)
			raise Exception(message)
		panel = panels[0]
	return panel
	
def tryToFocusShit():
	p.SCENE.defaultResolution.width.set(1280)
	p.SCENE.defaultResolution.height.set(1280)
	p.mel.SelectAllPolygonGeometry()
	p.mel.setDisplaySmoothness(3)
	p.setFocus(blastPanel)
	p.mel.eval('fitPanel -selected')
	p.SCENE.perspShape.focalLength.set(85)
	p.SCENE.persp.r.set(-4, -15, 0)
	p.viewFit(p.lookThru(blastPanel, q=True), animate=1)
	p.modelEditor(blastPanel, e=True, allObjects=False)
	p.modelEditor(blastPanel, e=True, polymeshes=True)

		
def doBlast(thumbdir = 'N:/asset_library/EXTW_rigs/Background Characters/'):	
	cam = p.SCENE.persp
	p.fileInfo['asset_thumbnail'] = '%s/%s' \
		% (','.join(map(str, (cam.tx.get(),cam.ty.get(),cam.tz.get()))),
		   ','.join(map(str, (cam.tx.get(),cam.ty.get(),cam.tz.get()))) )
	name = 'frogMan'#ASSETS[i-1].stem.split('_Rig')[0]	
	gubbe = p.playblast(startTime=1, 
				endTime=1,
				format='image',
				filename=thumbdir+name,
				viewer=0,
				showOrnaments=0,
				fp=0,
				offScreen=1,
				percent=100,
				widthHeight=(1280,1280),
				compression="png",
				quality=99)
	targetfile = Path(thumbdir+name+'.png')
	if targetfile.exists():
		targetfile.remove()
	Path(thumbdir+name+'.1.png').rename(thumbdir+name+'.png')
	return targetfile
	
	
# i = 0
p.mel.eval('file -f -o "%s"' % ASSETS[i])
i += 1
tryToFocusShit()

doBlast()
"""