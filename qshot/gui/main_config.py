from __future__ import print_function
import os, time, sys
import warnings
import qshot
import qshot.api
import qshot.constants as c
from qshot.qt import QtGui, QtCore, Qt, QT_VERSION
import qshot.qt.settings as qtsettings
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
from qshot.qt import QtCore
from qshot.core.preferences import set_preference_value

from qshot import loggers
from qshot.qsix import basestring
_PREFSLOG = loggers.getLogger('qshot.SETTINGS.main_config')

_DRAGDROP_GLOBAL_PREFS_HACK = {}
_marker = object

class GuiConfig(object):
	_QSETTINGS_ID = [qshot.__id2__, 'OLD_CONFIG']
	__shared_state = {}

	_defaults = {
	    'initial_page':  CONFIG.default_page,
	    'initial_project': CONFIG.default_projects['default'],
	    'fontSize': None,
	    'panelFontSize': {},
	    'widgets': {},
	    'main_window': {
	        'geometry': None,
	        'state': None
	        },
	    'mediaviewer': {
	        'volume': 0,
	        'play_audio': False,
	        'auto_play': True,
	        'loop': True,
	        c.mediaviewer_separate_window: True,
	        c.mediaviewer_reuse_window: True
	    },

	    # BUG #37371 Task display options are broken (show_all_tasks etc)
	    'task_display': {
	        'show_assigned_waiting': False,
	        'show_unassigned_waiting': False,
	        'show_assigned_omit': False,
	        'show_unassigned_omit': False,
	        'show_time_range': True},

	    'dragDrop': {
	        'default': 'thumbnail_240',
	        'Asset':   'mayaMagic',
	        'Shot':    'nukeReadNode', # nukeReadNode
	        'Version': 'nukeReadNode', # nukeReadNode
	        'Take':    'thumbnail_240',
	        'Movie':   'movie',
	    },
	    'qgrid': {
	        'singleclick_edit': False,
	        'pixmap_thread': True,
	        'show_filmstrip_overlay': False,
	        #'pixmap_thread_mousedown': True,
	        #'pixmap_thread_scrollwheel': True,
	        'local_cache': False,
	        #'thumbnail_quality_high':
	        #'thumbnail_quality_high':
	        #'scale_thumnbnails':
	        #'use_test_image':
	        #'show_tooltip'

	    }
    }
	def __init__(self, parent, app,
	             clear_settings=False,
	             standalone=False,
				 projectname='', page='',
	             app_id=None,):
		self.__dict__ = self.__shared_state
		# When restarting app, we will need it to set global_config to this object
		# Or perhaps recreate it, but then iy must be connected to the gui as well.
		# It's much better if we get rid of widget.config_global alltogheter and always go through app
		self.app18 = qshot.core.connect_app2018(self, app, persistent=True)
		self.app18.global_config = self # we still need this

		self._parent = parent
		self._standalone = standalone

		# fix this later:
		self.mediaviewer = self._defaults['mediaviewer']

		# # @app-id-mess - expecting App.__id__ but should be using _app_id_2018
		#self.app_id = self.app18.__id__

		if clear_settings:
			self.savedQsettings = {}
		else:
			self.get_saved_settings(projectname, page)
		self.set_defaults()

	def __repr__(self):
		try:
			return ('Config(None, app_id=%s, app_id=%s'
				    % (self.app_id, self.app_id))
		except AttributeError:
			return super(GuiConfig, self).__repr__()

	def get(self, key, default = _marker):
		if default != _marker:
			return self.savedQsettings.get(key, default)
		return self.savedQsettings.get(key)

	def __getitem__(self, key):
		return self.savedQsettings.get(key)

	def _fixStupidSettings(self):
		qsettings2 = QtCore.QSettings(*self._QSETTINGS_ID)
		try:
			settings2 = dict((k, qsettings2.value(k)) for k in qsettings2.allKeys())
		except TypeError as err:
			# TypeError: unable to convert a C++ 'PySide::PyObjectWrapper' instance to a Python object #
			warnings.warn(repr(err))
			self.app18.report_message("GuiConfig: Corrupt QSettings", level='error')
			if qshot.DEV2022:
				raise TypeError("GuiConfig: Corrupt QSettings")
			qsettings2.clear()
			return

		if any (['QVariant' in str(x) for x in settings2.values()]):
			qshot.RAISE_HELL("GuiConfig: Corrupt QSettings")
			self.app18.report_message('Saved QSettings (2) contains QVariant. Restoring to default')
			qsettings2.clear()

	def get_saved_settings(self, projectname='', page=''):
		import qshot.qt.settings as qtsettings
		tm = time.time()
		_PREFSLOG.debug('')

		if QT_VERSION=='PyQt4':
			self._fixStupidSettings()

		if qtsettings.SIMPLIFIED_LOAD:
			import qshot.qt.settings as qtsettings # avoid circular

			Qsettings = qtsettings.getQSettings(*self._QSETTINGS_ID)
			settings = qtsettings.allKeysValues(Qsettings)

			if qtsettings.ASSERT_ALL_KEYS_VALUES:
				qsettings2 = QtCore.QSettings(*self._QSETTINGS_ID)
				_saved_settings2 = {}
				for k in qsettings2.allKeys():
					_saved_settings2[k] = qsettings2.value(k)
				assert settings == _saved_settings2
		else:
			settings = self._get_all_qsettings()

		settings['last_version_used'] = qshot.__version__.split(' ')[0]
		settings['initial_page'] = self._get_initial_page(page, settings)

		settings.pop('gridDefaults', None)
		settings.pop('restore_defaults', None)
		settings['last_version_used'] = qshot.__version__.split(' ')[0]
		settings['doc_version'] = qshot.__doc_version__

		if 'dragDrop' not in settings: #239
			settings['dragDrop'] = self._defaults['dragDrop']

		# hack hack hack hack hack hack hack hack hack hack
		for k, v in settings['dragDrop'].items():
			if v=='nukeReadNode':
				settings['dragDrop'][k] = 'movie'
		global _DRAGDROP_GLOBAL_PREFS_HACK
		_DRAGDROP_GLOBAL_PREFS_HACK = settings['dragDrop']

		if not projectname:
			projectname = os.getenv('PROJECTNAME')
			if not projectname:
				projectname = settings.get('initial_project',
										  qshot.config.default_projects['default']['code'])
		if isinstance(projectname, dict):
			projectname = projectname['code']

		try:
			if projectname=='qvisten_assets':
				settings['initial_project'] = None
			else:
				settings['initial_project'] = qshot.api.cache.ProjectCache.get(projectname)
		except qshot.exc.FindOneError:
			# If spanking new db, no project exists
			settings['initial_project'] = None
		except:
			qshot.report_exception(force=True, logger=_PREFSLOG)


		_fix_string_bools(settings)
		self.savedQsettings = settings

		if self.savedQsettings.get('initial_project') \
		   and not isinstance(self.savedQsettings['initial_project'], basestring):
			try:
				self.savedQsettings['initial_project'] = self.savedQsettings['initial_project']['code']
			except:
				self.savedQsettings['initial_project'] = 'qshot_test_project'
		else:
			self.savedQsettings['initial_project'] = 'qshot_test_project'

		_PREFSLOG.debug('Read settings in %s seconds' % round(time.time()-tm, 4))


	if not qtsettings.SIMPLIFIED_LOAD:
		def _get_all_qsettings(self):
			#import qdebug; qdebug.wing()

			settings = {}
			qsettings = QtCore.QSettings(*self._QSETTINGS_ID) # ['qshot-3.0', 'OLD_CONFIG']

			failedKeys = []
			for k in qsettings.allKeys():
				if k=='mainwindow_instance': # ugly old bug, long gone
					raise Exception("qsettings.remove('mainwindow_instance') # breakpoint 2015-12")
				else:
					try:
						settings[k] = qsettings.value(k)
					except Exception as err:
						# TypeError: possibly a QVariant error, or switching PySide/PyQt
						# ValueError: possibly a pickle error inside Maya - "unsupported pickle protocol"
						##if qshot.EXECUTABLE=='maya' and 'unsupported pickle protocol' in str(err):
						print('QSettings error - Config.get_saved_settings (%s): %s' % (k, repr(err)))
						failedKeys.append((k, repr(err)))
			if failedKeys:
				try:
					raise qshot.exc.HandledError(
						'Failed to read %i QSettings: %s' % (
							len(failedKeys), ', '.join([x[0] for x in failedKeys])
						))
				except:
					qshot.report_exception(force=True)
			return settings


	def _get_initial_page(self, page, settings):
		if page:
			return page

		initial_page = settings.get('initial_page')

		if initial_page=='MySpace' and sys.version_info.major==2:
			return 'Project'

		if initial_page in ('Help', None, ''):
			initial_page = 'Project'

		if initial_page == 'Candidate':
			# Avoid getting password question when starting Qshot
			return 'Project'

		# Some kind of fuckedup SQL error causes massive startup failure if initial page is Take
		if initial_page == 'Take':
			return 'Shot'

		if initial_page == 'Deadline':
			return qshot.constants.DEADLINE_PAGETYPE

		return initial_page

	def set_defaults(self):
		_PREFSLOG.debug('')
		def set_values(sttngs, defaults):
			for k, v in defaults.items():
				if k in sttngs and sttngs[k] is not None:
					continue
				if k=='initial_project':
					sttngs[k] = v
				elif isinstance(v, dict):
					sttngs[k] = set_values(sttngs.get(k,{}), v)
				elif k not in sttngs:
					sttngs[k] = v
			return sttngs
		set_values(self.savedQsettings, self._defaults)
		set_values(self.savedQsettings['qgrid'], self._defaults['qgrid'])

		if 'pages' not in self.savedQsettings:
			self.savedQsettings['pages'] = {}

		if not qshot.config.experimental.MULTI_WINDOW_SUPPORT:
			import qshot.gui.main_pages as main_pages
			for page_type in main_pages.PageManager.pages:
				self.savedQsettings['pages'].setdefault(page_type, {})

		# Stuff that we've moved to app.preferences:
		self.savedQsettings.pop('playback', None)

	@loggers.calltime(0.1, _PREFSLOG)
	def saveGuiConfig(self):
		tm = time.time()
		if 'EntityWindow' in str(self._parent):
			return
		_PREFSLOG.debug('')

		if self.app18.preferences2018._cleared_settings:
			# The user has just restored defaults, so don't write the current
			# settings over again.
			_PREFSLOG.debug('Cancel saveSettings')
			qsettings = QtCore.QSettings(*self._QSETTINGS_ID)
			qsettings.clear()
			qsettings.setValue('restore_defaults', True)
			return

		SAVE = self.savedQsettings
		qsettings = QtCore.QSettings(*self._QSETTINGS_ID)

		if not self._standalone and hasattr(self.app18, 'page'):
			pageType = getattr(self.app18.page(), 'page_type', None)
			if pageType:
				SAVE['initial_page'] = getattr(self.app18.page(), 'page_type')
				if SAVE['initial_page']=='Candidate':
					# Avoid getting password question when starting Qshot
					SAVE['initial_page'] = 'Help'

			if hasattr(self._parent, 'project'):
				SAVE['initial_project'] = (self._parent.project['code']
				                           if self._parent.project else '')

		SAVE['main_window']['geometry'] = self._parent.saveGeometry()
		SAVE['main_window']['state'] = self._parent.saveState(1)

		for k, v in SAVE.items():
			if k=='APP':
				continue
			if k.startswith('_') or k.startswith('OVERRIDE'):
				qsettings.remove(k)
			elif isinstance(v, QtGui.QWidget):
				continue
			elif 'Entity' in str(v):
				if k=='initial_project':
					set_preference_value(self.app18, qsettings, 'GuiConfig.save', k, v)
				else:
					if k=='entitylist_selections':
						v.pop('project',None) # fuckit
					else:
						raise TypeError('Cannot save  Entity instance to QSettings: %s = %s' % (k,v))
			else:
				set_preference_value(self.app18, qsettings, 'GuiConfig.save', k, v)

		if not isinstance(SAVE.get('initial_project'), basestring):
			# initial_project is supposed to only be project.code, but
			# at some point the whole api.ProjectCache object was saved
			qshot.RAISE_HELL('initial_project is ProjectCache')

		if not self._standalone:
			self.save_pages(qsettings)
		self.save_widgets(qsettings)

		set_preference_value(self.app18, qsettings, 'GuiConfig',
	                         'dragDrop', self.savedQsettings['dragDrop'])
		set_preference_value(self.app18, qsettings, 'GuiConfig',
		                     'fontSize', getattr(self,'fontSize', None))

		settingsData = qtsettings.get_settings_debugdata(self.app18)
		set_preference_value(
			self.app18, qsettings, '', '__qsettings', settingsData
		)
		_PREFSLOG.info('Got old gui settings in {:.2f} seconds'.format(time.time()-tm))
		return qsettings

	def save_pages(self, qsettings):
		if not hasattr(self._parent, 'pages'):
			return
		page_settings = qsettings.value('pages')
		if not page_settings:
			page_settings = self.savedQsettings['pages']

		# save default step for each Shot page
		for projectname, shotpage in self._parent.pageManager.pages['Shot'].items():
			page_settings['Shot'].setdefault(projectname, {})
			page_settings['Shot'][projectname]['step'] = shotpage.step

		# save task filter settings
		# sidebars are saved differently, on a per box basis, on Shot, Version pages
		# Fix this another day, man
		set_preference_value(self.app18, qsettings, 'GuiConfig.pages', 'pages', page_settings)

	def save_widgets(self, qsettings=None):
		_PREFSLOG.nag('')
		import qshot.qt.widgets.stateful as stateful
		import qshot.qt.widgets.stateful2 as stateful2

		def getEntitylistWidgets_HACH_JADDA_JADDA(topWidget):
			if 'dev' in __file__.lower():
				import qshot.gui.sidebar.sidebar_seqlist2 as sb
			else:
				import qshot.gui.sidebar.sidebar_seqlist as sb

			entitylists = []
			widgets = []
			__other_stuff = []

			def recurse_children(widget):
				if hasattr(widget, 'saveSettings')\
					or hasattr(widget, 'save_settings'):
					widgets.append(widget)
				elif isinstance(widget, sb.SeqListWidget):
					entitylists.append(widget)
				else:
					__other_stuff.append(widget)
				try:
					for child in widget.children():
						recurse_children(child)
				except:
					pass
			recurse_children(topWidget)#, is_stateful)
			return entitylists, widgets, __other_stuff

		# Remember EntityList selection hack @38k39x
		# This is used to save seqlists and similar in Sidebars.
		# Will be deprecated once we get rid of that ugly old Sidebar
		entitylists, widgets, __other_stuff = getEntitylistWidgets_HACH_JADDA_JADDA(self._parent)
		sel_ent_lists = qsettings.value('entitylist_selections', {})
		sel_ent_lists = sel_ent_lists or {} # bug 2014-07-05
		for entlist in entitylists:
			cnf = entlist.config_page
			if not cnf:
				print('nada', entlist, entlist.selectedEntities())
				continue
			key = (cnf['project']['id'], cnf['page_type'])
			sel_ent_lists[key] = entlist.selectedEntities()

		set_preference_value(self.app18, qsettings,
		                     'GuiConfig.entitylist_selections',
		                     'entitylist_selections', sel_ent_lists)

		errors = []
		for widget in widgets:
			if hasattr(widget, 'saveSettings'):
				if hasattr(widget, 'save_settings'):
					raise Exception('save_settings')
				# call the saveSettings method on each widget that has one
				if not hasattr(widget, 'XTreeWidget'):
					widget.saveSettings()

			elif hasattr(widget, 'saveSidebarSettings'):
				# sidebars curretly have a silly name for the saveSettings method
				# thats just to make searching the code easier
				qshot.RAISE_HELL('saveSettings')
				widget.saveSidebarSettings()
			else:
				try:
					widget.save_settings()
				except Exception as err:
					errors.append(sys.exc_info())

		widgetData = qsettings.value('widgets', {})
		statefulWidgets1 = stateful.getStates(self._parent.centralWidget()) # old widgets
		#statefulWidgets2 = stateful2.getStates(self._parent.centralWidget()) # new widgets
		widgetData.update(statefulWidgets1)
		#widgetData.update(statefulWidgets2)

		set_preference_value(self.app18, qsettings, 'GuiConfig.widgets',
		                     'widgets', widgetData)
		if errors:
			for err in errors:
				qshot.report_exception(err)


def _fix_string_bools(x):
	if isinstance(x, dict):
		for k,v in x.items():
			if v in ('true','True'):
				x[k] = True
			elif v in ('false','False'):
				x[k] = False
			elif isinstance(v, dict):
				_fix_string_bools(v)

class SettingsMenu(QtGui.QMenu):
	_what = 'playback'

	settingChanged = QtCore.Signal(dict)

	def __init__(self, parent, **kwargs):
		super(SettingsMenu, self).__init__(parent)
		if kwargs:
			qshot.RAISE_HELL('SettingsMenu need no kwargs')
		if qshot.DEBUGMODE: self.DICT = self.__dict__
		self.setTearOffEnabled(True)
		self._actions = {}
		self._actionGroups = {}
		self.build()
		if hasattr(self, 'setValue'):
			qshot.RAISE_HELL('setValue method')

	def settings(self):
		app = qshot.core.get_app(self)
		try:
			if self._what=='playback':
				return app.preferences2018.playPrefs
			else:
				return app.global_config.savedQsettings[self._what]
		except AttributeError:
			return {}
	_menuSettings = settings

	def setSettingsValue(self, what, value, blockSignals=False):
		_PREFSLOG.debug("Set %s='%s'" % (what, value))
		self.settings()[what] = value
		if not blockSignals:
			self.updateSettingsMenu()
		self.settingChanged.emit({what: value})

	def showEvent(self, event):
		self.updateSettingsMenu()

	def createAction(self, label, key, callback=None, actionGroup=None,
	                 enabled=True, checkable=True, checked=None,
	                 tooltip='', parent=None):
		parent = parent or self
		assert isinstance(label, basestring)
		assert isinstance(key, str)
		assert actionGroup is None or isinstance(actionGroup, QtGui.QActionGroup)
		assert isinstance(checkable, bool)
		if callback is None:
			callback = lambda x: self.setSettingsValue(key, x)
		else:
			assert(callable(callback))
			assert not isinstance(callback, QtGui.QActionGroup)
		action = qth.makeAction(parent, label, callback,
		                        checkable=checkable, checked=checked,
		                        tooltip=tooltip)
		self._actions[key] = action
		if actionGroup:
			actionGroup.addAction(action)
		#parent.addAction(action)
		action.setEnabled(enabled)
		return action

	def updateSettingsMenu(self):
		_PREFSLOG.debug('')
		settings = self.settings()
		for key, action in self._actions.items():
			value = self.settings().get(key, False)
			action.setChecked(value)
