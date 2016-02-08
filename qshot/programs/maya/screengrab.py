import sys
import qshot.qt as qt
from qshot.qt import QtGui,QtCore
from qshot import Path
import qshot.programs.maya.playblast as blast

MAYAWINDOW = qt.mayaWindow()
WINDOW_ID = QtGui.QApplication.instance().desktop().winId()
THUMBDIR = 'C:/qvisten_pipeline/elias/'
PROJECT = r'N:\elias\preproduction\Elias Assets\Assets Norway Filmkameratene\assets\02_movie01\model'

##def getVisibleModelPanels():
##	return [panel for panel in p.mel.getVisiblePanels() \
##		    if panel.startswith('modelPanel')]

def hideWindows():
	windows = p.lsUI(wnd=True)
	for win in windows: # windows[0].windowTitle()
		print win, win.name()
		#if win.name() not in ('MAYAWINDOW', 'MAYAWINDOW|nexFloatWindow'):
		if win.name() != 'MayaWindow':
			try:
				win.setVisible(False)
			except Exception as err:
				print err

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
			print thumbfile

			if not thumbfile.exists() and not textfile.exists():
				textfile.write('piss') # so that we dont try to reopen crashy files
				print f
				print thumbfile
				print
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
