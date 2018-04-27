import os, time, sys
import warnings
import qshot
from qshot import C
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.config as CONFIG
from qshot.qt import QtCore
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)
from qshot.lib.dicts import DictMixin

DRAGDROP_HACK_USJA_BUSJA = {}
_marker = object

class GuiConfig(object):
	_QSETTINGS_ID = [qshot.__id2__, 'OLD_CONFIG']
	__shared_state = {}
	__debug = register_logger(_LOGNAME+'.Config').debug
	#import qshot.api.cache as api_cache
	#projects = api_cache.ProjectCache()
	_projects = None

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
	        C.mediaviewer_separate_window: True,
	        C.mediaviewer_reuse_window: True
	    },
	    'playback': {
	        'play_with':       'rv',
	        'fullscreen':      False,
	        'quicktime_in_rv': True,
	        'session_beta':    True,
	        'format':          'proxy',
	        'play_audio':      True,
	        'rvpush':          'set',
            'skip_omit':       False,
            'skip_subshots':   False,
	        'audio_offset':     0,
	        'take_version':     '1k',
	        'matte':            (None,None),
	        'playback_range':   {},
	        'handle_length':    {'default': (2,2),
	                             'solan':   {'default': (6,6)},
	                             'solan2': {
	                                 'animatic': (0,0),
	                                 'default': (10,10)
	                              },
	                             'hakkebakke': {
	                                 'animatic': (0,0),
	                                 'default': (10,10)
	                              },
	                             'knutsen': {
	                                 'default': (2,2),
	                                 'layout': (2,2),
	                             }}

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
			self.get_saved_settings()
		self.set_defaults()

		self.savedQsettings['playback']['audio_offset'] = 0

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
		# Damnit - settings are saved with different ids:
		#  self.app_id - ('qScripts', 'qShot_3.0-beta17x')
		#  self._QSETTINGS_ID - ['qshot', '3.0']
		# just screw this, fix later

		##qsettings1 = QtCore.QSettings(*self._QSETTINGS_ID)
		qsettings2 = QtCore.QSettings(*self._QSETTINGS_ID)
		try:
			##settings1 = dict((k, qsettings1.value(k)) for k in qsettings1.allKeys())
			settings2 = dict((k, qsettings2.value(k)) for k in qsettings2.allKeys())
		except TypeError as err:
			# TypeError: unable to convert a C++ 'PySide::PyObjectWrapper' instance to a Python object #
			warnings.warn(repr(err))
			##qsettings1.clear()
			qsettings2.clear()
			return

		##if any(['QVariant' in str(x) for x in settings1.values()]):
		##	warnings.warn('Saved QSettings (1) contains QVariant. Restoring to default')
		##	qsettings1.clear()
		if any (['QVariant' in str(x) for x in settings2.values()]):
			warnings.warn('Saved QSettings (2) contains QVariant. Restoring to default')
			qsettings2.clear()

	@property
	def projects(self):
		if not self._projects:
			import qshot.api.cache as api_cache # lazy import
			self.__class__._projects = api_cache.ProjectCache()
		return self._projects


	def get_saved_settings(self):
		tm = time.time()
		self.__debug('')
		if qshot.QT_VERSION=='PyQt4':
			self._fixStupidSettings()
		exe = sys.executable.lower()

		settings = {}
		qsettings = QtCore.QSettings(*self._QSETTINGS_ID)
		qsettings.remove('solan_seqCol_hack')

		for k in qsettings.allKeys():
			if k=='mainwindow_instance': # ugly old bug, long gone
				raise Exception("qsettings.remove('mainwindow_instance') # breakpoint 2015-12")
			else:
				try:
					settings[k] = qsettings.value(k)
				except TypeError as err:
					# possibly a QVariant error, or switching PySide/PyQt
					print 'ERROR Config.get_saved_settings:', repr(err)

		settings['last_version_used'] = qshot.__version__.split(' ')[0]
		# QS2, APRIL 2018
		#if settings.get('last_version_used') != qshot.__version__.split(' ')[0]:
		#	settings['last_version_used'] = qshot.__version__.split(' ')[0]
		#	# such a goddamn hack
		#	self._deleteOutdatedSettings(qsettings, settings)

		if settings.get('doc_version') != qshot.__doc_version__:
			# Show docs on startup if they have been updated since last session
			settings.pop('initial_page', None)

		if os.getenv('QSHOT_SQLITE'):
			settings.pop('initial_page', None)

		if settings.get('initial_page')=='Candidate':
			# Avoid getting password question when starting Qshot
			settings['initial_page'] = 'Help'

		settings.pop('gridDefaults', None)
		settings.pop('restore_defaults', None)
		settings['last_version_used'] = qshot.__version__.split(' ')[0]
		settings['doc_version'] = qshot.__doc_version__

		if 'dragDrop' not in settings: #239
			settings['dragDrop'] = self._defaults['dragDrop']

		# hack hack hack hack hack hack hack hack hack hack
		if not DRAGDROP_HACK_USJA_BUSJA:
			DRAGDROP_HACK_USJA_BUSJA.update(settings['dragDrop'])

		prj  = settings.get('initial_project', 'hakkebakke') # stupid backwards compatibility fix
		prj = prj or 'hakkebakke'

		if isinstance(prj, dict):
			prj = prj['code']
		try:
			settings['initial_project'] = self.projects.get(prj)
		except qshot.FindOneError:
			# If spanking new db, no project exists
			settings['initial_project'] = None

		if os.getenv('QSHOT_SQLITE'):
			settings.pop('initial_project', None)
			settings.pop('initial_page', None)

##		# Clear saved settings whose format has changed
##		if len(settings.get('qgrid',{}))==1:
##			settings.pop('qgrid')
		_fix_string_bools(settings)
		self.savedQsettings = settings

		#self.__dict__.update(settings)
		self.__debug('Read settings in %s seconds'%round(time.time()-tm, 4))

	def set_defaults(self):
		self.__debug('')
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

		import qshot.gui.main_pages as main_pages
		for page_type in main_pages.PageManager.pages:
			self.savedQsettings['pages'].setdefault(page_type, {})

		for k,v in self._defaults['playback'].items():
			if k not in self.savedQsettings['playback']:
				self.savedQsettings['playback'][k] = v

		handle_length = self.savedQsettings['playback'].get('handle_length')
		if not handle_length or isinstance(handle_length, (int,long)):
			self.savedQsettings['playback']['handle_length'] = self._defaults['playback']['handle_length']

		if 'quicktime' not in self.savedQsettings['playback']:
			self.savedQsettings['playback']['quicktime'] = {
			    'play_with_rv': False,
			    'play_with_quicktime': True,
			    'auto_load': False,
			    'auto_play': True,
			    'loop': False,
			    'play_audio': True
			}
		self.savedQsettings['playback'].setdefault('play_audio', True)
		self.savedQsettings['playback'].pop('audio', None)
		self.savedQsettings['playback']['quicktime'].setdefault('play_audio', True)
		self.savedQsettings['playback']['play_with'] = 'rv'



	def save(self):
		self.__debug('')
		tm = time.time()
		SAVE = self.savedQsettings

		if hasattr(self, '_RESTORED_DEFAULTS'):
			# The user has just restored defaults. don't save prefs if that's the
			# case, so we don't write the current settings over again.
			self.__debug('Cancel settingsWrite')
			qsettings = QtCore.QSettings(*self._QSETTINGS_ID)
			qsettings.setValue('restore_defaults', True)
			return

		qsettings = QtCore.QSettings(*self._QSETTINGS_ID)

		if not self._standalone and hasattr(self.app18, 'page'):
			SAVE['initial_page'] = self.app18.page().page_type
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
					qsettings.setValue(k, v['id'])
				else:
					if k=='entitylist_selections':
						v.pop('project',None) # fuckit
					else:
						raise TypeError('Cannot save Entity instance to QSettings: %s = %s' % (k,v))
			else:
				qsettings.setValue(k, v)

		if not self._standalone:
			self.save_pages(qsettings)
		self.save_widgets(qsettings)
		self.save_grids(qsettings)
		qsettings.setValue('solan_seqCol_hack', True)
		qsettings.setValue('dragDrop', self.savedQsettings['dragDrop'])
		qsettings.setValue('fontSize', getattr(self,'fontSize', None))
		print('Saved settings in %s seconds'%round(time.time()-tm, 4))

		# New style DbSettings. This is still being tested, only implemented for a couple of things
		#self.dbsettings = DbSettings(self)

		return qsettings


	def save_pages(self, qsettings):
		if not hasattr(self._parent, 'pages'):
			return
		page_settings = qsettings.value('pages')
		if not page_settings:
			page_settings = self.savedQsettings['pages']

		# save default step for each Shot page
		for projectname, shotpage in self._parent.pages.pages['Shot'].items():
			page_settings['Shot'].setdefault(projectname, {})
			page_settings['Shot'][projectname]['step'] = shotpage.step

		# save task filter settings
		# sidebars are saved differently, on a per box basis, on Shot, Version pages
		# Fix this another day, man
		qsettings.setValue('pages', page_settings)


	def save_widgets(self, qsettings=None):
		self.__debug('')
		qsettings = qsettings or QtCore.QSettings(*self._QSETTINGS_ID)
		import qshot.qt.widgets.stateful as stateful

		def getEntitylistWidgets_HACH_JADDA_JADDA(topWidget):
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
					for c in widget.children():
						recurse_children(c)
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
				print 'nada', entlist, entlist.selectedEntities()
				continue
			key = (cnf['project']['id'], cnf['page_type'])
			sel_ent_lists[key] = entlist.selectedEntities()

		qsettings.setValue('entitylist_selections', sel_ent_lists)

		for widget in widgets:
			if hasattr(widget, 'saveSettings'):
				if hasattr(widget, 'save_settings'):
					raise Exception('save_settings')
				# call the saveSettings method on each widget that has one
				if not hasattr(widget, 'XTreeWidget'):
					widget.saveSettings()

			elif hasattr(widget, 'saveSidebarSettings'):
				# sidebars curretly have a silly name for the saveSettings method
				# thats just to make searching tyhe code easier
				if hasattr(widget, 'saveSettings'):
					raise Exception('saveSettings')
				widget.saveSidebarSettings()
			else:
				widget.save_settings()

		widgetdata = stateful.getStates(self._parent.centralWidget())
		SAVE = qsettings.value('widgets', {})
		SAVE.update(widgetdata)
		qsettings.setValue('widgets', SAVE)


	def save_grids(self, qsettings):
		self.__debug('')

		def getGrids(topWidget):
			import qshot.qgrid2.view as qgrid_view

			grids = []
			def recurse_children(widget):
				if isinstance(widget, qgrid_view.TreeView):
					grids.append(widget.CONTROLLER)
				else:
					try:
						for c in widget.children():
							recurse_children(c)
					except:
						pass
			recurse_children(self._parent)#, is_stateful)
			return grids

##		grids = getGrids(self._parent)
##		for grid in grids:
##			#try:
##			grid.savedSettings.saveGridSettings()
##			#except Exception as err:
##			#	print 'GuiConfig.save_grids', repr(err)

	def restore(self):
		self.__debug('')
		settings = QtCore.QSettings(*self._QSETTINGS_ID)
		settings.clear()
		self._RESTORED_DEFAULTS = True

	def _deleteOutdatedSettings(self, qsettings, settings):
		from fnmatch import fnmatch
		for k, v in settings.items():
			if fnmatch(k, 'views:*-Render/*'):
				print 'Render prefs hack 2018', k
				settings.pop(k)
				qsettings.remove(k)


def _fix_string_bools(x):
	if isinstance(x, dict):
		for k,v in x.items():
			if v in ('true','True'):
				print 'SETTING',k,v, '>', True
				x[k] = True
			elif v in ('false','False'):
				print 'SETTING',k,v, '>', False
				x[k] = False
			elif isinstance(v, dict):
				_fix_string_bools(v)


class SettingsMenu(QtGui.QMenu):
	_what = 'playback'
	settingChanged = QtCore.Signal(dict)

	def __init__(self, parent, app, config_page):
		super(SettingsMenu, self).__init__(parent)
		self.DICT = self.__dict__
		self.setTearOffEnabled(True)
		self.app18 = qshot.connect_app2018(self, app)
		self.config_page = config_page
		self.actions = {}
		self.build()

	def settings(self):
		return self.app18.global_config.savedQsettings[self._what]

	def setValue(self, what, value, blockSignals=False):
		self.settings()[what] = value
		if not blockSignals:
			self.update()
		self.settingChanged.emit({what: value})

	def showEvent(self, event):
		##import pprint
		##pprint.pprint(self.settings())
		self.update()

	def createAction(self, label, key, actionGroup=None,
	                 callback=None, enabled=True,
	                 checked=None, tooltip='', parent=None):
		parent = parent or self
		if callback is None:
			callback = lambda x: self.setSettingsValue(key, x)
		action = qth.makeAction(parent, label, callback,
		                        checkable=True, checked=checked,
		                        tooltip=tooltip)
		self.actions[key] = action
		if actionGroup:
			actionGroup.addAction(action)
		#parent.addAction(action)
		action.setEnabled(enabled)
		return action

	def updateSettingsMenu(self):
		settings = self.settings()
		for key, action in self.actions.items():
			value = self.settings().get(key, False)
			action.setChecked(value)


class __DbSettings(object):

	def save(self):
		# Save color settings on a per project and per user basis, although
		# this hasn't actually beeen implemented yet
		data = {
		    'user': {
		        'project': {
		            'step_colors': {
		                '_default': 'Dark Muted (default)',
		                '_schemes': ['Dark Muted (default)',
		                             'Dark Strong'],
		                '_default_schemes': ['Dark Muted (default)',
		                                     'Dark Strong'],

		                'schemes': {
		                    'Dark Muted (default)': {
		                        'default':   {'rgb': (87, 92, 117)},
		                    }
		                }
		            }
		        }
		    }
		}


##		def recurseWidgets(topWidget):
##			try:
##				for c in topWidget.children():
##					try:
##						if isinstance(c, QtGui.QWidget):
##					recurseWidgets(c)
##			except:
##				pass
##		recurseWidgets(self.widget)

## We must have a nested function (function inside a function).
## The nested function must refer to a value defined in the enclosing function.
## The enclosing function must return the nested function.
## def a():
## 	x = 1
## 	def b():
## 		print x
## 	return b
## func = a()
## func()