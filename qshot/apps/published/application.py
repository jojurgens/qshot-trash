# -*- coding: utf-8-*-
import os,sys,time
import datetime as dt
import weakref
_TM = time.time()
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import qshot
qshot.NO_SPLASHSCREEN = True
qshot.QGRID_ENTITY = False
import _qshot_core
from qshot.apps.published import __version__

def _show_splashscreen():
	QtCore, QtGui, QtWidgets, Qt, qapp = _qshot_core._init_qt()
	_splashscreen  = _qshot_core._show_splashscreen('qshot_loader.jpg')
	return qapp, _splashscreen

if __name__=='__main__':
	qapp, _splashscreen = _show_splashscreen()

import published_window
import context
import actions
import publish_scratch
import qshot.loggers as loggers

def refresh():
	reload(published_window)
	reload(context)
	reload(actions)
	reload(publish_scratch)
	published_window.refresh()

# ------------------------------------------------------------------------------

_LOGNAME = loggers.get_logname(__file__)
MAYA = 'maya' in sys.executable

class PublishApp(_qshot_core.Application):
	__id__ = qshot.__id__[0], qshot.__id__[1]+'-QLoad_beta32'
	__version__ = __version__
	_log = loggers.register_logger(_LOGNAME+'.APP')

	_gui_settings = {
	    'multi_select': True,
	    'sidebar_show_debug_buttons': False,
	    'sidebar_show_workspace_combo': False}


	def __init__(self, *args, **kwargs):
		super(PublishApp, self).__init__(*args, **kwargs)
		if not self.project:
			from qshot.config import default_projects
			self.project = default_projects['default']
		self.THINGS.update({'screenGrabDialog': []})

	def build_gui(self):
		self._log.debug('')
		self.window = published_window.PublishedWindow(self._parent_widget, self)
		self._install_commands()
		self.window._closed.connect(self.shutdown)
		self.window.show()


	def _install_commands(self):
		self._log.debug('')
		# delay adding commands until we have the gui
		if not self.window:
			return
		self._commands = actions.CommandManager(self.window, self)
		self._commands.something_happened.connect(
		    lambda *x: self._something_happened(*x))


	def set_project(self, project):
		self._log.debug('')
		if project is self.project:
			# bug: projectButton.changed is emitted twice
			return
		self.window.logEntry('set_project',
		                     {'context': '%s/%s' % (project['code'],project['id'])})
		super(PublishApp, self).set_project(project)
		self._log.info(str(project))
		self.window.sidebar.assetList.load(project['code'])


	def execute_command(self, operation, args=None):
		self._log.info(operation)
		self.window.logEntry('execute '+operation, args)

		if operation == 'integrator_publish':
			self.show_qpublish()
			return

		if operation in self._commands._commands\
		   or operation.startswith('register'):
			if not self.context:
				self.show_warning('Nothing selected')
				return
			return super(PublishApp, self).execute_command(operation,
			                                               {'filepath': self.context.filepath,
			                                                'context': self.context})

		if operation in ('integrator_open_file', 'integrator_import_file',
		                 'integrator_reference_file', 'integrator_reference_workfile',
		                 'integrator_reference_pubfile', 'integrator_reference_default',
		                 'integrator_launch_file',
		                 'integrator_create_file', 'register_existing_file'):
			# This should have been picked up elsewhere, so if thiis signal;
			# made it all the way here, something is wrong
			raise FloatingPointError('sdjskjdksjkdjskjd')
		publish_scratch.APP_execute_command(self, operation, args, _qshot_core.Application)


	def show_qpublish(self):
		import qpublish.qpublish as qp
		reload (qp)
		widget = qp.QPublish()
		widget.update_publish_plugin_list()
		widget.show()
		self.THINGS.setdefault('qpublish', [])
		self.THINGS['qpublish'].append(weakref.proxy(widget))
		return widget


	def __slots(self): pass

	def _something_happened(self, operation, data):
		window = self.window
		if operation!='log':
			self._log.debug(operation)

		if operation=='integrator_save_snapshot-START':
			window._toolBar._busySpinnner.show()
			window._toolBar._actions['integrator_save_snapshot'].setDisabled(True)
			# damnit, cant get that stupid spinner widget to show
			##from qshot.qt import QtGui
			##QtGui.QApplication.processEvents()
			window.SAVING_SNAPSHOT_DONT_ENABLE_BUTTON = True



		if operation=='integrator_save_snapshot':
			window._toolBar._busySpinnner.hide()
			window._toolBar._busySpinnner.setVisible(False)
			window._toolBar._actions['integrator_save_snapshot'].setDisabled(False)
			del(window.SAVING_SNAPSHOT_DONT_ENABLE_BUTTON)


		# hackbang because of silly scratch module
		if operation == 'log':
			self.window.logEntry(data.pop('operation'), data)
			return
		self.window.logEntry(operation, data)
		if operation in ('integrator_create_file',
		                 'integrator_open_file',
		                 'register_workfile',
		                 'register_existing_file',
		                 'integrator_save_snapshot',
		                 'integrator_create_thumbnail',
		                 'integrator_reference_file',
		                 'integrator_reference_workfile',
		                 'integrator_reference_default',
		                 'integrator_reference_pubfile',
		                 'integrator_unload_reference',
		                 'integrator_load_reference',
		                 'integrator_remove_reference',
		                 '',
		                 ''):
			# may get two reloads on integrator_create_file/register_workfile
			self.window.fileList.reloadGridFromPage(highlight=1000)


	def assets_created(self, records):
		self._log.debug('')
		self.window.assetList.load(self.project['code'])


	def _death_murder_kill(self, files=False, records=False):
		self._log.debug('')
		import database_config
		if records and database_config.mysql_hostname not in ('localhost','stasjon70'):
			self.show_error('Not using test database')
			return
		if files and self.project['code'] != 'qshot_test_project':
			self.show_error('Only on Qshot Test Project')
			return

		reply = self.show_question(("This will delete EVERYTHING!\n"
		                            "If you fuck up, you can go shoot yourself"),
		                           'Are you serious?', default_yes=False)
		if reply:
			if records:
				import qshot.api
				import qshot.sql.session
				qshot.sql.session.SESSION.close_all()
				for table in ('x_publishevent_projectfile', 'x_projectfile_self', 'x_asset_projectfile',
				              'x_asset_publishevent', 'projectfile','publishevent',):
					print  'TRUNCATE TABLE `qshot4.%s`;' % table
					qshot.api.execute('TRUNCATE TABLE `%s`;' % table, _kdowbfpo2bfol='ejdieje0wjeo')
			if files:
				for f in Path(r'S:\pipeline\test_projects\qshot_test_project\asset').walk():
					try:
						f.remove()
						print 'Deleted', f
					except:
						print 'Not deleted:',f


	def reload(self, **args):
		if args['what'] == 'filelist':
			self.window.fileList.reloadGrid(highlight=1000)

	def restart(self, pyw='qshot-dev' not in __file__, **swallow):
		self._log.debug('')
		self.setBusyCursor()
		#QtCore.QTimer.singleShot(1000, lambda: window.setCursor(Qt.ArrowCursor))
		#QtGui.QApplication.processEvents() # ok
		self.window.settingsWrite()
		if pyw:
			pyfile = qshot.ROOT_PACKAGE + "/qshot_loader.pyw"
		else:
			pyfile = __file__.replace('.pyc','.py')
		os.startfile(pyfile)
		sys.exit(0)


def screenGrab(APP, entities):
	reload(actions)
	actions.screenGrab(APP, entities)

def _launch_parented_single_instance(parent):
	import time, sys, weakref
	print 'import qshot; qshot.qload()'
	import qshot
	if not parent and 'maya' in sys.executable:
		import qshot.qt
		parent = qshot.qt.mayaWindow

	if not hasattr(parent, '_qload2_app'):
		tm = tm_total = time.time()
		qshot.NO_SPLASHSCREEN = True

		if r'C:\qvisten_pipeline\python\py27-x64' not in sys.path:
			print r"WARNING: Adding r'C:\qvisten_pipeline\python\py27-x64' to sys.path"
			sys.path.append(r'C:\qvisten_pipeline\python\py27-x64')
			sys.path.append(r'C:\qvisten_pipeline\python\py27-x64\PyQt-maya2016')

		import _qshot_core
		splashscreen  = _qshot_core._show_splashscreen('qshot_loader.jpg')

		import qshot.apps.published.application as pub_app
		print 'QLOAD imports',round(time.time()-tm, 3)
		tm = time.time()

		app = pub_app.PublishApp()
		app.show()

		splashscreen.hide()
		splashscreen.deleteLater()
		parent._qload2_app = weakref.proxy(app)

		print 'QLOAD build',round(time.time()-tm, 3)
		print 'QLOAD total',round(time.time()-tm_total, 3)
	else:
		parent._qload2_app.show()
	return parent._qload2_app

"""
import sys
sys.path.insert(0, r'c:\qvisten_pipeline\qshot_testing\qshot_3_0_pyside2')
sys.path.insert(1, r'c:\qvisten_pipeline\python\py27-x64')
import wing
import qshot.apps.published.application as qload
qload.refresh()

app = qload.PublishApp()
app.show()

import _qshot_core
_qshot_core.QT_VERSION = 'PySide2'
"""



if __name__=='__main__':
	app = PublishApp()
	app.show()
	if _splashscreen:
		_splashscreen.hide()
		_splashscreen.deleteLater()
	print 'Showed Publish window in %s seconds' % round(time.time()-_TM, 3)
	app.exec_()