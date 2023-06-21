from __future__ import print_function, absolute_import
import os, sys
import subprocess

def _showSplashScreen():
	import _qshot_bootstrap
	from _init_qt import show_qshot_splashscreen
	_qapp, _SPLASHSCREEN = show_qshot_splashscreen(applyStyle=_qshot_bootstrap.GUI_STYLE)
	return _qapp, _SPLASHSCREEN

if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	_QAPP, _SPLASHSCREEN = _showSplashScreen()
else:
	_SPLASHSCREEN = None

import _qshot_bootstrap
_parser = _qshot_bootstrap.global_argparse(name='Qshot', experimental=True)
ARGS, _ = _parser.parse_known_args()
del _parser, _

import qshot
import qshot.startup
import qshot.application
import qshot.qt
from qshot.gui import main
from qshot.gui import misc

if ARGS.create_demo_project:
	import qshot.startup
	qshot.startup.create_demo_project()

SINGLE_INSTANCE = not qshot.DEV2022 # allow mutiple instances while debugging in Maya and Nuke
QSHOT_APP_WINDOW = None

def launch(parent = None,
		   splashscreen = None,
		   show = True,
		   projectname = '',
		   page = '',
		   errorlogger = '',
		   panel = False
		   ):
	if splashscreen is None and 'python' in qshot.EXECUTABLE:
		x = _showSplashScreen() # must bind QApp or Qt croaks

	# Run save_hostinfo silently
##	try:
##		subprocess.Popen(
##			'%s %s'% (
##				qshot._PYTHONW,
##				qshot.PACKAGE_ROOT + '/scripts/save_hostinfo.py -qshot_gui',
##			),
##			creationflags=0x08000000,
##			stdout=subprocess.DEVNULL,
##			stderr=subprocess.STDOUT
##		)
##	except Exception as err:
##		print(repr(err))
	#subprocess.Popen(
	#	'%s %s'% (
	#		qshot._PYTHONW,
	#		qshot.PACKAGE_ROOT + '/scripts/save_hostinfo.py -qshot_gui',
	#	),
	#	creationflags=0x08000000,
	#	#stdout=subprocess.DEVNULL,
	#	#stderr=subprocess.STDOUT
	#)

	global QSHOT_APP_WINDOW

	if not projectname:
		if qshot.EXECUTABLE=='maya':
			# Maya's `project` flag interferes with Qshot's
			projectname = os.getenv('PROJECTNAME', '')
		else:
			projectname = ARGS.project or os.getenv('PROJECTNAME', '')
	if not page:
		page = ARGS.page

	if SINGLE_INSTANCE and QSHOT_APP_WINDOW:
		# We normally only allow one instance of the gui
		QSHOT_APP_WINDOW[1].show()
		return QSHOT_APP_WINDOW

	if _qshot_bootstrap._IS_NUKE and panel:
		return _showInNuke()

	qshot.qt._patch_qt_logging()
	qshot.qt._patch_qsettings()

	if not misc.test_database_connection(parent=None):
		if splashscreen: # meaning, it's running as standalone gui - not inside a dcc
			sys.exit(1)
		return None, None

	if parent is None:
		parent = qshot.qt.getWindowParent()

	# First initialize the application
	app = qshot.application.QshotApp(widget=parent,
									 id_2018=(qshot.__id2__, 'QshotWindow'),
									 errorlogger=errorlogger)

	# Initialize the gui
	if splashscreen:
		main._SPLASHSCREEN = splashscreen
	else:
		from _init_qt import _SplashScreenDummy
		main._SPLASHSCREEN = _SplashScreenDummy()

	gui = main.QshotWindow(parent=parent,
						   app=app,
						   projectname=projectname,
						   page=page)
	app.global_config = gui.config_global

	app.window = gui
	gui._build()

	# Show it
	if splashscreen is not None:
		splashscreen.hide()
		splashscreen.deleteLater()

	QSHOT_APP_WINDOW = [app, gui]
	
	from qshot.qt.QtCore import QProcess
	
	##def handleOutput(*x):
	##	print('handleOutput', x)
	##def handleError(*x):
	##	print('handleError', x)
	##def handleFinished(*x):
	##	print('handleFinished', x)
		
	process = QProcess(gui)
	##process.readyRead.connect(handleOutput)
	##process.readyReadStandardError.connect(handleError)
	##process.finished.connect(handleFinished)
	process.start(
		qshot._PYTHON, [qshot.PACKAGE_ROOT + '/scripts/save_hostinfo.py', '-qshot_gui']
	)	
			
	if show:
		gui.show()

	if qshot.HOSTNAME != 'stAsjon109':
		msg = 'Started QShot %s' % qshot.__version__
		if sys.platform!='win32':
			msg += (' (mac)')
		qshot.report_message(msg, 'debug',
							 extra_data={
								 'user': qshot.USERNAME,
								 'version': qshot.__version__,
								 'python': sys.version.split(' ')[0]})

	return app, gui

def _run_with_coverage():
	import coverage
	from qshot import Path
	cov_dir = Path(qshot.PACKAGE_ROOT, 'coverage')
	cov_dir.mkdir()
	cov_dir = str(cov_dir)
	cov = coverage.coverage()
	print('Start Coverage')
	cov.start()

	res = launch()
	print('Stopped application')
	cov.stop()
	print('Generate Coverage report to ' + cov_dir)
	cov.html_report(directory=cov_dir)
	print(cov_dir)
	Path(cov_dir).startfile()



if __name__=='__main__':
	# The gui can be started with sqlite as data source, and optionally with a
	# default project already created. The Sqlite database will be an in-memory
	# database unless path to ``siqlite_file`` is given (use . for the Qshot root folder).

	# -sqlite -sqlite_file . -create_demo_project

	# Override which database to connect to by providing a different MySQL url
	# -database mysql://qshot_user:password@10.1.0.42:3306/qshot5_dev
	# -database mysql://root:a@localhost:3306/qshot4 -log_print -loglevel DEBUG

	# Use the test database
	# -testdb
	if ARGS.coverage:
		_run_with_coverage()
	else:
		launch(None, _SPLASHSCREEN)

	qapp = qshot.qt.QtGui.QApplication.instance()
	sys.exit(qapp.exec_())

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
				print(parentWidget)
				print(parentWidget.layout())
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