"""
Handles core functionalities for asset and file management within the Qshot ecosystem.
Provides context handling, command execution, file operations, GUI interactions, and preference management.

Key Methods:

**Context Management:**
- `set_context`, `get_context`, `clear_context`

**Command Execution:**
- `open_file`, `launch_file`, `create_reference`, `edit_reference`, `create_file`, `create_variant`, `save_as`

**File and Path Operations:**
- `copy_path`, `open_parent`, `load_usd`

**GUI Updates:**
- `set_project`, `reload`, `_load_filelist`

**Preference Management:**
- `recent_files`, `add_to_recent`, `favorites`, `add_favorite`, `remove_favorite`
"""



# -*- coding: utf-8-*-
from qshot.qsix import basestring, long
import os, sys, time
import datetime as dt
import six
import json

_TM = time.time()


import qshot
import qshot.qt.settings as qtsettings
import qshot.core.preferences
from qshot import loggers
from qshot import Path
import qshot.lib.helpers as h
import qshot.sql.helpers as sqh
from qshot.core import app_2022

import  qshot.config
if '-qapi2' in sys.argv:
	from qshot import api2 as api
else:
	from qshot import api

from . import __version__
from . import constants as c
from .context import Context
from . import settings
from . import load as load_2023
from . import commands
from . import datatypes

if qshot.TYPE_CHECKING:
	from . import paths
	from .gui import sidebar
	from .gui.window import PublishedWindow
	from .datatypes import AssetVariant, AssetMissingVariant


from qshot.gui.readers import task as readtasks

class QloadApp(app_2022.CoreApp):
	__id__ = ['QLoad', __version__]
	id_2018 = __id__ # compatibility hack

	_log = loggers.getLogger(__name__+'.QloadApp')

	_preference_defaults = qshot.core.Application._preference_defaults.copy() # type: dict # type: ignore
	_preference_defaults.update({'pref_from_QloadApp': 'barf'})

	_gui_settings = {
		'multi_select':                 True,
		'show_snapshot_action':         False,
		'show_publish_action':          True,
		'show_new_asset_action':        False,
		'sidebar_show_debug_buttons':   False,
		'sidebar_show_workspace_combo': False,
		'show_quicklinks':              False,
		'grouping':                     'Asset'
	}
	def __init__(self,
	             project = '', # type: api.ProjectEntity | api.cache.ProjectCache | dict | str | int
	             overrides = None, # type: overrides.OVERRIDES | dict # was used with old App, reimplement?
	             save_prefs_to_db = False,
	             ):
		super(QloadApp, self).__init__()

		defaults = getattr(self, '_preference_defaults', {})
		self.preferences2018 = self._cls_preferences(
		    self, defaults, save_prefs_to_db
		    )  # type: QloadPreferences

		self.window = None
		self.context = None
		self._children = []
		self.WINDOW = None # type: PublishedWindow | None

		if project:
			self.set_project(project)
		else:
			self.project = None

		self.megaRefactor = {
		    'entities': None,
		    'steps': None,
		    'hide_missing': False,
		    'published_only': False
		}
		self.api = QloadApi()
		self.api.APP = self

	_cls_preferences = lambda slf, *x, **xx: QloadPreferences(*x, **xx)

	def set_context(self, *args, **kwargs):
		if args == (None,) and kwargs == {'clear': True}:
			self.context = None
		elif args == (None,) and not kwargs:
			# qshot.RAISE_HELL('CLEAR context!')
			self.context = None
		else:
			self.context = self.get_context(*args, **kwargs)
			self.push_context()
		return self.context

	def clear_context(self):
		self.context = None

	def get_context(self,
	                entities           = None, # type: list[dict]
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
	                **swallow
	                ):

		if entities and not current_entities:
			current_entities = [entities[0]]
		if current_entities and not project:
			project = current_entities[0]['project']
		args = {k: v for k, v in locals().copy().items() if k not in ('self', 'swallow')}
		args.update(**swallow)
		context = Context(**args)
		return context

	def update_context(self, **kwargs):
		self.context._context_update(**kwargs)
		self.push_context()

	_qload_execute_command = lambda slf, *x, **xx: slf._execute_command(*x, **xx)
	def _execute_command(self, operation, args=None, secret=''):

		if operation == c.OPEN_FILE:
			return self.open_file(old_args_debug=args)

		if operation in (c.REFERENCE_WORKFILE, c.REFERENCE_PUBFILE, c.REFERENCE_DEFAULT):
			# Reference mb file unless operation is REFERENCE_WORKFILE
			dev = operation==c.REFERENCE_WORKFILE
			return self.create_reference(dev=dev, old_args_debug=args)

		if operation in (c.LOAD_REFERENCE, c.UNLOAD_REFERENCE, c.REMOVE_REFERENCE):
			return self.edit_reference(operation, old_args_debug=args)

		if operation == c.LAUNCH_FILE:
			return self.launch_file(old_args_debug=args)

		if operation == c.CREATE_FILE:
			return self.create_file(old_args_debug=args)

		if operation == c.CREATE_VARIATION:
			return self.create_variant(old_args_debug=args)

		if operation == c.SAVE_AS:
			return self.save_as(old_args_debug=args)

		if operation == 'copy_path':
			return self.copy_path(parent=args['what'] == 'parent')

		if operation == 'open_parent':
			return self.open_parent()

		elif operation==c.LOAD_USD:
			return self.load_usd()

		raise NotImplementedError(operation)

	"""
        if operation=='reloadAfterSettingCurrentFile':
            self._reload_qload_gui()

        elif operation=='add_favorite':
            self.preferences2018.add_favorite(self.context)

        elif operation=='remove_favorite':
            self.preferences2018.remove_favorite(self.context)
            from qshot.qt import QtCore
            slected = self.window.sidebar.assetList.listWidget.selectedItems()[0].data(1, QtCore.Qt.EditRole)
            if slected=='Favorites':
                self._reload_qload_gui()

        elif operation=='restore_defaults':
            self.window.restoreDefaults()

        elif operation=='add_widget_tooltips':
            self.window.addWidgetToolTips()

        elif operation=='subTabs_lazyWidgetBuilt':
            self.window._onSubtabBuilt(**args)

        elif operation=='reload20298':
            self._reload_qload_gui()
        """

	# **********************************************************************************
	# COMMANDS

	def copy_path(self, parent=False, dev=True):
		#self._log.info("'%s', %s" % (operation, args))
		# todo: support multi selection
		filepath, variant = self._resolve_args('', None, dev)
		if parent:
			path = filepath.parent
		else:
			path = filepath
		path = path.bslash if os.name == 'nt' else path.fslash
		from qshot.qt import QtGui
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(path)
		return path

	def _run_command(self, # type: QloadApp
	                 operation, # type: str
					 command_class, # type: commands.Command
					 filepath = '',
					 variant = None,
					 dev = True,
					 old_args_debug=None):
		# FIXME:
		#  Test caling this with no selection - context should be None and we should raise a raisin
		if operation not in (c.LOAD_USD,):
			filepath, variant = self._resolve_args(filepath, variant, dev)

		if self.window and settings.LOG_PANEL:
			self.window.logEntry('execute ' + operation, filepath)

		# Variant can be...
		# * A QLoad representation of a ProjectFIle record - meaning the file in question
		#   has been registered in the db
		# * A representatuon of a project file found on disk, but which has no
		#    corresponding ProjectFile record
		# * A representation of a file that ought to exist but doesnt.
		# EXPLAIN THIS BETTER

		if 'dev' in __file__ and operation!=c.LOAD_USD:
			assert self.context.filepath(dev=dev)==filepath
			if old_args_debug:
				assert old_args_debug['entities'] == self.context.current_variations
				assert list(old_args_debug.keys()) == ['entities']
			assert isinstance(filepath, Path)
			assert isinstance(variant, datatypes.AssetVariant)

		command = command_class(self.WINDOW, self, operation)
		# fixcme: Use inspect to figure out what args this takes
		try:
			result = command.execute(filepath, variant, context=self.context)
		except:
			result = command.execute(filepath, variant)

		# ..............................................................................
		if result is None:
			raise ValueError('%s execute method returned None' % command)
		else:
			if c.MOCK_MAYA and not c.MAYA:
				if operation==c.OPEN_FILE:
					# QLOAD_CURRENT_FILE is a hack used while debugging, to pretend that
					# selected file is loaded in Maya
					#import __main__
					os.environ['QLOAD_CURRENT_FILE'] = str(filepath)

			self._something_happened2(operation, command, filepath, variant)

		return result

	def _resolve_args(self, filepath, variant, dev):
		assert filepath is None or isinstance(filepath, basestring), TypeError('filepath')
		assert variant is None or isinstance(variant, datatypes.AssetVariant), TypeError('variant')
		if not filepath:
			filepath = self.context.filepath(dev=dev)
		if not variant and self.context.current_variations:
			variant = self.context.current_variations[0]
		return filepath, variant

	def open_parent(self):
		#self._log.info("'%s', %s" % (operation, args))
		# todo: support multi selection
		filepath, variant = self._resolve_args('', None, dev=True)
		path = filepath.parent
		if not path.exists():
			if self.window._showWindowQuestion(
			    'Folder does not exist: %s' '\nDo you want to create it?' % path
			    ):
				path.mkdir()
			else:
				return
		path.startfile()

	def open_file(self, filepath='', variant=None, dev=True, old_args_debug=None):
		# type: (QloadAppApp, str | Path, AssetVariant | None, bool, dict | None) -> bool
		return self._run_command(
		    c.OPEN_FILE, commands.OpenCommand,
		    filepath, variant, dev, old_args_debug
		)

	def launch_file(self, filepath='', variant=None, dev=True, old_args_debug=None):
		# type: (QloadAppApp, str | Path, AssetVariant | None, bool, dict | None) -> bool
		if self.window:
			# Show the busyCursor briefly, to indicate to the user that stuff is happening
			from qshot.qt import Qt, QtGui, QtCore
			self.window.setCursor(Qt.BusyCursor)
			QtGui.QApplication.processEvents()
			QtCore.QTimer.singleShot(2000, lambda: self.window.setCursor(Qt.ArrowCursor))

		return self._run_command(
		    c.OPEN_FILE, commands.LaunchFile,
		    filepath, variant, dev, old_args_debug
		)

	def load_usd(self):
		return self._run_command(
			c.LOAD_USD,
			commands.command_manager.LoadUsdCommand,
			filepath = '',
		)

	def create_reference(self, filepath='', variant=None, dev=True, old_args_debug=None):
		# type: (QloadAppApp, str | Path, AssetVariant | None, bool, dict | None) -> bool
		return self._run_command(
		    c.OPEN_FILE, commands.ReferenceCommand,
		    filepath, variant, dev, old_args_debug
		)

	def edit_reference(self, operation, filepath='', variant=None, old_args_debug=None):
		return self._run_command(
		    operation, commands.ReferenceCommand,
		    filepath, variant, None, old_args_debug
		)

	def create_file(self, filepath='', variant=None, dev=True, old_args_debug=None):
		# type: (QloadAppApp, str | Path, AssetVariant | None, bool, dict | None) -> bool
		result = self._run_command(
		    c.CREATE_FILE, commands.CreateCommand,
		    filepath, variant, dev, old_args_debug
		)
		if result:
			self._on_files_created(c.SAVE_AS, filepath, variant, dev=dev)
		return result

	def create_variant(self, filepath='', variant=None, dev=True, old_args_debug=None):
		return self._run_command(
		    c.CREATE_VARIATION, commands.CreateAssetVariant,
		    filepath, variant, dev, old_args_debug
		)
		#self._on_files_created(c.SAVE_AS, filepath, variant)

	def save_as(self, filepath='', variant=None, old_args_debug=None):
		result = self._run_command(
		    c.SAVE_AS, commands.SaveAsCommand,
		    filepath, variant, True, old_args_debug
		)
		if result:
			self._on_files_created(c.SAVE_AS, filepath, variant, dev=True)
		return result

	def register_file(self,
	                  filepath  ='',
	                  variant = None, # type: AssetVariant | AssetMissingVariant
	                  operation = c.REGISTER_DEFAULT_FILE,
	                  show_thumbnail_dialog = True,
	                  message = '',
	                  create_snapshot = False,
	                  old_args_debug = None):
		return self._run_command(
		    operation, commands.RegisterCommand,
		    filepath, variant, True, old_args_debug
		)

	def add_thumbnail(self):
		_, variant = self._resolve_args('', None, True)
		from .commands import screenGrab
		return screenGrab(self, [variant])

	def _on_files_created(self, operation, filepath, variant, dev=True):
		filepath, variant = self._resolve_args(filepath, variant, dev)
		# This is a bit slutty... After executing the command, we *may* want to
		# do additional stuff - such as registering something in the db.
		# Currently, all commands are executed in the main thread, but in the
		# future, some things may be handled by QThreads. So we need som kind'a
		# sensible callback system. Just hack it for now...
		sourcepath = 'PYTHON BOOBS'
		if c.MAYA:
			sourcepath = commands._sceneName()

		# Fixme: Should have a better, standardised way of telling if a file
		# has been registered
		workfile = qshot.api.resolve(
		    'ProjectFile', filepath, project=variant['project'], errors='ignore'
		)
		if workfile:
			# TODO: offer saving snapshot at this point
			pass
		else:
			self.register_file(
			    filepath, variant, c.REGISTER_EXISTING_FILE,
			    show_thumbnail_dialog = True,
			    message = 'Save as of %s' % sourcepath,
			    create_snapshot = False,
			)

	def _something_happened(self, operation, data=None):
		print('_something_happened: %s, %s' % (operation, data))

	def _something_happened2(self, operation, command, filepath, variant):
		self._something_happened(
		    operation,
		    {'filepath': filepath, 'variation': variant, 'command': command}
		)

	def shutdown(self, _savePreferencesOnShitdonw2020=False):
		if _savePreferencesOnShitdonw2020 and self.preferences2018:
			self.preferences2018.save_preferences()
		# Reset self.__dict__ to remove any references to Qt objects,
		# in order to avoid crashes when Python exits.
		# Todo? Close threads?
		# Not sure if any of this is needed
		self.__dict__  = {}
		try:
			import qshot.sql.session as session
			session.SESSION.close()
			if session.EVENTLOG_SESSION:
				session.EVENTLOG_SESSION.close()
		except Exception as err:
			if 'Lost connection to MySQL server during query' not in str(err):
				six.reraise(*sys.exc_info())


class QloadGuiApp(QloadApp):

	def set_project(
		self,
		project = None,  # type: api.ProjectEntity | api.cache.ProjectCache2 | dict | str | int
		force = False,
		):
		self._log.debug('')
		if project and project is getattr(self, 'project', None) and not force:
			# bug: projectButton.changed is emitted twice
			return
		if isinstance(project, (api.Entity, api.cache.CachedEntity)):
			self.project = project
		elif isinstance(project, (dict, basestring, int, long)):
			self.project = api.cache.ProjectCache.get(project)
		else:
			self.project = project # type: dict # not sure, but avoid typehint warnings

		if self.window:
			if settings.LOG_PANEL:
				self.window.logEntry(
				    'set_project',
				    {'context': '%s/%s' % (self.project['code'], self.project['id'])}
				)
			self._log.info(str(project))
			self.window.setProject(project)
			self.window.sidebar.setProject(project)

	def megaRefactorMethod(self, what, args):
		if what=='reload20298':
			return
		qshot.RAISE_HELL('megaRefactorMethod')

	def _set_gui_option(self, args):
		if 'grouping' in args:
			self._gui_settings['grouping'] = args.pop('grouping')
		self.megaRefactor.update(args)
		self._load_filelist()

	def _asset_selection_changed(self, entities):
		if not entities or entities[0] in ('Favorites', 'Recent', 'References'):
			self.megaRefactor['entities'] = entities
			#files = self.api.get_files(**self.megaRefactor)
			self.WINDOW.mainTab.loadShit_DoLoadHoHey([])
		else:
			if entities != self.megaRefactor['entities']:
				if entities:
					print('Entities changed: ' + ', '.join(sorted([x['code'] for x in entities])))
				else:
					print('Entities changed: None')
				self.megaRefactor['entities'] = entities
				self._loadTasks(entities)
				self._load_filelist(entities)
			else:
				print('Entities not changed')

	def _assettask_selection_changed(self, tasks):
		if not hasattr(self, '_blockWhileLoadingTasks_uglyHack'):
			steps = [x['step'] for x in tasks]
			if steps != self.megaRefactor['steps']:
				#print('Steps changed: ' + ', '.join(steps))
				self.megaRefactor['steps'] = steps
			self._load_filelist()

	def _load_filelist(self, entities=None):
		entities = entities or self.megaRefactor['entities']
		if not entities:
			self.currentEntity = None
			self.WINDOW.mainTab.loadShit_DoLoadHoHey([])
		else:
			self.currentEntity = entities[0]

			def _got_files__do_the_rest(slef, entities, files):
				# Normally we'd call self.api.get_files, then just run the following
				# afterwards. But making `get_files` call this function at the end,
				# makes debugging the flow a lot easier (at least I think so)
				slef.set_context(entities, steps=slef.megaRefactor['steps'])
				slef.WINDOW.mainTab.loadShit_DoLoadHoHey(
				    files, slef._gui_settings['grouping']
				)

				enableToolbarActions = ['open_parent']
				if entities[0]['project']['code']=='fullgass' or os.getenv('USD_PIPE_VERSION')=='3':
					enableToolbarActions.append(c.LOAD_USD)
				commands._set_actions_enable(slef.WINDOW, None, enableToolbarActions)

			self.api.get_files(
			    callback=lambda files: _got_files__do_the_rest(self, entities, files),
			    **self.megaRefactor
			)


	def reload(self):
		files = self.api.get_files(**self.megaRefactor)
		self.WINDOW.mainTab.loadShit_DoLoadHoHey(files)
		if settings.MAINPANEL_QGRID:
			self.window.fileList.reloadGridFromPage(highlight=1000)
	_reload_qload_gui = reload

	def _something_happened(self, operation, data=None):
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

		if operation in (
		    c.CREATE_FILE, c.OPEN_FILE, c.SAVE_AS,
		    'register_workfile', c.REGISTER_EXISTING_FILE,
		    c.SAVE_SNAPSHOT,
		    c.CREATE_THUMBNAIL,
		    c.REFERENCE_FILE, c.REFERENCE_WORKFILE, c.REFERENCE_DEFAULT, c.REFERENCE_PUBFILE,
		    c.UNLOAD_REFERENCE, c.LOAD_REFERENCE, c.REMOVE_REFERENCE,
		    'shithack_copy_thumbnail'
		    ):
			# FIXME: may get two reloads on create_file/register_workfile
			if self.window:
				# I've worked very hard to make this as confusing as possible.
				# Did I do a good job?
				##context = data.get('context', self.context) # huh?
				self._reload_qload_gui()
		else:
			self._log.debug("operation='%s' - dont reload window" % operation)

		if operation in (
		    c.CREATE_FILE, c.OPEN_FILE, c.REFERENCE_FILE,
		    c.REFERENCE_WORKFILE, c.REFERENCE_DEFAULT, c.REFERENCE_PUBFILE
		    ):
			self.preferences2018.add_to_recent(
			    operation, data['filepath'], data['variation']
			)

	def _loadTasks(self, entities):
		taskGrid = self.window.sidebar.taskListWidget.grid
		if not entities:
			taskGrid.clear()

		tasks = [t for t in self.api.fetch_tasks(entities) if t['step']!='design']
		selectedSteps = taskGrid.selectedData()
		selectedSteps = [x['id'] for x in selectedSteps if x['step'] != 'design']
		# taskGrid.VIEW.blockSignals(True)
		self._blockWhileLoadingTasks_uglyHack = True
		taskGrid._loadGrid(tasks, slectRows=selectedSteps)
		del self._blockWhileLoadingTasks_uglyHack


class QloadApi(object):
	def fetch_tasks(self, parent_entities):
		entity = parent_entities[0]
		tasks = readtasks.fetch_linked_tasks('Asset', [entity])

		tasksByStep = {t['step']: t for t in tasks['data']}
		data = []
		steps = qshot.config.tasks.get_steps(
		    entity['entity_type'], entity['project']['code']
		)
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
			#    entry['']
		data = sorted(data, key=lambda x: x['id'])
		return data

	def get_files(self,
	              entities, # type: list
	              steps, # type: list
	              hide_missing=False,
	              published_only=False,
	              callback = None):
		sqh.replace_sessions(caller=__name__+'MainWidget.get_files') # Reconnect before loading files in qload

		if not isinstance(entities, (list, tuple)):
			raise TypeError('entities should be list')

		if (
		    entities and entities[0] in ('Favorites', 'Recent', 'References')
		    ) or getattr(self.APP.WINDOW, '_customSelection', None):
			files = load_2023.load_custom_filelist(self.APP, entities[0])
			self.APP.WINDOW._customSelection[0] # depr
		else:
			filters = {
			    'steps': steps,
			    'hide_missing': hide_missing,
			    'published_only': published_only
			}
			if not entities:
				return []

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

			# --------------------------------------------------------------------------

			template = 2023 if entities[0]['project'].path_template == 2023 else 2020

			if settings.READER != 'very_new' or settings.READER_TEST:
				# Use various deprecated read methods, testing only
				from ._deprecated import mega_gigaload
				files = mega_gigaload(data, filters, template)
			else:
				# The new funky way...
				files = load_2023.load_filelist_2023(data, filters, template)
		if callback:
			callback(files)
		return files


class QloadPreferences(qshot.core.preferences.Preferences):
	"""This doesn't do much at the moment"""
	_preference_defaults = {'prefs_from_QloadPreferences': 'nissetisse'}

	def __init__(self, *args, **kwargs):
		self.window_width = 1180
		self.window_height = 650
		self.publishevents_thumbnail_width = 75
		self.toolbar_orientation = 1 # Qt.Orientation.Vertical
		self._recent_files_max_saved_length = 1000
		self._recent_files_max_length = 20
		super(QloadPreferences, self).__init__(*args, **kwargs)

	def save_preferences(self):
		pass

	def _get_settings(self):
		settings = qshot.core.preferences.QtSettings(self._app)
		if not qtsettings.SIMPLIFIED_LOAD:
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

		entry = [filepath, operation, dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')]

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
