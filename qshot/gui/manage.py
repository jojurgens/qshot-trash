import os, sys

if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

	import _qshot_bootstrap
	parser = _qshot_bootstrap.global_argparse(name='Qshot', experimental=True)
	ARSE = parser.parse_args()

	from _init_qt import _show_splashscreen
	_qapp, _splashscreen = _show_splashscreen()
else:
	import _qshot_bootstrap
	ARSE = _qshot_bootstrap.global_argparse(parse=True, name='Qshot', experimental=True)
	_splashscreen = None

import _qshot_bootstrap
import qshot
import qshot.startup
import qshot.application
import qshot.qt
import main
import misc

if ARSE.create_demo_project:
	import qshot.startup
	qshot.startup.create_demo_project()

def launch(parent=None, splashscreen=None, show=True,
		   project='', errorlogger='', panel=False):
	if _qshot_bootstrap._IS_NUKE and panel:
		return _showInNuke()

	qshot.qt._patch_qsettings()

	if not misc.test_database_connection('noparent'):
		return None, None

	if parent is None:
		parent = qshot.qt.getWindowParent()

	# First initialize the application
	appi = qshot.application.QshotApp(widget=parent,
	                                  id_2018=(qshot.__id2__, 'QshotWindow'),
	                                  errorlogger=errorlogger)

	# Initialize the gui
	gui = main.QshotWindow(parent=parent, app=appi)
	appi.global_config = gui.config_global

	appi.window = gui
	#if _qshot_bootstrap.WINDOW_APP_GUI_REFACTOR:
	#	gui.window = gui
	#	appi.gui = gui
	gui._build()

	# Show it
	if splashscreen is not None:
		splashscreen.hide()
		splashscreen.deleteLater()

	if _qshot_bootstrap._IS_NUKE:
		return gui
	else:
		if show:
			gui.show()
		qshot.report_message('Started Qshot %s' % qshot.__version__, 'debug')
		return appi, gui


if __name__=='__main__':
	launch(None, _splashscreen)
	sys.exit(_qapp.exec_())

# -----------------------------------------------------------------------------
# Experiments...

def _showInNuke():
	# Show as docked panel in Nuke
	# FixMe: If closing panel and then reopening, Nuke goes bye bye
	"""
	sys.path.append(r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-master')
	sys.path.append(r'S:\pipeline\qscripts\vendor3\nuke')
	#from qshot import wing; wing()
	import qshot.gui.manage as qsm
	reload(qsm)
	qsm.launch(panel=True)
	"""
	import PySide2.QtCore as QtCore
	import PySide2.QtWidgets as QtGui
	import nuke
	from nukescripts import panels

	class QshotWidget(QtGui.QWidget):
		shown = False
		def __init__(self, parent=None):
			QtGui.QWidget.__init__(self, parent)

			self.window = launch(self)

			self.window.gui.makeMinimalGui()
			#self.window.setProject(os.getenv('PROJECTNAME', 'heltsuper'))
			#self.window.setPage('Shot')

			layout = QtGui.QVBoxLayout(self)
			self.setLayout(layout)
			layout.addWidget(self.window.centralWidget())

			self.setContentsMargins(0,0,0,0)
			layout.setContentsMargins(0,0,0,0)

		def showEvent(self, event):
			'''brute force - there may or may not be side effects
			http://community.foundry.com/discuss/topic/103358'''
			if QshotWidget.shown:
				return
			QshotWidget.shown = True
			p = self
			while True:
				parentWidget = p.parentWidget()
				print parentWidget
				print parentWidget.layout()
				try:
					parentWidget.layout().setContentsMargins(0,0,0,0)
				except:
					break
				p = parentWidget

	class QshotPanel(QtGui.QWidget):
		def createPanel(self):
			pane = nuke.getPaneFor("example.test.panel")
			panels.registerWidgetAsPanel(widget='nuke.NUKE_QSHOT_PANEL',
										 name='Qshot',
										 id="example.test.panel",
										 create=True).addToPane(pane)

	nuke.NUKE_QSHOT_PANEL = QshotWidget
	mp = QshotPanel()
	mp.createPanel()
	#qshot_gui.hide()
	#qshot_gui.gui.makeMinimalGui()
	return mp
##	else:
##		gui = launch()
##		return gui

# https://stackoverflow.com/questions/33563031/dockable-gui-in-maya-with-pyside-clean-up

# Houdini
"""
import sys
if r'c:\qvisten_pipeline\qshot-dev' not in sys.path:
    sys.path.append(r'c:\qvisten_pipeline\qshot-dev')

import qshot
qshot.refresh()
import qshot.gui.manage as qsm
qshot_app, qshot_gui = qsm.launch(show=True)
"""

# Show as docked panel in Maya
"""
import qshot
qshot.wing()

import qshot.gui.manage as manage
reload(manage)
qshotApp, qshotWindow = manage.launch()
qshotWindow.centralWidget()

from shiboken2 import wrapInstance
from qshot.qt import QtGui, QtCore
from maya import OpenMayaUI as OpenMayaUI
from maya.app.general.mayaMixin import MayaQWidgetDockableMixin

class Window(MayaQWidgetDockableMixin, QtGui.QWidget):
    def __init__(self, parent = None):
        super(self.__class__, self).__init__(parent = parent)
        mayaMainWindowPtr = OpenMayaUI.MQtUtil.mainWindow()
        self.mayaMainWindow = wrapInstance(long(mayaMainWindowPtr), QtGui.QWidget)
        self.setWindowFlags(QtCore.Qt.Window)

        #if m.gui('myTool', q = True, ex = True):
        #    m.deleteUI('myTool')

        #self.setObjectName('myTool2')
        self.setWindowTitle('Qshot')
        #self.resize(200, 200)

        #self.myButton = QtGui.QPushButton('TEMP')

        self.mainLayout = QtGui.QVBoxLayout()
        ##self.mainLayout.addWidget(self.myButton)
        self.setLayout(self.mainLayout)
        self.mainLayout.addWidget(qshotWindow.centralWidget())
        qshotWindow.hide()
        self.setContentsMargins(0,0,0,0)
        self.mainLayout.setContentsMargins(0,0,0,0)

    def dockCloseEventTriggered(self):
        self.deleteLater()

    def run(self):
        self.show(dockable = True)

myWin = Window()
myWin.run()
"""