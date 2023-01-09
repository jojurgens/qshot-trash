from __future__ import print_function
import sys
import qshot.qt as qt
from qshot.qt import QtGui,QtCore
from qshot import Path
import qshot.programs.maya.playblast as blast

MAYAWINDOW = qt.mayaWindow()
WINDOW_ID = QtGui.QApplication.desktop().winId()
THUMBDIR = 'C:/qvisten_pipeline/elias/'
PROJECT = r'N:\elias\preproduction\Elias Assets\Assets Norway Filmkameratene\assets\02_movie01\model'

##def getVisibleModelPanels():
##	return [panel for panel in p.mel.getVisiblePanels() \
##		    if panel.startswith('modelPanel')]


def hideWindows():
	windows = p.lsUI(wnd=True)
	for win in windows: # windows[0].windowTitle()
		print(win, win.name())
		#if win.name() not in ('MAYAWINDOW', 'MAYAWINDOW|nexFloatWindow'):
		if win.name() != 'MayaWindow':
			try:
				win.setVisible(False)
			except Exception as err:
				print(err)

def restoreWindows():
	windows = p.lsUI(wnd=True)
	for win in windows:
		win.setVisible(True)

def squareWindow():
	MAYAWINDOW.resize(MAYAWINDOW.height(),MAYAWINDOW.height())

def screenGrab(batch=False, thumbfile=''):
	blast.blastSetup(hud=False)
	filename = p.sceneName().split(PROJECT+'/')[-1].replace('/',';')
	#print p.sceneName(), 'd:/'+filename+'.png'
	p.currentTime(p.currentTime(q=1))
	pixmap = qt.QtGui.QPixmap.grabWindow(WINDOW_ID)
	pixmap.save(thumbfile, 'png')
	dim = MAYAWINDOW.height()
	image = QtGui.QImage(thumbfile)
	pos = MAYAWINDOW.pos()
	copy = image.copy(pos.x()+90, pos.y()+90,
					  MAYAWINDOW.width()-90, MAYAWINDOW.height()-90);
	copy.save(thumbfile)

	if not batch:
		restoreWindows()


def main(startdir):
	THUMBDIR = 'C:/qvisten_pipeline/elias/'+Path(startdir).parent.name
	files = [f for f in Path(startdir).walk() \
	         if f.endswith('.mb') or f.endswith('.ma')]
	i  = 0
	for f in files:
		if len(f.splitall())!=11:
			continue
		#print f
		if 'PLN3' in f:
			# Maya crash bang boom
			# N:/elias/preproduction/Elias Assets/Assets Norway Filmkameratene/assets/03_season02/model/props/PLN3/PLN3_RN.ma
			continue

		f = f.str.replace('\\','/')
##		if i==0:#"0 or i==1 or i==2":
##			i += 1
##			continue

		if 1:#'.mb' in f or '.ma' in f: # f = files[0]
			filename = f.split('/model/')[-1].replace('/',';')
			thumbfile = Path(THUMBDIR, filename+'.png').replace('model;','')
			textfile = Path(THUMBDIR, filename+'.txt')
			print(thumbfile)

			if not thumbfile.exists() and not textfile.exists():
				textfile.write('piss') # so that we dont try to reopen crashy files
				print(f)
				print(thumbfile)
				print()
				typ = ['mayaBinary', 'mayaAscii'][f.lower().endswith('.ma')]
				try:
					p.mel.eval('file -f -prompt 0 -options "v=0" -typ "%s" -o "%s"' % (typ, f))
				except Exception as err:
					continue
				screenGrab(1, thumbfile)
		i += 1
##	windows = p.lsUI(wnd=True)
##	for win in windows:
##		if win.name() != 'MAYAWINDOW':
##			print 'setVisible', win.name()
##			try:
##				win.setVisible(True)
##			except Exception as err:
##				print 'window error:', win.name(). err

if __name__=='__main__':
	squareWindow()
	main(r'N:\elias\preproduction\Elias Assets\Assets Norway Filmkameratene\assets\04_movie02\model')
	main(r'N:\elias\preproduction\Elias Assets\Assets Norway Filmkameratene\assets\01_season01\model')
	main(r'N:\elias\preproduction\Elias Assets\Assets Norway Filmkameratene\assets\02_movie01\model')
	main(r'N:\elias\preproduction\Elias Assets\Assets Norway Filmkameratene\assets\03_season02\model')



# Older version of same thing
# batch run through Maya scenes to create thumbnails
"""
from qshot import Path
asses = []
for ass in Path(r'N:\asset_library\EXTW_rigs\Main Characters').files('*.ma'):
	name = ass.stem.split('_Rig')[0]
	asses.append(['Main Characters', name, ass])
for ass in Path(r'aasset_library\EXTW_rigs\Background Characters').files('*.ma'):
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