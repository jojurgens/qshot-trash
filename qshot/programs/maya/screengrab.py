import sys
import qshot.qt as qt
from qshot.qt import QtGui,QtCore
import qshot.programs.maya.playblast as blast

MAYAWINDOW = qt.mayaWindow()
WINDOW_ID = QtGui.QApplication.instance().desktop().winId()
THUMBDIR = 'C:/qvisten_pipeline/'
PROJECT = 'bp_india'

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

def screenGrab(batch=False):
	blast.blastSetup(hud=False)
	filename = p.sceneName().split(PROJECT+'/')[-1].replace('/',';')
	print p.sceneName(), 'd:/'+filename+'.png'
	p.currentTime(p.currentTime(q=1))
	pixmap = qt.QtGui.QPixmap.grabWindow(WINDOW_ID)
	pixmap.save(THUMBDIR+filename+'.png', 'png')
	dim = MAYAWINDOW.height()
	image = QtGui.QImage(THUMBDIR+filename+'.png')
	pos = MAYAWINDOW.pos()
	copy = image.copy(pos.x()+90, pos.y()+90,
					  MAYAWINDOW.width()-90, MAYAWINDOW.height()-90);
	copy.save(THUMBDIR+filename+'.png')

	if not batch:
		restoreWindows()


def main():
	p.mel.eval('file -prompt off')
	squareWindow()
	startdir = r'R:\commercial\BP\bp_india\asset\prop'
	from qshot import Path
	files = [f for f in Path(startdir).walk() if f.endswith('.mb') or f.endswith('.mb')]
	i  = 0
	for f in files:
		print f
		f = f.str.replace('\\','/')
		if i=="0 or i==1 or i==2":
			i += 1
			continue

		if 1:#'.mb' in f or '.ma' in f: # f = files[0]
			filename = f.split('bp_india/')[-1].replace('/',';')
			thumbfile = Path(THUMBDIR+filename+'.png')
			textfile = Path(THUMBDIR+filename+'.txt')
			print thumbfile, thumbfile.exists()

			if not thumbfile.exists() and not textfile.exists():
				typ = ['mayaBinary', 'mayaAscii'][f.lower().endswith('.ma')]
				try:
					p.mel.eval('file -f -options "v=0" -typ "%s" -o "%s"' % (typ, f))
				except Exception as err:
					thumbfile.write(repr(err))
					continue
				screenGrab(1)
		i += 1
##	windows = p.lsUI(wnd=True)
##	for win in windows:
##		if win.name() != 'MAYAWINDOW':
##			print 'setVisible', win.name()
##			try:
##				win.setVisible(True)
##			except Exception as err:
##				print 'window error:', win.name(). err