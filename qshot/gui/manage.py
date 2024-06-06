# CRASH FUCK:
"""
      GridLoader._loadProgressively Separate thumbnail load                                                                                                  - qshot.gui.LOAD.loadprog                       - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\pages\entity_grid_load.py:242
                               _fnd FIND Version, [['shot_id','is',[59173L,59174L,59175L,59176L,59178L,59180L,, None, None                                   - qshot.api.find                                - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\api\find.py:156
      GridLoader._loadProgressively Delayed load tasks - set entity.tasks='deferred_load'                                                                    - qshot.gui.LOAD.loadprog                       - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\pages\entity_grid_load.py:256
      GridLoader._loadProgressively Fill grid                                                                                                                - qshot.gui.LOAD.loadprog                       - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\pages\entity_grid_load.py:280
      GridLoader._loadProgressively Fill grid DONE - 14 rows: 0.004 sec                                                                                      - qshot.gui.LOAD.loadprog                       - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\pages\entity_grid_load.py:286
      GridLoader._loadProgressively Do tasks                                                                                                                 - qshot.gui.LOAD.loadprog                       - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\pages\entity_grid_load.py:320
             DisplayData.updateRows Update 14 rows                                                                                                           - qshot.gui.LOAD.DisplayData                    - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\qgrid\qgrid3\data.py:295
      GridLoader._loadProgressively Do assets                                                                                                                - qshot.gui.LOAD.loadprog                       - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\pages\entity_grid_load.py:331
             DisplayData.updateRows Update 0 rows                                                                                                            - qshot.gui.LOAD.DisplayData                    - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\qgrid\qgrid3\data.py:295
             DisplayData.updateRows Update 14 rows                                                                                                           - qshot.gui.LOAD.DisplayData                    - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\qgrid\qgrid3\data.py:295
      GridLoader._loadProgressively _loadProgressively Sequence (caller: reloadPageGrid.load >)                                                              - qshot.gui.LOAD.loadprog                       - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\pages\entity_grid_load.py:219
                          get_stuff Sequence {'operator': 'all', 'conditions': [['project_id', 'is', 1476L]]}                                                - qshot.gui.readers.readers                     - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\readers\readers.py:30
                               _fnd FIND Sequence, {op:'all',cond: [['project_id','is',1476L]]}, None, None                                                  - qshot.api.find                                - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\api\find.py:156
                               _fnd FIND CustomColumn, None, [['sequence_id','is',[5057L,5076L,5077L,5053L,5054L,5001L,50, None                              - qshot.api.find                                - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\api\find.py:156
      GridLoader._loadProgressively Delayed load tasks - set entity.tasks='deferred_load'                                                                    - qshot.gui.LOAD.loadprog                       - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\pages\entity_grid_load.py:256
      GridLoader._loadProgressively Fill grid                                                                                                                - qshot.gui.LOAD.loadprog                       - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\pages\entity_grid_load.py:280
      GridLoader._loadProgressively Fill grid DONE - 191 rows: 0.015 sec                                                                                     - qshot.gui.LOAD.loadprog                       - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\pages\entity_grid_load.py:286
      GridLoader._loadProgressively Do tasks                                                                                                                 - qshot.gui.LOAD.loadprog                       - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\pages\entity_grid_load.py:320
             DisplayData.updateRows Update 191 rows                                                                                                          - qshot.gui.LOAD.DisplayData                    - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\qgrid\qgrid3\data.py:295
 Page.afterGridSelectionChangedSlot _after_grid_selection_changed_DATA start

"""

import os, sys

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
import _qshot_bootstrap
import qshot.startup
import qshot.application
import qshot.qt
import qshot.qt.settings as qtsettings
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
		   panel = False,
		   ):
	args = locals().copy()

	# If instances > 1, we're launching multiple Qshot windows
	# simultaneously. Mostly for debugging, and ensuring no stupid globals
	# are causing problems
	instances = _qshot_bootstrap.global_argparse().parse_known_args()[0].instances

	for i in range(instances):
		app, gui = _do_launch(instance=i+1, **args)
		args['splashscreen'] = None
	return app, gui

def _do_launch(parent = None,
			   splashscreen = None,
			   show = True,
			   projectname = '',
			   page = '',
			   errorlogger = '',
			   panel = False,
			   instance = 1
			   ):
	global QSHOT_APP_WINDOW

	if splashscreen is None and 'python' in qshot.EXECUTABLE:
		# must bind QApp to a local variable here, or Qt croaks
		x = _showSplashScreen() # type: ignore

	if not projectname:
		if qshot.EXECUTABLE=='maya':
			# Maya's `project` flag interferes with Qshot's
			projectname = os.getenv('PROJECTNAME', '')
		else:
			projectname = ARGS.project or os.getenv('PROJECTNAME', '')

	page = page or ARGS.page
	if SINGLE_INSTANCE and QSHOT_APP_WINDOW:
		# We normally only allow one instance of the gui
		QSHOT_APP_WINDOW[1].show()
		return QSHOT_APP_WINDOW

	if _qshot_bootstrap._IS_NUKE and panel:
		return _showInNuke()

	qshot.qt._patch_qt_logging()

	if qtsettings.PY2_DUMP_ON_QUIT:
		qtsettings.connectAboutToQuit('qshot', qtsettings.dump_py2_settings)
	elif qtsettings.OVERRIDE_QSETTINGS:
		qtsettings.patchQSettings(autoSave=True)

	if not misc.test_database_connection(parent=None):
		if splashscreen: # meaning, it's running as standalone gui - not inside a dcc
			sys.exit(1)
		return None, None

	if parent is None:
		parent = qshot.qt.getWindowParent()

	# First initialize the application
	app = qshot.application.QshotApp(
		widget = parent,
		id_2018 = (qshot.__id2__, 'QshotWindow'),
		errorlogger = errorlogger
	)

	# Initialize the gui
	if splashscreen:
		main._SPLASHSCREEN = splashscreen
	else:
		from _init_qt import _SplashScreenDummy
		main._SPLASHSCREEN = _SplashScreenDummy()

	# Make sure user has been set before we start building gui
	# This should be done as early as possible in the app's life cycle
	qshot.LoggedInUser._get_user()

	gui = main.QshotWindow(parent, app, projectname, page, instance=instance)
	app.global_config = gui.config_global

	app.window = gui
	gui._build()

	# Show it
	if splashscreen is not None:
		splashscreen.hide()
		splashscreen.deleteLater()

	QSHOT_APP_WINDOW = [app, gui]

	if qshot.database_config().user != 'qshot4_readonly':
		from qshot.startup import save_hostinfo
		save_hostinfo(gui, set_qshot=True)

	if show:
		gui.show()

	if qshot.HOSTNAME != 'stasjon109':
		msg = 'Started QShot %s' % qshot.__version__
		if sys.platform!='win32':
			msg += (' (mac)')

		qshot.report_message(
			msg, 'debug',
			extra_data = {
				'user': qshot.USERNAME,
				'version': qshot.__version__,
				'python': sys.version.split(' ')[0],
			},
		)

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
	# -database mysql://root:a@localhost:3306/qshot4 -log_prints -loglevel DEBUG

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