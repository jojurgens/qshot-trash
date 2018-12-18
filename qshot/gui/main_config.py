import time, sys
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
import qshot.qgrid.config as qgrid_config



DRAGDROP_HACK_USJA_BUSJA = {}

class Config(DictMixin):
	__shared_state = {}
	__debug = register_logger(_LOGNAME+'.Config').debug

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
	        'matte':            (None, None),
	        'playback_range':   {},
	        'show_selected_step_only': False,
	        C.RV_FAST:          False,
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
	    }
    }

	def __init__(self, parent, clear_settings=False, APP=None):
		self.__dict__ = self.__shared_state
		if self.__shared_state:
			return
		self.__debug('')

		self._parent = parent
		#-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-
		if APP:
			if not qshot.MEGA:
				raise RuntimeError('MEGA')
			self.APP = APP
			self.APP.global_config = self
			self.app_id = APP.__id__
			self.app_id_REFACTOR_2015 = APP.__id__
		else:
			if qshot.MEGA:
				raise RuntimeError('MEGA')
			self.app_id = app_id or qshot.__id__
			self.app_id_REFACTOR_2015 = self.app_id
		#-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-
		if clear_settings:
			self._saved_settings = {}
		else:
			self.get_saved_settings()
		self.set_defaults()


	def get_saved_settings(self):
		self.__debug('')
		tm = time.time()
		exe = sys.executable.lower()

		settings = {}
		qsettings = QtCore.QSettings(*qshot.__id__)

		for k in qsettings.allKeys():
			if k=='mainwindow_instance': # ugly old bug, long gone
				qsettings.remove('mainwindow_instance') # breakpoint 2015-12
			else:
				try:
					settings[k] = qsettings.value(k)
				except TypeError as err:
					# possibly a QVariant error
					print 'ERROR Config.get_saved_settings:', repr(err)

		##if settings.get('last_version_used') != qshot.__detailed_version__:
		##	qsettings.clear()
		##	settings = {}
		if settings.get('last_version_used') != qshot.__version__.split(' ')[0]:
			settings['last_version_used'] = qshot.__version__.split(' ')[0]
			# such a goddamn hack
			self._deleteOutdatedSettings(qsettings, settings)

		settings.pop('gridDefaults', None)
		settings.pop('restore_defaults', None)

		if settings.get('doc_version') != qshot.__doc_version__:
			# Show docs if they have been updated since last time qshot ran on this machine
			settings.pop('initial_page', None)

		if settings.get('initial_page')=='Candidate':
			# Avoid getting password question when starting Qshot
			settings['initial_page'] = 'Help'












		settings['initial_page'] = 'Help'











		settings['last_version_used'] = qshot.__version__.split(' ')[0]
		settings['doc_version'] = qshot.__doc_version__

		# stupid backwards compatibility fix
		prj  = settings.get('initial_project', CONFIG.default_projects['solan2'])
		if prj and 'technique' not in prj:
			if prj['code'] in ('solan','solan2','hakkebakke'):
				prj['technique'] = 'Stop Motion'
			else:
				prj['technique'] = '3d'
			prj['hello238'] = '303ke303'

		if 'dragDrop' not in settings:
			settings['dragDrop'] = self._defaults['dragDrop']
		self._saved_settings = settings

		# hack hack hack hack hack hack hack hack hack hack
		if not DRAGDROP_HACK_USJA_BUSJA:
			DRAGDROP_HACK_USJA_BUSJA.update(settings['dragDrop'])
		self.__dict__.update(settings)
		self.__debug('Read settings in %s seconds'%round(time.time()-tm, 4))

##	def _copy_settings_from_previous(self, settings):
##		'''When launching a new version for the first time, copy over settings
##		from previously used one (if any). Do not copy grid settings, since
##		that just leads to a world of pain if columns have been added or removed.
##
##		TODO: Some way of counting columns, to detect if columms have changed.
##		TODO: This doesnt seem to work with everything - Splitter positions, for example'''
##		previous_qsettings = QtCore.QSettings(*qshot.__id_previous__)
##		for k in dict((k, previous_qsettings.value(k)) \
##	                             for k in previous_qsettings.allKeys()):
##			settings[k] = previous_qsettings.value(k)
##			#if not k.startswith('views:'):
##			#	settings[k] = previous_qsettings.value(k)
##		print 'Copied %i settings from %s' % (len(settings), qshot.__id_previous__)
##		return settings

	def set_defaults(self):
		self.__debug('')
		def set_values(slef, values):
			for k, v in values.items():
				if k in slef and slef[k] is not None:
					continue
				if k=='initial_project':
					slef[k] = v
				elif isinstance(v, dict):
					slef[k] = set_values(slef.get(k,{}), v)
				elif k not in slef:
					slef[k] = v
			return slef
		set_values(self, self._defaults)

		if 'pages' not in self:
			self.pages = {}

		import qshot.gui.main_pages as main_pages
		for page_type in main_pages.PageManager.pages:
			self.pages.setdefault(page_type, {})

		for k,v in self._defaults['playback'].items():
			if k not in self.playback:
				self.playback[k] = v

		handle_length = self.playback.get('handle_length')
		if not handle_length or isinstance(handle_length, (int,long)):
			self.playback['handle_length'] = self._defaults['playback']['handle_length']

		if 'quicktime' not in self.playback:
			self.playback['quicktime'] = {
			    'play_with_rv': False,
			    'play_with_quicktime': True,
			    'auto_load': False,
			    'auto_play': True,
			    'loop': False,
			    'play_audio': True
		}
		self.playback.setdefault('play_audio', True)
		self.playback.pop('audio', None)
		self.playback['quicktime'].setdefault('play_audio', True)
		self.playback['play_with'] = 'rv'
		self.playback['audio_offset'] = 0



	def save(self):
		self.__debug('')
		tm = time.time()

		if hasattr(self, '_RESTORED_DEFAULTS'):
			# The user has just restored defaults. don't save prefs if that's the
			# case, so we don't write the current settings over again.
			self.__debug('Cancel settingsWrite')
			qsettings = QtCore.QSettings(*qshot.__id__)
			qsettings.setValue('restore_defaults', True)
			return

		qsettings = QtCore.QSettings(*qshot.__id__)
		self.initial_page = self._parent.current_page().page_type
		if self.initial_page=='Candidate':
			# Avoid getting password question when starting Qshot
			self.initial_page = 'Help'
		self.initial_project = self._parent.project

		self.main_window['geometry'] = self._parent.saveGeometry()
		self.main_window['state'] = self._parent.saveState(1)

		for k, v in self.items():
			if k.startswith('_') or k.startswith('OVERRIDE'):
				qsettings.remove(k)
			elif isinstance(v, QtGui.QWidget)\
			     or v is self.APP:
				continue
			else:
				qsettings.setValue(k, v)

		self.save_pages(qsettings)
		self.save_widgets(qsettings)
		self.save_grids(qsettings)
		qsettings.setValue('solan_seqCol_hack', True)
		qsettings.setValue('dragDrop', self.dragDrop)
		qsettings.setValue('fontSize', getattr(self,'fontSize', None))
		print('Saved settings in %s seconds'%round(time.time()-tm, 4))
		return qsettings


	def save_pages(self, qsettings):
		if not hasattr(self._parent, 'pages'):
			return
		page_settings = qsettings.value('pages')
		if not page_settings:
			page_settings = self.pages

		# save default step for each Shot page
		for projectname, shotpage in self._parent.pages.pages['Shot'].items():
			page_settings['Shot'].setdefault(projectname, {})
			page_settings['Shot'][projectname]['step'] = shotpage.step

		# save task filter settings
		# sidebars are saved differently, on a per box basis, on Shot, Version pages
		task_page = self._parent.pages.pages['MyTasks']
		if task_page:
			page_settings['Task']['filters'] \
			    = task_page.sidebar._save_gui_settings_on_close_balooba_haha()
			page_settings['Task']['filters']['saved_by_main'] = True
		qsettings.setValue('pages', page_settings)


	def save_widgets(self, qsettings=None):
		self.__debug('')
		qsettings = qsettings or QtCore.QSettings(*qshot.__id__)
		import qshot.qt.widgets.stateful as stateful

		def getEntitylistWidgets_HACH_JADDA_JADDA(topWidget):
			import qshot.gui.pages.sidebar_seqlist as sb
			entitylists = []
			widgets = []
			def recurse_children(widget):
				if hasattr(widget, 'save_settings') or hasattr(widget, 'save_settings'):
					widgets.append(widget)
				if isinstance(widget, sb.SeqListWidget):
					entitylists.append(widget)
				try:
					for c in widget.children():
						recurse_children(c)
				except:
					pass
			recurse_children(topWidget)#, is_stateful)
			return entitylists, widgets

		# Remember EntityList selection hack @38k39x
		# This is used to save seqlists and similar in Sidebars.
		# Will be deprecated once we get rid of that ugly old Sidebar
		entitylists, widgets = getEntitylistWidgets_HACH_JADDA_JADDA(self._parent)
		sel_ent_lists = qsettings.value('entitylist_selections', {})
		sel_ent_lists = sel_ent_lists or {} # bug 2014-07-05
		for entlist in entitylists:
			cnf = entlist.config_page
			if not cnf:
				print 'nada', entlist, entlist.selected_entities()
				continue
			key = (cnf['project']['id'], cnf['page_type'])
			#print key, entlist.selected_entities()
			sel_ent_lists[key] = entlist.selected_entities()
		qsettings.setValue('entitylist_selections', sel_ent_lists)

		for widget in widgets:
			widget.save_settings()

		widgetdata = stateful.getStates(self._parent.centralWidget())
		savedata = qsettings.value('widgets', {})
		savedata.update(widgetdata)
		qsettings.setValue('widgets', savedata)


	def save_grids(self, qsettings):
		self.__debug('')

		def getGrids(topWidget):
			import qshot.qgrid.view as view
			grids = []
			def recurse_children(widget):
				if isinstance(widget, view.TreeView):
					grids.append(widget)
				else:
					try:
						for c in widget.children():
							recurse_children(c)
					except:
						pass
			recurse_children(self._parent)#, is_stateful)
			return grids
		grids = getGrids(self._parent)
		for grid in grids:
			grid.CONTROLLER.settingsSave()


	def restore(self):
		self.__debug('')
		settings = QtCore.QSettings(*qshot.__id__)
		settings.clear()
		self._RESTORED_DEFAULTS = True

	def _deleteOutdatedSettings(self, qsettings, settings):
		from fnmatch import fnmatch
		for k, v in settings.items():
			if fnmatch(k, 'views:*-Render/*'):
				print 'Render prefs hack 2018', k
				settings.pop(k)
				qsettings.remove(k)


##		def recurseWidgets(topWidget):
##			try:
##				for c in topWidget.children():
##					try:
##						if isinstance(c, QtGui.QWidget):
##					recurseWidgets(c)
##			except:
##				pass
##		recurseWidgets(self.widget)
class SettingsMenu(QtGui.QMenu):
	_what = 'playback'
	settingChanged = QtCore.Signal(dict)

	def __init__(self, parent, config_global, config_page):
		super(SettingsMenu, self).__init__(parent)
		self.DICT = self.__dict__
		self.setTearOffEnabled(True)
		self.config_global = config_global
		self.config_page = config_page
		self._actions = {}
		self._actionGroups = {}
		self.build()
		if hasattr(self, 'update'):
			self
		if hasattr(self, 'setValue'):
			self

	def settings(self):
		return getattr(self.config_global, self._what, {})

	def setSettingsValue(self, what, value, blockSignals=False):
		self.settings()[what] = value
		if not blockSignals:
			self.update()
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
		settings = self.settings()
		for key, action in self._actions.items():
			value = self.settings().get(key, False)
			action.setChecked(value)