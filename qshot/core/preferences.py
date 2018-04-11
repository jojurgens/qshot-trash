__all__ = ['Preferences']

import warnings
import qshot

class Preferences(object):
	"""Save user settings to database. Qshot mostly uses QSettings, but we will
	be changing to saving preferences to db, so that user settings remain the
	same on all machines"""
	def __init__(self, app, preference_defaults, save_prefs_to_db):
		if not isinstance(app.id_2018, (list, tuple)):
			qshot.RAISE_HELL('App has no version number - settings will not be saved')
		#self._save_prefs_to_db = save_prefs_to_db
		self._app = app # app ok

		# The following are set when reading prefs - but we set them here to help
		# with code completion in Wing/PyCharm
		self.children = {}
		self.sidebars = {}
		self.widgets = {}

		if save_prefs_to_db:
			self._settings = DbSetting(self._app.id_2018)
		else:
			self._settings = QtSettings(self._app.id_2018)
		for k, v in self._settings.settings().items():
			self.__dict__[k] = v

		self._stateful_widgets = {}

##		name, version = self._id_2018 = id_2018
##
##		# Setting are saved with QSettings by default, or to the database.
##		if save_prefs_to_db:
##			self._user_settings = qshot.LoggedInUser.user.settings
##			if not self._user_settings:
##				# no data exists yet - first time this is run
##				self._user_settings = {}
##			self._user_settings.setdefault(name, {})
##			self._user_settings[name].setdefault(version, {})
##		else:
##
##		# The following are changed once we replace `self.__dict__` with
##		# `self._user_settings` - we just have it here to get syntax completion
##		self.widgets = {}
##		self.mediaviewer = {}
##
##		# Apply `self._user_settings` to `self` or use defaults
##		self.__dict__.update(self._user_settings[name][version])
##		self._qshot_version = qshot.__version__
##
##		if preference_defaults:
##			for code, data in preference_defaults.items():
##				if not self.__dict__.get(code):
##					self.__dict__[code] = data.copy()

	_marker = object()
	def get(self, key, default=_marker):
		if key in self.__dict__:
			return self.__dict__[key]
		elif key in self.children.keys():
			return self.children[key]
		elif key in self.sidebars.keys():
			return self.sidebars[key]
		elif default != self._marker:
			return default
		raise KeyError(key)

	def keys(self):
		return self.__dict__.keys()

	def __getitem__(self, key, value):
		return self.__dict__[key]

	def __setitem__(self, key, value):
		self.__dict__[key] = value

	def save(self, echo=False):
		current_settings = self._settings.settings()
		data = self.__dict__.copy()
		[data.pop(k) for k in data.keys() if k.startswith('_')]

		children = {}
		for item in self._app.registry.connected_list:
			if any([hasattr(item, x) for x in ('getPreferences',
			                                   'currentState',
			                                   'thisFuckingPrefsSavingRefactor')]):
				name = self._validate_widget(item)

				if name in children:
					raise RuntimeError('Duplicate objectName: %s' % name)
				elif hasattr(item, 'getPreferences'):
					prefs = item.getPreferences()
				else:
					# StatefulWidget
					prefs = item.currentState()

				if prefs==qshot.C.restore_defaults: # eh, forgot how this was supposed to work
					children.pop(name, None)
				elif prefs:
					children[name] = prefs

			data['children'].update(children)
			self.children.update(children)

		for name, widget in self._stateful_widgets.items():
			self.widgets[name] = widget.statefulSettings()

		builtSidebars = self.save_sidebars()
		data['sidebars'].update(builtSidebars)
		# Parts of the prefs are still in the old GuiConfig system, so call save
		# on that as well. The actual data will be written by this class.
		if hasattr(self._app, 'global_config'):
			self._app.global_config.save()
		data = data.copy()
		#for k in data.keys():
		#	if k.startswith('_') or k.startswith('OVERRIDE'):
		#		data.pop(k)
		self._settings.save(data, echo=echo)

	def _validate_widget(self, item):
		if not hasattr(item, 'objectName'):
			raise RuntimeError('Trying to save preferences on object with no objectName property or method')
		if callable(getattr(item, 'objectName')):
			name = item.objectName()
		else:
			name = item.objectName
		if not name:
			raise RuntimeError('name is empty')
		if not isinstance(name, basestring):
			raise TypeError('objectName')
		return name

	def save_sidebars(self, echo=False):
		# IDE navigation helpers
		import qshot.gui.pages.sidebar as sidebar
		import qshot.gui.pages.sidebar_box2
		import qshot.gui.pages.sidebar_filters
		import qshot.gui.pages.sidebar_filters as sbf
		import qshot.gui.pages.sidebar_filters_compat
		import qshot.gui.pages.sidebar_seqlist
		import qshot.gui.pages.sidebar_widgets
		import qshot.gui.pages.filterwidgets
		import qshot.gui.taskfilters
		import qshot.entities.shot.page.shot_sidebar
		import qshot.entities.shot.page.shot_sidebar_scratch
		import qshot.entities.shot.page.shot_sidebar_sm_quicksearch

		import qshot.entities.task.page.task_sidebar as task_sidebar
		import qshot.entities.task.page.task_sidebar_box as task_sidebar_box
		import qshot.entities.task.page.task_sidebar_load
		import qshot.entities.task.page.task_sidebar_thread_load

		import qshot.entities.note.page.note_sidebar as note_sidebar

		sidebar.SideBar.appPrefs_sidebarGetState # Save filterBox order and collapse state
		task_sidebar.SideBar.appPrefs_sidebarGetState
		note_sidebar.SideBar.appPrefs_sidebarGetState

		sidebar.SideBar.settings # geometry/state
		sidebar.SideBar.applySidebarSettings # calls box.applyBoxSettings
		sidebar.SideBar.get_standard_filters
		sidebar.SideBar.getSidebarFilters; sbf.getSidebarFilters

		# ---------------------------------------------------------------------

		sidebars = {}
		for item in self._app.registry.connected_list:
			if any([hasattr(item, x) for x in ('appPrefs_sidebarGetState',
			                                   #'saveBoxSettings',
			                                   #'thisFuckingPrefsSavingRefactor'
			                                   )]):

				name = self._validate_widget(item)
				if name in sidebars:
					raise RuntimeError('Duplicate objectName: %s' % name)

				if hasattr(item, 'appPrefs_sidebarGetState'):
					prefs = item.appPrefs_sidebarGetState()
					prefs # breakpoint 2018-04-03
##				elif hasattr(item, 'saveBoxSettings'):
##					prefs = item.saveBoxSettings()

				if prefs==qshot.C.restore_defaults: # eh, forgot how this was supposed to work
					sidebars.pop(name, None)
				elif prefs:
					sidebars[name] = prefs
		return sidebars

##	def get_widget_pref(self, widget):
##		if hasattr(widget, '_WIDGETNAMEX'):
##			assert widget._WIDGETNAMEX == widget.objectName()
##		assert hasattr(widget, 'applySettings2018')
##		assert hasattr(widget, 'app2018')
##
##		name = widget.objectName()
####		if name in self._stateful_widgets and self._stateful_widgets[name] is not widget:
####			qshot.RAISE_HELL('Stateful widget with duplicate name')
##
##		self.children[name] = widget
##		self.widgets.setdefault(name, {})
##		return self.widgets[name]

	def _fix_string_bools(self, data):
		if isinstance(data, dict):
			for k,v in data.items():
				if v in ('true','True'):
					##print 'SETTING',k,v, '>', True
					data[k] = True
				elif v in ('false','False'):
					##print 'SETTING',k,v, '>', False
					data[k] = False
				elif isinstance(v, dict):
					self._fix_string_bools(v)

##def __App_save_preferences(self):
##	tm = time.time()
##	self.preferences2018.save()
##	if hasattr(self, '_child_apps'):
##		for app in self._child_apps:
##			if app.preferences2018:
##				app.preferences2018.save()
####	print 'SAVED USER PREFS {0:.2f}'.format(time.time()-tm)



class QtSettings(object):
	def __init__(self, id_2018):
		from qshot.qt.QtCore import QSettings
		self._id_2018 = id_2018
		self._qsettings = QSettings(*id_2018)
		#self._qsettings.clear()
		self._saved_settings = None

	def settings(self, refresh=False, echo=False):
		self._saved_settings = {}
		#return self._saved_settings
		if not self._saved_settings or refresh:
			for k in self._qsettings.allKeys():
				try:
					value = self._qsettings.value(k)
					self._saved_settings[k] = value
				except TypeError:
					warnings.warn('QVariant: %s' % k)

		if self._saved_settings:
			print self._saved_settings.keys()
			print self._saved_settings.get('children', {}).keys()
			print self._saved_settings.get('widgets', {}).keys()
		else:
			self._saved_settings = {}
		return self._saved_settings

	def save(self, data, echo=False):
		self._saved_settings.setdefault('children', {})
		for k, v in data.items():
			if echo:
				print '   save pref-  %s: ' % k,
				print v
			self._qsettings.setValue(k, v)
			self._saved_settings[k] = v
			##if k=='children':
			##	continue
##		self._qsettings.beginGroup('children')
##		for k, v in data['children'].items():
##			try:
##				print type(v), v
##				self._qsettings.setValue(k, v)
##				self._saved_settings['children'][k] = v
##			except TypeError as err:
##				print 'Error saving children/%s: %s' % (k, repr(err))
		self.settings()

class DbSettings(object):
	def __init__(self, id_2018):
		from qshot.qt.QtCore import QSettings
		self._qsettings = QSettings(*self.id_2018)

##		widget_values = {}
##		for k,v in self.widgets.items():
##			if v != {}:
##				widget_values[k] = v
##		data['widgets'] = widget_values
##
##		name, version = self._id_2018
##
##		saved_settings = qshot.LoggedInUser.user.settings
##		if not saved_settings:
##			# no data exists yet - first time this is run
##			saved_settings = {}
##		saved_settings.setdefault(name, {})
##		saved_settings[name][version] = data
##
##		qshot.LoggedInUser.user.settings = saved_settings
##		qshot.LoggedInUser.user.commit()

if __name__=='__main__':
	import time
	import uuid

	class SomeObject(object):
		def __init__(self, app):
			self.app = qshot.connect_app2018(self, app)

		def objectName(self):
			return 'SomeFunkyObject'

		def getPreferences(self):
			return {'dritt1': time.time(),
			        'dritt2': str(uuid.uuid1())}

	class AnotherObject(SomeObject):
		objectName = 'AnotherFunkyObject'

	class HereWeGoAgain(SomeObject):
		def __init__(self, app, objectName):
			super(HereWeGoAgain, self).__init__(app)
			self.objectName = objectName


	from application import Application
	app = Application(id_2018=('AppTest', 'PrefsTest'))
	app.preferences2018.keys()

	obj1 = SomeObject(app)
	obj2 = AnotherObject(app)
	obj3 = HereWeGoAgain(app, 'I Like this Object')

	prefs = app.preferences2018
	prefs.test_pref = time.time()
	prefs.save()
	abs