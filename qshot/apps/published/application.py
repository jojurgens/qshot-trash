# -*- coding: utf-8-*-
import os,sys,time
import datetime as dt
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
import _qshot_core
from qshot.apps.published import __version__

def _show_splashscreen():
	x,y,z, qapp = _qshot_core._init_qt()
	del(x,y,z)
	_splashscreen  = _qshot_core._show_splashscreen('qshot_loader.jpg')
	return qapp, _splashscreen

if __name__=='__main__':
	qapp, _splashscreen = _show_splashscreen()

import published_window
import context
import actions
import publish_scratch
import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)

MAYA = 'maya' in sys.executable

class PublishApp(_qshot_core.Application):
	__id__ = qshot.__id__[0], qshot.__id__[1]+'-PublishedWindow3'
	__version__ = __version__
	_log = loggers.register_logger(_LOGNAME+'.APP')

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
		#self.set_context(None, project)
		#self.window.logEntry('set_project', {})
		self.window.assetList.load(project['code'])


##		{
##			'integrator_open_file': self._open_file,
##			'integrator_launch_file': self._launch_file,
##			'integrator_create_file': self._create_file,
##			'integrator_save_snapshot': self._save_snapshot,
##			'register_default_file': self._register_file,
##			'register_existing_file': self._register_file,
##			'integrator_reference_file': self._reference_file,
##		}

##	def __db_commands(self): pass
##
##	def create_assets(self, x): pass
##	def create_sequences(self, x): pass
##	def create_shots(self, x): pass
##	def create_task(): pass
##	def update_note(): pass
##	def create_note(): pass
##	def add_reply(): pass
##	def add_note_attachment(): pass
##	def link_asset_to_shot(): pass
##	def link_shot_to_asset(): pass
##
##	def __file_commands(self): pass
##	def create_parent(self, context, path=''): pass
##	def open_parent(self, context, path=''): pass
##	def launch_file(self, context, path=''): pass
##	def create_file(self, context, path=''): pass
##	def open_file(self, context, path=''): pass
##	def reference_file(self, context, path=''): pass
##	def import_file(self, context, path=''): pass
##	def save_snapshot(self, context, path=''): pass
##	def register_default_file(self, context, path=''): pass
##	def register_existing_file(self, context, path=''): pass
##	def update_thumbnail(self, context, path=''): pass

	def execute_command(self, operation, args=None):
		self._log.info(operation)
		self.window.logEntry('execute '+operation, args)
		if operation in self._commands._commands\
		   or operation.startswith('register'):
			if not self.context:
				self.show_warning('Nothing selected')
				return
			return super(PublishApp, self).execute_command(operation,
			                                               {'filepath': self.context.filepath,
			                                                'context': self.context})
		if operation in ('integrator_open_file', 'integrator_import_file',
		                 'integrator_reference_file', 'integrator_launch_file',
		                 'integrator_create_file', 'register_existing_file'):
			raise FloatingPointError('sdjskjdksjkdjskjd')

		reload(publish_scratch)
		publish_scratch.APP_execute_command(self, operation, args, _qshot_core.Application)


	def __slots(self): pass
	def _something_happened(self, operation, data):
		self._log.debug(operation)
		# hackbang because of silly scratch module
		if operation == 'log':
			self.window.logEntry(data.pop('operation'), data)
			return
		self.window.logEntry(operation, data)
		if operation in ('integrator_create_file',
		                 'register_workfile',
		                 'register_existing_file',
		                 'integrator_save_snapshot',
		                 'integrator_create_thumbnail'):
			# may get two reloads on integrator_create_file/register_workfile
			self.window.fileList.reloadGrid(highlight=1000)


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

if __name__=='__main__':
	app = PublishApp()
	app.show()
##	app2 = PublishApp(engine=app.engine)
##	app2.show()
	if _splashscreen:
		_splashscreen.hide()
		_splashscreen.deleteLater()
	print 'Showed Publish window in %s seconds' % round(time.time()-_TM, 3)
	app.exec_()

	#qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	#sys.exit(QtGui.QApplication.instance().exec_())