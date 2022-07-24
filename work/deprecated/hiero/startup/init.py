from __future__ import print_function
print("HIERO INIT", __file__)
import os, sys, socket
if socket.gethostname().lower() in ('knut','stasjon70'):
	sys.path.append(r'C:\qvisten_pipeline\qshot-dev')
else:
	sys.path.append(r'C:\qvisten_pipeline\qshot_alpha')

def setupQmenu():
	from PySide.QtGui import QIcon, QPixmap, QAction, QKeySequence
	import hiero
	mb = hiero.ui.menuBar()
	m = mb.addMenu('Qmenu')

##	qshotIcon = QIcon()
##	qshotIcon.addPixmap(QPixmap(r"C:\qvisten_pipeline\qshot-dev\icons\icons\film\clapper_blue.png"))
##	qshotAction = QAction(qshotIcon, 'Qshot Debug...', None)
##	qshotAction.triggered.connect(lambda *x: qshot(True))
##	m.qshotPanelAction = qshotAction
##	m.addAction(m.qshotPanelAction)

	qshotIcon = QIcon()
	qshotIcon.addPixmap(QPixmap(r"C:\qvisten_pipeline\qshot_beta\icons\icons\film\clapper_blue.png"))
	qshotAction = QAction(qshotIcon, 'Qshot', None)
	qshotAction.triggered.connect(lambda *x: qshot_pyside(False))
	qshotAction.setShortcut(QKeySequence('Alt+Q'))
	m.qshotPanelAction = qshotAction
	m.addAction(m.qshotPanelAction)

##	qshotIcon = QIcon()
##	qshotIcon.addPixmap(QPixmap(r"C:\qvisten_pipeline\qshot_beta\icons\icons\film\clapper_red.png"))
##	qshotAction = QAction(qshotIcon, 'Qshot Window...', None)
##	qshotAction.triggered.connect(qshot)
##	m.qshotAction = qshotAction
##	m.addAction(m.qshotAction)

##	qshotIcon = QIcon()
##	qshotIcon.addPixmap(QPixmap(r"C:\qvisten_pipeline\qshot_beta\icons\icons\film\clapper_blue.png"))
##	qshotAction = QAction(qshotIcon, 'Qshasdasdot...', None)
##	qshotAction.triggered.connect(qshot)
##	m.addAction(qshotAction, 'Qshot...', None)
##	print m, qshotAction


def qshot(wingdb=False):
	if wingdb:
		import qshot.programs.hiero.wing
	import qshot.programs.hiero.hiero_qshot as 	hiero_qshot
	hiero_qshot.main()

def qshot_pyside(wingdb=False):
	if wingdb:
		import qshot.programs.hiero.wing
	import qshot.programs.hiero.hiero_qshot_pyside as hiero_qshot
	gui = hiero_qshot.main()
	return gui

setupQmenu()

try:
	import qshot.programs.hiero.commands as cmd
	cmd._add_to_globals()
except:
	pass

try:
	from PySide import QtGui
	for w in QtGui.QApplication.allWidgets():
		if isinstance(w, QtGui.QMenu):
			w.setTearOffEnabled(True)
except:
	pass