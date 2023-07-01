# -*- coding: utf-8-*-
from __future__ import division, print_function

import os, sys, time
import datetime as dt
import weakref
import json
_TM = time.time()
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import qshot
from qshot.qsix import basestring, unicode, long
qshot._QGRID_ENTITY = False

if __name__=='__main__':
	# Show the splashscreen as early as possible, before importing all of Qshot
	from _qshot_bootstrap import _show_splashscreen
	qapp, _splashscreen = _show_splashscreen('qshot_loader.jpg')
else:
	_splashscreen = None

from qshot import api
import qshot.core.gui
import qshot.core.preferences
from qload import __version__
from qshot import Path
from qshot import loggers
import qshot.lib.helpers as h
import qshot.sql.helpers as sqh

from . import constants as c
from .context import Context
from . import actions
from . import publish_scratch
from . import actions
from . import load_2020
from . import load as load_2023

from .gui import sidebar
if 0:
	from . import paths

from qshot.gui.readers import task as readtasks

MAYA = 'maya' in sys.executable

class QloadApp(object):
	__id__ = ['QLoad', __version__]
	id_2018 = __id__ # compatibility hack

	_log = loggers.getLogger(__name__+'.QloadApp')
	#__restarts__= 0
	#__name__ = 'QLoad'

	_preference_defaults = qshot.core.Application._preference_defaults.copy()
	_preference_defaults.update({'pref_from_QloadApp': 'barf'})

	_gui_settings = {
	    'multi_select': True,
	    'show_snapshot_action': False,
	    'show_publish_action': True,
	    'show_new_asset_action': False,
	    'sidebar_show_debug_buttons': False,
	    'sidebar_show_workspace_combo': False,
		'show_quicklinks': False,
		'grouping': ''
	}


	def __init__(self,
	             project = '', # type: api.ProjectEntity | api.cache.ProjectCache2 | dict | str | int
				 overrides = None, # type: dict # was used with old App, reimplement?
	             save_prefs_to_db = False
				 ):
		defaults = getattr(self, '_preference_defaults', {})
		self.preferences2018 = self._cls_preferences(
			self, defaults, save_prefs_to_db) # type: prefs.Preferences

		self.window = None
		self._commands = {}
		self.context = None
		self._children = []

		if not GET_RID_OF_OLD_GUI_CRAP_CLASS:
			from qshot.core.gui import Gui
			self.gui = Gui(self)
			self.WINDOW = self.gui.window
			self.WINDOW = None # type: PublishedWindow | None
		else:
			self.WINDOW = None # type: PublishedWindow | None
		self._install_commands()

		if project:
			self.set_project(project)
		else:
			self.project = None

		isinstance(self.preferences2018, QloadPreferences)
		self.megaRefactor = {
			'entities': None,
			'steps': None,
			'hide_missing': False,
			'published_only': False
		}
		self.api = QloadApi()
		self.api.APP = self

	def set_project(self,
					project=None, # type: api.ProjectEntity | api.cache.ProjectCache2 | dict | str | int
					force=False):
		self._log.debug('')
		if project and project is getattr(self, 'project', None) and not force:
			# bug: projectButton.changed is emitted twice
			return
		from qshot.api import Entity, cache
		if isinstance(project, (api.Entity, api.cache.CachedEntity)):
			self.project = project
		elif isinstance(project, (dict, basestring, int, long)):
			self.project = qshot.api.cache.ProjectCache2.get(project)
		else:
			self.project = project # type: dict # not sure, but avoid typehint warnings

		if self.window:
			self.window.logEntry('set_project',
				                 {'context': '%s/%s' % (self.project['code'],self.project['id'])})
			self._log.info(str(project))
			self.window.setProject(project)
			self.window.sidebar.setProject(project)

	def set_context(self, *args, **kwargs):
		if args==(None,) and not kwargs:
			self.context = None
		else:
			self.context = self.get_context(*args, **kwargs)
		return self.context

	def get_context(self,
					entities           = None,
					current_entities   = None,
					project            = None,
					tasks              = None,
					current_tasks      = None,
					variations         = None,
					current_variations = None,
					versions           = None,
					current_version    = None,
					steps              = None,
					paths              = None,
					**swallow):
		if entities and not current_entities:
			current_entities = [entities[0]]
		if current_entities and not project:
			project = current_entities[0]['project']
		args = {k: v for k, v in locals().items() if k not in ('self', 'swallow')}
		args.update(**swallow)
		context = Context(**args)
		return context

	def update_context(self, **kwargs):
		self.context._context_update(**kwargs)

	def connect(self, child):
		"""
		Children may connect themselves to the app, in order to recieve the
		context each time it is changed.
		"""
		if child not in self._children:
			self._log.debug('Connected child %s to app' % child)
			self._children.append(child)
		return self
	_app_connect = lambda slf, *x: slf.connect(*x)

	def register_widget(self, objectName, widget, *x, **xx):
		self.connect(widget)

	def _install_commands(self, command_manager=None, qt_parent=None):
		self._log.debug('')
		# Delay adding commands until we have the gui, since CommandManager is a
		# QObjet instance.This needs to be fixed so that it works when running without gui as well
		if not self.window and not qt_parent:
			return

		if command_manager:
			self._commands = command_manager
		else:
			self._commands = actions.CommandManager(self.window or qt_parent, self)
		self._commands.something_happened.connect(
		    lambda *x: self._something_happened(*x))

	def megaRefactorMethod(self, what, args):
		if what=='reload20298':
			files = self.api.get_files(**self.megaRefactor)
			self.WINDOW.mainTab.loadShit_DoLoadHoHey(files)
			return

		#if what=='refresh_context':
		#	return

		load = False
		#entities, steps = args.get('entities'), args.get('steps')

		if what=='set_gui_option':
			if 'grouping' in args:
				self._gui_settings['grouping'] = args.pop('grouping')
			self.megaRefactor.update(args)
			load = True
		elif what=='entitiesSelected':
			entities = args.get('entities')
			if not entities or entities[0] in ('Favorites', 'Recent', 'References'):
				self.megaRefactor['entities'] = entities
				files = self.api.get_files(**self.megaRefactor)
				self.WINDOW.mainTab.loadShit_DoLoadHoHey([])
			else:
				entities = args.get('entities')
				if entities != self.megaRefactor['entities']:
					if entities:
						print('Entities changed: ' + ', '.join(sorted([x['code'] for x in entities])))
					else:
						print('Entities changed: None')
					self.megaRefactor['entities'] = entities
					self.loadTasks(entities)
					load = True
				else:
					print('Entities not changed')

		elif what=='tasksSelected':
			if not hasattr(self, '_blockWhileLoadingTasks_uglyHack'):
				steps = [x['step'] for x in args['tasks']]
				if steps != self.megaRefactor['steps']:
					#print('Steps changed: ' + ', '.join(steps))
					self.megaRefactor['steps'] = steps
					load = True
				#else:
				#	print('Steps not changed')

		if load:
			entities = self.megaRefactor['entities']
			if not entities:
				self.currentEntity = None
				self.WINDOW.mainTab.loadShit_DoLoadHoHey([])
			else:
				self.currentEntity = entities[0]

				files = self.api.get_files(**self.megaRefactor)
				self.set_context(entities, steps=self.megaRefactor['steps'])
				self.WINDOW.mainTab.loadShit_DoLoadHoHey(
					files, self._gui_settings['grouping']
				)
				actions._set_actions_enable(self.WINDOW, None, [c.OPEN_FILE])

			# Set context debug text in gui
			##self.WINDOW._afterSetContext()

	def loadTasks(self, entities):
		taskGrid = self.window.sidebar.taskListWidget.grid
		if not entities:
			taskGrid.clear()

		tasks = [t for t in self.api.fetch_tasks(entities) if t['step']!='design']
		selectedSteps = taskGrid.selectedData()
		selectedSteps = [x['id'] for x in selectedSteps
						 if x['step']!='design']
		#taskGrid.VIEW.blockSignals(True)
		self._blockWhileLoadingTasks_uglyHack = True
		taskGrid._loadGrid(tasks, slectRows=selectedSteps)
		del self._blockWhileLoadingTasks_uglyHack

	def execute_command(self, operation, args=None):
		self._log.info(operation)
		if args is None:
			args = {} # breakpoint 2018-09-14
		if self.window:
			self.window.logEntry('execute '+operation, args)

		#elif operation=='register_custom_file':
		#	self.register_custom_file(**args)

		if operation=='reloadAfterSettingCurrentFile':
			self.execute_command('reload20298', {})

		elif operation=='add_favorite':
			self.preferences2018.add_favorite(self.context)

		elif operation=='remove_favorite':
			self.preferences2018.remove_favorite(self.context)
			from qshot.qt import QtCore
			slected = self.window.sidebar.assetList.listWidget.selectedItems()[0].data(1, QtCore.Qt.EditRole)
			if slected=='Favorites':
				self.execute_command('reload20298', {})

		elif operation in self._commands \
		   or operation.startswith('register'):
			if not self.context:
				self.show_warning('Nothing selected')
				return

			if args.get(c.BUGFIX.pass_context_to_integrator):
				qshot.RAISE_HELL('pass_context_to_integrator')
				context = args['context']
			else:
				context = self.context

			if args.get(c.BUGFIX.pass_filepath_to_integrator):
				qshot.RAISE_HELL('pass_filepath_to_integrator')
				filepath = args['filepath']
			else:
				use_ma = operation not in (c.REFERENCE_PUBFILE,
										   c.REFERENCE_DEFAULT,
										   c.IMPORT_FILE)
				filepath = context.filepath(dev=use_ma)

			args = {
				'variation': context.current_variations[0],
				'filepath': filepath,
			}
			#return super(QloadApp, self).execute_command(operation, args)
			if self._commands and operation in self._commands._commands:
				self._execute_with_catch(self._commands._execute_command, operation, **args)
			else:
				qshot.RAISE_HELL('2rfq2f2qfq2fw2fqwf')

		elif operation in (
			c.OPEN_FILE, c.IMPORT_FILE, c.LAUNCH_FILE,
			c.REFERENCE_FILE, c.REFERENCE_WORKFILE,
			c.REFERENCE_PUBFILE, c.REFERENCE_DEFAULT,
			c.CREATE_FILE, c.REGISTER_EXISTING_FILE
			):
			# This should have been picked up elsewhere, so if this signal;
			# made it all the way here, something is wrong
			raise qshot.exc.QshotError('Shouldnt have made it here with command %s' % operation)

		elif operation==c.CREATE_THUMBNAIL:
			publish_scratch.APP_execute_command(
				self, operation,
				{'entities': self.context.current_variations}
			)
		else:
			args = {
				'variation': self.context.current_variations[0],
				'filepath': self.context.current_variations[0].dev_path,
			}
			publish_scratch.APP_execute_command(self, operation, args)

	def _execute_with_catch(self, func, *args, **kwargs):
		if GET_RID_OF_OLD_GUI_CRAP_CLASS:
			showWarning = self.WINDOW.showWarning
			showError = self.WINDOW.showError
		else:
			showWarning = self.gui.show_warning
			showError = self.gui.show_error

		if os.getenv('USERNAME')=='jo.jurgens': # ok
			func(*args, **kwargs)
		else:
			try:
				func(*args, **kwargs)
			except UserWarning as err:
				showWarning(str(err))
			except Exception as err:
				err_name = err.__class__.__name__
				if 'IntegratorFileMissingError' in err_name\
				   or 'IntegratorFolderMissingError' in err_name:
					showWarning(str(err))
				else:
					showError(str(err), err_name)
					self.raise_exception(err)

	#def open_file(self, filepath='', variation=None):
	#	actions.OpenCommand.execute # navigation helper
	#	args = {
	#		'variation': variation or self.context.current_variations[0], # type: paths.AssetVariation
	#		'filepath': filepath or variation.dev_path
	#	}
	#	self._execute_with_catch(c.OPEN_FILE, args)

	def __slots(self): pass

	def _something_happened(self, operation, data):
		self._log.debug('_something_happened (%s)' % h.address(self))
		window = self.window
		if operation!='log':
			self._log.debug(operation)

		if operation=='save_snapshot-START':
			window._toolBar._busySpinnner.show()
			window._toolBar._actions[c.SAVE_SNAPSHOT].setDisabled(True)
			# damnit, cant get that stupid spinner widget to show
			window.SAVING_SNAPSHOT_DONT_ENABLE_BUTTON = True

		if operation==c.SAVE_SNAPSHOT:
			window._toolBar._busySpinnner.hide()
			window._toolBar._busySpinnner.setVisible(False)
			window._toolBar._actions[c.SAVE_SNAPSHOT].setDisabled(False)
			del(window.SAVING_SNAPSHOT_DONT_ENABLE_BUTTON)

		# hackbang because of silly scratch module
		if operation == 'log':
			if self.window:
				self.window.logEntry(data.pop('operation'), data)
			return

		if operation in (c.CREATE_FILE,
		                 c.OPEN_FILE,
		                 c.SAVE_AS,
		                 'register_workfile',
		                 c.REGISTER_EXISTING_FILE,
		                 c.SAVE_SNAPSHOT,
		                 c.CREATE_THUMBNAIL,
		                 c.REFERENCE_FILE,
		                 c.REFERENCE_WORKFILE,
		                 c.REFERENCE_DEFAULT,
		                 c.REFERENCE_PUBFILE,
		                 c.UNLOAD_REFERENCE,
		                 c.LOAD_REFERENCE,
		                 c.REMOVE_REFERENCE,
		                 'shithack_copy_thumbnail'):
			# FIXME: may get two reloads on create_file/register_workfile
			if self.window:
				# I've worked very hard to make this as confusing as possible.
				# Did I do a good job?
				context = data.get('context', self.context) # huh?
				self.megaRefactorMethod('reload20298', {})
		else:
			self._log.debug("operation='%s' - dont reload window" % operation)

		if operation in (c.CREATE_FILE,
						 c.OPEN_FILE,
						 c.REFERENCE_FILE,
						 c.REFERENCE_WORKFILE,
						 c.REFERENCE_DEFAULT,
						 c.REFERENCE_PUBFILE):
			self.preferences2018.add_to_recent(operation,
											   data['filepath'],
											   data['variation'])

	def reload(self, **args):
		if args['what'] == 'filelist':
			self.window.fileList.reloadGridFromPage(highlight=1000)

	def _reload_app(self):
		from . import manage
		manage.reload_app(self)

	def __register_custom_file(self, **kwargs):
		#self._log.info('')
		files = kwargs['files']
		filestr = "', '".join([Path(f).name for f in files])
		filestr = "%s '%s'" % (['','s'][len(files)>1], filestr)
		message = ("Are you sure you want to register the file%s."
		           "\n\nThe pipeline step will be set to '%s' (select a"
		           " different step in the main file list first to change this)"
		           ) % (filestr.replace('\\','/'), self.app.context.step)
		reply = self.app.window._showWindowQuestion(message, 'Register Custom File')

		result = []
		if reply:
			for f in files:
				args =  {
					'filepath': f,
					'context': self.app.context
				}
				x = self.app._commandManager._execute_command(c.REGISTER_EXISTING_FILE,
															  f, self.app.context)
				result.append(x)
		return result

	def shutdown(self, _savePreferencesOnShitdonw2020=False):
		if _savePreferencesOnShitdonw2020 and self.preferences2018:
			self.preferences2018.save_preferences()
		# Reset self.__dict__ to remove any references to Qt objects,
		# in order to avoid crashes when Python exits.
		# Todo? Close threads?
		# Not sure if any of this is needed
		if not GET_RID_OF_OLD_GUI_CRAP_CLASS:
			self.gui.__dict__ = {}
		#self.registry.__dict__ = {}
		self.__dict__  = {}
		try:
			import qshot.sql.session as session
			session.SESSION.close()
			if session.EVENTLOG_SESSION:
				session.EVENTLOG_SESSION.close()
		except Exception as err:
			if 'Lost connection to MySQL server during query' not in str(err):
				six.reraise(*sys.exc_info())


class QloadApi(object):
	def fetch_tasks(self, parent_entities):
		entity = parent_entities[0]
		tasks = readtasks.fetch_linked_tasks('Asset', [entity])

		tasksByStep = {t['step']: t for t in tasks['data']}
		data = []
		steps = qshot.config.tasks.get_steps(entity['entity_type'],
											 entity['project']['code'])
		steps = {st.code: st for st in steps}
		for step in steps:#sorted(steps, key=lambda st: st.weight): # step = steps[1]
			task = tasksByStep.get(step, {})
			step = steps[step]
			entry = {
				'step':   step.code,
				'usernames':task.get('usernames', ''),
				'status': task.get('status', ''),
				'bid':    task.get('bid_days', ''),
				'worked': task.get('worked', ''),

				'id':     step.weight,
				'code':  '%05d' % step.weight,
				'entity_type': entity['entity_type'],
				'projectname': entity['project']['code']
			}
			data.append(entry)
			#if task.get('status'):
			#	entry['']
		data = sorted(data, key=lambda x: x['id'])
		return data

	def get_files(self,
				  entities, # type: list
				  steps, # type: list
				  hide_missing=False,
				  published_only=False):
		sqh.replace_sessions(caller=__name__+'MainWidget.get_files') # Reconnect before loading files in qload

		if not isinstance(entities, (list, tuple)):
			raise TypeError('entities should be list')

		if ((entities and entities[0] in ('Favorites', 'Recent', 'References'))
			or getattr(self.APP.WINDOW, '_customSelection', None)):
			files = load_2020.load_custom_filelist(self.APP, entities[0])
			self.APP.WINDOW._customSelection[0] # depr
		else:
			filters = {
				'steps': steps,
				'hide_missing': hide_missing,
				'published_only': published_only
			}

			# filter hack @9e4901
			# Simplify entity data so that it only contains what is needed.
			# Not really necessary, but makes debugging easier
			data = []
			for ent in entities:
				entry = {}
				data.append(entry)
				for k in ('id','code','type','type','entity_type',
						  'project', 'path_root', 'path_ref'):
					entry[k] = ent.get(k)

			if entities[0]['project'].path_template == 2023:
				files = load_2023.load_filelist_2023(data, filters)
			else:
				files = load_2020.load_filelist_2020(data, filters)

		return files

class QloadPreferences(qshot.core.preferences.Preferences):
	_FUNKY_PREFS_REFACTOR_2020 = True
	_preference_defaults = {'prefs_from_QloadPreferences': 'nissetisse'}

	def __init__(self, *args, **kwargs):
		self.window_width = 1180
		self.window_height = 650
		self.publishevents_thumbnail_width = 75
		self.toolbar_orientation = 1 # Qt.Orientation.Vertical
		self._recent_files_max_saved_length = 1000
		self._recent_files_max_length = 20
		super(QloadPreferences, self).__init__(*args, **kwargs)

	def _get_settings(self):
		settings = qshot.core.preferences.QtSettings(self._app)
		settings.settings()
		for k in ('recent_files', 'favorites',
				  'recent_files_max_length', '_recent_files_max_length'):
			if k in settings._qsettings.allKeys():
				settings._qsettings.remove(k)
		return settings

	def _prefsfile(self, what):
		prefdir = Path(os.getenv('USERPROFILE'), '.qs'+'hot')
		if not prefdir.exists():
			prefdir.mkdir()
		jsonfile = prefdir / ('qload_%s.json' % what)
		return jsonfile

	def recent_files(self, project_id=None): # favorites() and recent_files() are almost the same
		jsonfile = self._prefsfile('recent_files')
		if jsonfile.exists():
			with open(jsonfile, 'r') as f:
				data = json.load(f)
			if data:
				if project_id:
					entries = data.get(str(project_id), [])
					return entries[:self._recent_files_max_saved_length]
			return data
		return {}

	def add_to_recent(self, operation, filepath, variaton):
		project = str(variaton.project.id)
		#filepath = str(variaton.filepath)

		entry = [filepath, operation,
				 dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')]

		recent_files = self.recent_files()
		recent_files.setdefault(project, [])
		recent_files[project].insert(0, entry)
		recent_files[project] = recent_files[project][:self._recent_files_max_length]

		jsonfile = self._prefsfile('recent_files')
		with open(jsonfile, 'w') as f:
			json.dump(recent_files, f, indent=4)

	def favorites(self, project_id=None): # favorites() and recent_files() are almost the same
		jsonfile = self._prefsfile('favorites')
		if jsonfile.exists():
			with open(jsonfile, 'r') as f:
				data = json.load(f)
			if data:
				if project_id:
					return data.get(str(project_id), [])
			return data
		return {}

	def add_favorite(self, context):
		project = str(context.project.id)
		filepath = str(context.filepath)
		favorites = self.favorites()
		favorites.setdefault(project, [])
		if filepath in favorites[project]:
			raise Exception('Favorite already added')
		favorites[project].append(filepath)

		jsonfile = self._prefsfile('favorites')
		with open(jsonfile, 'w') as f:
			json.dump(favorites, f, indent=4)

	def remove_favorite(self, context):
		project = str(context.project.id)
		filepath = context.filepath
		favorites = self.favorites()
		if filepath not in favorites[project]:
			raise Exception('Not a favorite')
		idx = favorites[project].index(filepath)
		favorites[project].pop(idx)
		jsonfile = self._prefsfile('favorites')
		with open(jsonfile, 'w') as f:
			json.dump(favorites, f, indent=4)

QloadApp._cls_preferences = QloadPreferences

##class _Commands(object):
##	# Not in use - just trying to figure this out...
##
##	def import_file             (self): pass
##	def c.REFERENCE_PUBFILE       (self): pass
##	def launch_file             (self): pass
##	def create_file             (self): pass
##	def save_as                 (self): pass
##	def save_snapshot           (self): pass
##	def remove_reference        (self): pass
##	def load_reference          (self): pass
##	def reference_default       (self): pass
##	def unload_reference        (self): pass
##	def reference_workfile      (self): pass
##	def open_file               (self): pass
##	def publish                 (self): pass
##	def reference_file          (self): pass
##	def register_existing_file  (self): pass
##	def register_default_file   (self): pass
##	def create_thumbnail        (self): pass
##	copy_path
##	open_parent
##	reload_app
##	delete_files
##	delete_records
##
##
##	def add_to_recent(self): pass
##	def add_favorite(self): pass
##	def remove_favorite(self): pass
##
##class _WindowCommands(object):



def screenGrab(APPX, entities):
	actions.screenGrab(APPX, entities)

def _launch_parented_single_instance(parent):
	"""Used to show QLoad inside Maya (I think)"""
	import time, sys, weakref
	print('import qshot; qshot.qload()')
	import qshot
	if not parent and 'maya' in sys.executable:
		import qshot.qt
		parent = qshot.qt.mayaWindow

	if not hasattr(parent, '_qload2_app'):
		tm = tm_total = time.time()

		if r'C:\qvisten_pipeline\python\py27-x64' not in sys.path:
			print(r"WARNING: Adding r'C:\qvisten_pipeline\python\py27-x64' to sys.path")
			sys.path.append(r'C:\qvisten_pipeline\python\py27-x64')

		from _qshot_bootstrap import _show_splashscreen
		splashscreen = _show_splashscreen('qshot_loader.jpg')

		import qload.application as pub_app
		print('QLOAD imports {0:.3f} seconds'.format(time.time()-tm))
		tm = time.time()

		appx = pub_app.QloadApp()
		appx.show()

		splashscreen.hide()
		splashscreen.deleteLater()
		parent._qload2_app = weakref.proxy(appx)

		print('QLOAD build {0:.3f} seconds'.format(time.time()-tm))
		print('QLOAD total {0:.3f} seconds'.format(time.time()-tm))
	else:
		parent._qload2_app.show()
	return parent._qload2_app
