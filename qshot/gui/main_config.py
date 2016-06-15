import os, time, sys
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.config as CONFIG
from qshot.qt import QtCore
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)
from qshot.lib.dicts import DictMixin
import qshot.api.cache as api_cache

DRAGDROP_HACK_USJA_BUSJA = {}
_marker = object

class GuiConfig(object):
	__shared_state = {}
	__debug = register_logger(_LOGNAME+'.Config').debug
	projects = api_cache.ProjectCache()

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
	    'playback': {
	        'play_with':       'rv',
	        'fullscreen':      False,
	        'quicktime_in_rv': True,
	        'session_beta':    True,
	        'format':          'proxy',
	        'play_audio':      True,
	        'rvpush':          'set',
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
	        'Shot':    'thumbnail_240', # nukeReadNode
	        'Version': 'thumbnail_240', # nukeReadNode
	        'Take':    'thumbnail_240',
	        'Movie':   'movie',
	    }
    }

	def __init__(self, parent,
	             clear_settings=False,
	             standalone=False,
	             app_id=None,
	             APP=None):
		self.__dict__ = self.__shared_state
##		if self.__shared_state:
##			self.APP.global_config = self
##			if APP.__id__ != self.app_id:
##				raise qshot.FUCK_THIS_SHIT('app_id')
##		else:
##			self.__debug('')

		self._parent = parent
		self._standalone = standalone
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
			self.savedQsettings = {}
		else:
			self.get_saved_settings()
		self.set_defaults()

		self.savedQsettings['playback']['audio_offset'] = 0

	def __repr__(self):
		return ('Config(None, app_id=%s, app_id_REFACTOR_2015=%s'
		        % (self.app_id, self.app_id_REFACTOR_2015))

	def get(self, key, default = _marker):
		if default != _marker:
			return self.savedQsettings.get(key, default)
		return self.savedQsettings.get(key)

	def __getitem__(self, key):
		return self.savedQsettings.get(key)

	def get_saved_settings(self):
		tm = time.time()
		self.__debug('')
		exe = sys.executable.lower()

		settings = {}
		qsettings = QtCore.QSettings(*self.app_id)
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

		if settings.get('last_version_used', '').split(' ')[0] != qshot.__doc_version__\
		   and 'beta' not in qshot.__doc_version__:
			settings.pop('initial_page', None)
			settings['last_version_used'] = qshot.__version__

		if settings.get('doc_version') != qshot.__doc_version__:
			# Show docs on startup if they have been updated since last session
			settings.pop('initial_page', None)

		if os.getenv('QSHOT_SQLITE'):
			settings.pop('initial_page', None)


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

		self.savedQsettings = settings

		#self.__dict__.update(settings)
		self.__debug('Read settings in %s seconds'%round(time.time()-tm, 4))

# doesnt work?
# bunch of code existed here for fixing crashes; look in the git history 2014-10-05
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
		set_values(self.savedQsettings, self._defaults)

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


	def save(self):
		self.__debug('')
		tm = time.time()
		SAVE = self.savedQsettings

		if hasattr(self, '_RESTORED_DEFAULTS'):
			# The user has just restored defaults. don't save prefs if that's the
			# case, so we don't write the current settings over again.
			self.__debug('Cancel settingsWrite')
			qsettings = QtCore.QSettings(*self.app_id)
			qsettings.setValue('restore_defaults', True)
			return

		qsettings = QtCore.QSettings(*self.app_id)

		if not self._standalone:
			SAVE['initial_page'] = self.APP.page().page_type
			SAVE['initial_project'] = self._parent.project['code']

			if self._parent._unMaximisedSize:
				self._parent.hide()
				self._parent.toggleMaximize()
		SAVE['main_window']['geometry'] = self._parent.saveGeometry()
		SAVE['main_window']['state'] = self._parent.saveState(1)

		for k, v in SAVE.items():
			if k=='APP':
				continue
			if k.startswith('_') or k.startswith('OVERRIDE'):
##				print 'remove:  ',k,v
				qsettings.remove(k)
			elif isinstance(v, QtGui.QWidget):
				continue
##			elif k == 'initial_project':
####				print 'setValue:',k,v.code
##				try:
##					qsettings.setValue('initial_project', v['code'])
##				except Exception as err:
##					print 'Failed to save initial_project setting:', repr(err)
			elif 'Entity' in str(v):
				if k=='initial_project':
					qsettings.setValue(k, v['id'])
				else:
					raise TypeError('Cannot save Entity instance to QSettings: %s = %s' % (k,v))
			else:
##				print 'setValue:',k,v
				qsettings.setValue(k, v)

		if not self._standalone:
			self.save_pages(qsettings)
		self.save_widgets(qsettings)
		self.save_grids(qsettings)
		qsettings.setValue('solan_seqCol_hack', True)
		qsettings.setValue('dragDrop', self.savedQsettings['dragDrop'])
		print('Saved settings in %s seconds'%round(time.time()-tm, 4))
		return qsettings


	def save_pages(self, qsettings):
		page_settings = qsettings.value('pages')
		if not page_settings:
			page_settings = self.savedQsettings['pages']

		# save default step for each Shot page
		for projectname, shotpage in self._parent.pages.pages['Shot'].items():
			page_settings['Shot'].setdefault(projectname, {})
			page_settings['Shot'][projectname]['step'] = shotpage.step

		# save task filter settings
		# sidebars are saved differently, on a per box basis, on Shot, Version pages
##		task_page = self._parent.pages.pages['MyTasks']
##		if task_page:
##			page_settings['Task']['filters'] \
##			    = task_page.sidebar._save_gui_settings_on_close_balooba_haha()
##			page_settings['Task']['filters']['saved_by_main'] = True
		qsettings.setValue('pages', page_settings)


	def save_widgets(self, qsettings=None):
		self.__debug('')
		qsettings = qsettings or QtCore.QSettings(*self.app_id)
		import qshot.qt.widgets.stateful as stateful

		def getEntitylistWidgets_HACH_JADDA_JADDA(topWidget):
			import qshot.gui.pages.sidebar_seqlist as sb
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
				print 'nada', entlist, entlist.selected_entities()
				continue
			key = (cnf['project']['id'], cnf['page_type'])
			#print key, entlist.selected_entities()
			sel_ent_lists[key] = entlist.selected_entities()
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
			if qshot.QGRID1:
				import qshot.qgrid.view as qgrid_view
			else:
				import qshot.qgrid2.view as qgrid_view
			grids = []
			def recurse_children(widget):
				if isinstance(widget, qgrid_view.TreeView):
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
		settings = QtCore.QSettings(*self.app_id)
		settings.clear()
		self._RESTORED_DEFAULTS = True


##		def recurseWidgets(topWidget):
##			try:
##				for c in topWidget.children():
##					try:
##						if isinstance(c, QtGui.QWidget):
##					recurseWidgets(c)
##			except:
##				pass
##		recurseWidgets(self.widget)
