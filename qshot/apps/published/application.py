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
qshot.QGRID_ENTITY = False

if __name__=='__main__':
	# Show the splashscreen as early as possible, before importing all of Qshot
	from _qshot_bootstrap import _show_splashscreen
	qapp, _splashscreen = _show_splashscreen('qshot_loader.jpg')
else:
	_splashscreen = None

import qshot.core.application
from qshot.apps.published import __version__
from qshot import Path
import actions
import publish_scratch
import qshot.loggers as loggers
import qshot.lib.helpers as h

_LOGNAME = loggers.get_logname(__file__)
MAYA = 'maya' in sys.executable

class PublishApp(qshot.core.application.Application):
	__id__ = qshot.__id__[0], qshot.__id__[1]+'-QLoad_beta32x'
	_app_id_2018 = ['QLoad', qshot.__id2__]
	__version__ = __version__
	_log = loggers.register_logger(_LOGNAME+'.APP')
	__restarts__= 0
	__name__ = 'qload'

	_preference_defaults = None
	_gui_settings = {
	    'multi_select': True,
	    'show_snapshot_action': False,
	    'show_publish_action': True,
	    'show_new_asset_action': False,
	    'sidebar_show_debug_buttons': False,
	    'sidebar_show_workspace_combo': False}


	def __init__(self, *args, **kwargs):
		super(PublishApp, self).__init__(*args, **kwargs)
		if not self.project:
			self.set_project()
		isinstance(self.gui, qshot.core.application.Gui)

		# Just testing the following to see how it looks - not in use yet.
		# Same code exists on App, AppCommands, CommandManager
		self.cmd = AppCommands(self)

	def _install_commands(self, command_manager=None):
		self._log.debug('')
		# Delay adding commands until we have the gui, since CommandManager is a
		# QObjet instance.This needs to be fixed so that it works when running without gui as well
		if not self.window:
			return#raise RuntimeError('no window')

		self._commands = actions.CommandManager(self.window, self)
		self._commands.something_happened.connect(
		    lambda *x: self._something_happened(*x))


	def set_project(self, project=None, force=False):
		self._log.debug('')
		if project and project is self.project and not force:
			# bug: projectButton.changed is emitted twice
			return
		super(PublishApp, self).set_project(project)
		if self.window:
			self.window.logEntry('set_project',
				                 {'context': '%s/%s' % (self.project['code'],self.project['id'])})
			self._log.info(str(project))
			self.window.sidebar.assetList.load(project['code'])


	def execute_command(self, operation, args=None):
		self._log.info(operation)
		self.window.logEntry('execute '+operation, args)

		if operation == 'integrator_publish':
			self.show_qpublish()

		elif operation=='register_custom_file':
			self.register_custom_file(**args)

		elif operation in self._commands \
		   or operation.startswith('register'):
			if not self.context:
				self.show_warning('Nothing selected')
				return
			### Goddamn hack FUCK - need to add the files to contet as well, in case
			### Context.path is a non-existent dev file and pub file DOES exist
			##self.context.PATHS_HACK_DAMNIT = args['entities']
			return super(PublishApp, self).execute_command(operation,
			                                               {'filepath': self.context.filepath,
			                                                'context': self.context})

		elif operation in ('integrator_open_file', 'integrator_import_file',
		                   'integrator_reference_file', 'integrator_reference_workfile',
		                   'integrator_reference_pubfile', 'integrator_reference_default',
		                   'integrator_launch_file',
		                   'integrator_create_file', 'register_existing_file'):
			# This should have been picked up elsewhere, so if this signal;
			# made it all the way here, something is wrong
			raise FloatingPointError('sdjskjdksjkdjskjd')
		else:
			publish_scratch.APP_execute_command(self, operation, args,
		                                    qshot.core.application.Application)


	def show_qpublish(self):
		import qpublish.qpublish as qp
		widget = qp.QPublish()
		widget.update_publish_plugin_list()
		widget.show()
		self.registry.things['qpublish'].append(weakref.proxy(widget))
		return widget


	def __slots(self): pass

	def _something_happened(self, operation, data):
		print '_something_happened', h.address(self)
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
		                 'integrator_save_as',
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
		                 'shithack_copy_thumbnail'):
			# FIXME: may get two reloads on integrator_create_file/register_workfile
			self.window.fileList.reloadGridFromPage(highlight=1000)


	def _on_assets_created(self, records):
		self._log.debug('')
		self.window.assetList.load(self.project['code'])


	def _death_murder_kill(self, files=False, records=False):
		self._log.debug('')
		if records and qshot.database_config.hostname not in ('localhost','stasjon70'):
			self.gui.show_error('Not using test database')
			return
		if files and self.project['code'] != 'qshot_test_project':
			self.gui.show_error('Only on Qshot Test Project')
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
			self.window.fileList.reloadGridFromPage(highlight=1000)

	def restart(self, pyw='qshot-dev' not in __file__, **swallow):
		raise NotImplemented('restart')
##		self._log.debug('')
##		self.setBusyCursor()
##		#QtCore.QTimer.singleShot(1000, lambda: window.setCursor(Qt.ArrowCursor))
##		#QtGui.QApplication.processEvents() # ok
##		self.window.settingsWrite()
##		if pyw:
##			pyfile = qshot.ROOT_PACKAGE + "/qshot_loader.pyw"
##		else:
##			pyfile = __file__.replace('.pyc','.py')
##		os.startfile(pyfile)
##		sys.exit(0)

	def _reload_app(self):
		import manage
		manage.reload_app(self)


	def register_custom_file(self, **kwargs):
		#self._log.info('')
		files = kwargs['files']
		filestr = "', '".join([Path(f).name for f in files])
		filestr = "%s '%s'" % (['','s'][len(files)>1], filestr)
		message = ("Are you sure you want to register the file%s."
		           "\n\nThe pipeline step will be set to '%s' (select a"
		           " different step in the main file list first to change this)"
		           ) % (filestr.replace('\\','/'), self.app.context.step)
		reply = self.app.gui.show_question(message, 'Register Custom File')
		result = []
		if reply:
			for f in files:
				args =  {'filepath': f,
					     'context': self.app.context}
				x = self.app._commands._execute_command('register_existing_file',
				                                        f, self.app.context)
				result.append(x)
			return result

	# --------------------------------------------------------------------------
	# Just testing the following to see how it looks - not in use yet.
	# Same code exists on App, AppCommands, CommandManager

	def __launch_file(self, *args, **kwargs):
		raise NotImplementedError('launch_file')

	def __open_file(self, *args, **kwargs):
		raise NotImplementedError('open_file')

	def __reference_file(self, *args, **kwargs):
		raise NotImplementedError('reference_file')

	def __reference_workfile(self, *args, **kwargs):
		raise NotImplementedError('reference_workfile')

	def __reference_default(self, *args, **kwargs):
		raise NotImplementedError('reference_default')

	def __reference_pubfile(self, *args, **kwargs):
		raise NotImplementedError('reference_pubfile')

	def __unload_reference(self, *args, **kwargs):
		raise NotImplementedError('unload_reference')

	def __load_reference(self, *args, **kwargs):
		raise NotImplementedError('load_reference')

	def __remove_reference(self, *args, **kwargs):
		raise NotImplementedError('remove_reference')

	def __register_existing_file(self, *args, **kwargs):
		raise NotImplementedError('register_existing_file')

	def __save_snapshot(self, *args, **kwargs):
		raise NotImplementedError('save_snapshot')

	def __publish(self, *args, **kwargs):
		raise NotImplementedError('publish')


class AppCommands(object):
	"""
	Just testing the following to see how it looks - not in use yet.
	Same code exists on App, AppCommands, CommandManager
	"""
	def __init__(self, app):
		self.app = app
		isinstance(self.app, PublishApp)
		self._commands = app._commands

	def _execute_integrator_command(self, operation, filepath=''):
		args =  {'filepath': filepath or self.app.context.filepath,
		         'context': self.app.context}
		return self.app._commands._execute_command(operation, filepath,
		                                           self.app.context)


	def register_custom_file(self, **kwargs):
		#self._log.info('')
		message = ("Are you sure you want to register the file '%s'."
		           "\n\nThe pipeline step will be set to '%s' (select a"
		           " different step in the main file list first to change this)"
		           ) % (kwargs['files'][0].replace('\\','/'), self.app.context.step)
		reply = self.app.gui.show_question(message, 'Register Custom File')
		if reply:
			args =  {'filepath': filepath or self.app.context.filepath,
                     'context': self.app.context}
			return self.app._commands._execute_command(operation, filepath,
			                                           self.app.context)

	def launch_file(self, *args, **kwargs):
		raise NotImplementedError('launch_file')

	def open_file(self, *args, **kwargs):
		raise NotImplementedError('open_file')

	def reference_file(self, *args, **kwargs):
		raise NotImplementedError('reference_file')

	def reference_workfile(self, *args, **kwargs):
		raise NotImplementedError('reference_workfile')

	def reference_default(self, *args, **kwargs):
		raise NotImplementedError('reference_default')

	def reference_pubfile(self, *args, **kwargs):
		raise NotImplementedError('reference_pubfile')

	def unload_reference(self, *args, **kwargs):
		raise NotImplementedError('unload_reference')

	def load_reference(self, *args, **kwargs):
		raise NotImplementedError('load_reference')

	def remove_reference(self, *args, **kwargs):
		raise NotImplementedError('remove_reference')

	def register_existing_file(self, *args, **kwargs):
		raise NotImplementedError('register_existing_file')

	def save_snapshot(self, *args, **kwargs):
		raise NotImplementedError('save_snapshot')

	def publish(self, *args, **kwargs):
		raise NotImplementedError('publish')


def screenGrab(APPX, entities):
	actions.screenGrab(APPX, entities)

def _launch_parented_single_instance(parent):
	"""Used to show QLoad inside Maya (I think)"""
	import time, sys, weakref
	print 'import qshot; qshot.qload()'
	import qshot
	if not parent and 'maya' in sys.executable:
		import qshot.qt
		parent = qshot.qt.mayaWindow

	if not hasattr(parent, '_qload2_app'):
		tm = tm_total = time.time()

		if r'C:\qvisten_pipeline\python\py27-x64' not in sys.path:
			print r"WARNING: Adding r'C:\qvisten_pipeline\python\py27-x64' to sys.path"
			sys.path.append(r'C:\qvisten_pipeline\python\py27-x64')
			sys.path.append(r'C:\qvisten_pipeline\python\py27-x64\PyQt-maya2016')

		from _qshot_bootstrap import _show_splashscreen
		splashscreen = _show_splashscreen('qshot_loader.jpg')

		import qshot.apps.published.application as pub_app
		print 'QLOAD imports {0:.3f} seconds'.format(time.time()-tm)
		tm = time.time()

		appx = pub_app.PublishApp()
		appx.show()

		splashscreen.hide()
		splashscreen.deleteLater()
		parent._qload2_app = weakref.proxy(appx)

		print 'QLOAD build {0:.3f} seconds'.format(time.time()-tm)
		print 'QLOAD total {0:.3f} seconds'.format(time.time()-tm)
	else:
		parent._qload2_app.show()
	return parent._qload2_app
