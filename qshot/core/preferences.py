from qshot.qsix import basestring, long, cPickle

__all__ = ['Preferences']
import time
import datetime as dt
from copy import deepcopy

import qshot
import _qshot_bootstrap
from qshot import loggers
_PREFSLOG = loggers.getLogger('qshot.PREFS.core_preferences')

class _Constants(object):
	PROJECT = 'project2018'
CONSTANTS = _Constants()

class Preferences(object):
	"""
	Save user settings to database. Qshot mostly uses QSettings, but we will
	be changing to saving preferences to db, so that user settings remain the
	same on all machines.

	Note that *parts* of the settings are saved by the old main_config.GuiConfig
	class. As usual, this class here comes from a refactor that wasn't finished.
	"""
	_preference_defaults = {'prefs_from_core_Preferences': 'puke'}
	"""Defaults may be stored here or on the app""" # perhaps use only one

	_FUNKY_PREFS_REFACTOR_2020 = False # qload only, for now

	def __init__(self, app, preference_defaults, save_prefs_to_db):
		if not isinstance(app.id_2018, (list, tuple)):
			qshot.RAISE_HELL('App has no version number - settings will not be saved')
		_PREFSLOG.info(str(app))
		self._app = app # app ok
		self._cleared_settings = False

		# The following are set when reading prefs - but we set them here to help
		# with code completion in Wing/PyCharm. Note that these are QshotGui only - need to refactor
		if not self._FUNKY_PREFS_REFACTOR_2020:
			self.children = {}

		self.widgets = {}

		# Get saved settings. Currently, only QSettings are supported
		self._settings = self._get_settings()

		# Add all saved settings to this class. Note that the default values may
		# have been set already, to faciliate code completion and such. This has
		# the same effect as just defining defaults in a dict, so the saved
		# settings will always win
		for k, v in self._settings.settings().items():
			self.__dict__[k] = v

		self._stateful_widgets = {}

		if preference_defaults: # Set any defaults that have no saved value
			preference_defaults = deepcopy(preference_defaults)
			for k, v in deepcopy(self._preference_defaults).items():
				if k not in preference_defaults:
					preference_defaults[k] = v
		else:
			preference_defaults = deepcopy(self._preference_defaults)

		self._apply_defaults(self.__dict__, preference_defaults)

		if self._settings._saved_settings.get('last_version_used') != qshot.__version__.split(' ')[0]:
			self._force_restore_settings_hack()
		self.last_version_used = qshot.__version__.split(' ')[0]

	def _force_restore_settings_hack(self):
		if not self._FUNKY_PREFS_REFACTOR_2020:
			for k, entry in self.children.items():
				if 'NO_PROJECT/MyTasks-page' in k and '/grd' in k:
					entry['columnsHidden'] = []
					entry['columnsVisible'] = []


	def _apply_defaults(self, prefs, defaults):
		for k, v in defaults.items():
			if isinstance(v, dict):
				if k in prefs:
					self._apply_defaults(prefs[k], v)
				else:
					prefs[k] = v
			elif k not in prefs and k!='_meta':
				prefs[k] = v

	_marker = object()
	def get(self, key, default=_marker):
		_PREFSLOG.debug("Get preferences for '%s'" % key)
		# Hack - when creating a duplicate page, reuse prefs from first one
		# YOU STUPID BALL OF WOOL
		# I don't think this works - or has even been implemented
		##for x in '[1] [2] [3] [4] [5] [6] [7] [8] [9]'.split(' '):
		##	if x in key:
		##		key = key.replace(x, '[0]')
		##		break
		# Todo: When creating a NEW MultiPage, reuse the prefs for the CURRENTLY visible page
		if key in self.__dict__:
			x = self.__dict__[key]
		elif hasattr(self, 'children') and key in self.children.keys():
			x = self.children[key]
		elif hasattr(self, 'widgets') and key in self.widgets.keys():
			x = self.widgets[key]
		elif default != self._marker:
			x = default
		else:
			raise KeyError(key)
		try:
			_PREFSLOG.nag2('get %s: %s' % (key, str(x)[:50]))
		except UnicodeDecodeError as err:
			_PREFSLOG.nag2('get %s' % key)
		return x

	def keys(self):
		return list(self.__dict__)

	def __getitem__(self, key):
		return self.__dict__[key]

	def __setitem__(self, key, value):
		self.__dict__[key] = value

	def _get_settings(self):
		return QtSettings(self._app)

	def set_preference_value(self, key, value):
		self._settings.set_preference_value(key, value)

	def save_preferences(self):
		import qshot # stupid Python

		if self._FUNKY_PREFS_REFACTOR_2020:
			return self.save_preferences_2020()
		_PREFSLOG.debug("")
		if self._cleared_settings: # This is usually True if user has selected "Clear P" in gui. If so, do nothing
			return
		data = self.__dict__.copy() # Settings are stored on Preferences object. Should probably store it on one attr

		# Remove stuff on this class that are NOT actually prefs
		# Use list(sata.keys()) to avoid `dictionary changed size during iteration`` error
		[data.pop(k) for k in list(data.keys()) if k.startswith('_')]

		children, prefs = {}, {}
		for item in self._app.registry.connected_list:
			# Loop through all widgets that are known to app and call the relevant
			# save prefs methods on those that have any.
			if any([hasattr(item, x) for x in ('getPreferences','currentState')]):
				qshot.RAISE_HELL('getPreferences')
			# Really stupid method naming, to make locating things in the code
			# easier. Will rename it all at some point:
			if any([hasattr(item, x) for x in ('mainPageGetPreferences',
			                                   'getPreferences2020',
			                                   'getPreferences_grid',
			                                   'appPrefs_sidebarGetState',
			                                   'statefulWidgetState',
			                                   'thisFuckingPrefsSavingRefactor')]):
				name = self._validate_widget(item)

				if name in children:
					# unless objectName is unique
					if qshot.DEBUGMODE and not qshot.debug._ignoreDuplicateObjectName(name):
						print('Duplicate objectName: %s' % name)
					continue

				# The save preference methods are named differently, to make
				# them easier to locate when searching for usages.
				if hasattr(item, 'getPrefs2020'):
					prefs = item.getPrefs2020()
				elif hasattr(item, 'appPrefs_sidebarGetState'):
					prefs = item.appPrefs_sidebarGetState()
				elif hasattr(item, 'getPreferences_grid'):
					from qshot.qgrid import Controller, GridPreferences
					Controller.getPreferences_grid  # navigation helper
					GridPreferences.update  # navigation helper
					prefs = item.getPreferences_grid()
				elif hasattr(item, 'getPreferences2020'):
					prefs = item.getPreferences2020()
				elif hasattr(item, 'mainPageGetPreferences'):
					prefs = item.mainPageGetPreferences()
				else:
					# StatefulWidget - actually just splitter and subtabs widget
					prefs = item.statefulWidgetState()

				if prefs==qshot.constants.restore_defaults: # eh, forgot how this was supposed to work
					children.pop(name, None)
				elif prefs:
					children[name] = prefs

			data['children'].update(children)
			self.children.update(children)

		if self._stateful_widgets:
			qshot.RAISE_HELL('_stateful_widgets')
		for name, widget in self._stateful_widgets.items():
			self.widgets[name] = widget.statefulSettings()
		if 'sidebars' in data:
			qshot.RAISE_HELL('PREFS SIDEBAR')
		data.pop('sidebars', None) # huh?

		# Parts of the prefs are still in the old GuiConfig system, so call save
		# on that as well. The actual data will be written by that class.
		if hasattr(self._app, 'global_config'):
			self._app.global_config.saveGuiConfig()

		# Okay... So, the current system is to write prefs for
		# each widget/objectName. But what if we want to write directly to prefs
		# Maybe above should be getWidgetState and writing directly should be getPreferences
		#- or something along those lines
		# Just trying this out for now...
		for item in self._app.registry.connected_list:
			if hasattr(item, 'getPrefs2020'):
				qshot.RAISE_HELL('getPrefs2020')
				prefs = item.getPrefs2020()
				if any([k in data.keys() for k in prefs.keys()]):
					qshot.RAISE_HELL('Duplicate prefs entry: %s' % k)

		import qshot.qt.qsettings
		data['__qsettings'] = qshot.qt.qsettings.get_settings_debugdata(self._app)

		self._settings.saveAppPrefs(data)
		_PREFSLOG.debug("")

	def save_preferences_2020(self):
		_PREFSLOG.debug("")

		if self._cleared_settings:
			# This is usually True if user has selected "Clear Preferences" in gui. If so, do nothing
			return

		# Auto save state for widgets that have a getWidgetState method.
		# These are saved to the `widgets` dict, keyed by objectName
		widgets = {}
		connected = (self._app.registry.connected_list
					 if hasattr(self._app, 'registry')
					 else self._app._children)
		for item in connected:
			# Loop through all widgets that are known to app and call the relevant
			# getWidgetState on those that have that method.

			if hasattr(item, 'getWidgetState'):
				name = self._validate_widget(item)

				if name in widgets:
					qshot.RAISE_HELL('Duplicate objectName: %s' % name)
					continue

				state = item.getWidgetState()

				if state==qshot.constants.restore_defaults: # eh, forgot how this was supposed to work
					self.widgets.pop(name, None)
				elif prefs:
					self.widgets[name] = state

		for item in connected:
			if hasattr(item, 'getPrefs2020'):
				prefs = item.getPrefs2020()
				#if any([k in self.__dict__.keys() for k in prefs.keys()]):
				#	qshot.RAISE_HELL('Duplicate prefs entry: %s' % k)
				for k, v in prefs.items():
					setattr(self, k, v)

		# Settings are stored on Preferences object. Should probably store it on one attr
		#data = self.__dict__.copy() # Settings are stored on Preferences object. Should probably store it on one attr
		#[data.pop(k) for k in viewkeys(data) if k.startswith('_')] # Remove stuff on this class that are NOT actually prefs

		data = {}
		for k, v in self.__dict__.items():
			if not k.startswith('_'): # Skip stuff on this class that are NOT actually prefs
				data[k] = v
		self._settings.save(data)
		_PREFSLOG.debug("")

	if _qshot_bootstrap.DEV2024.qsettings_save_backup_command:
		def save_backup(self):
			from qshot.qt import qsettings
			backup_date = dt.datetime.now()

			self.save_preferences()

			bkp = qsettings.save_backup('qshot-3.0', 'QshotWindow', backup_date)
			bkp = qsettings.save_backup('qshot-3.0', 'OLD_CONFIG', backup_date)
			if qshot.DEBUGMODE:
				bkp.parent.startfile()#openSettingsDir()
			self._app.window.showInfo(
				'Saved settings to %s' % bkp,
				'Backup Settings'
			)

	def restore_backup(self):
		from qshot.qt.qsettings import restore_backup_dialog
		happy = restore_backup_dialog(
			self._app.window, (
				('qshot-3.0', 'QshotWindow'),
				('qshot-3.0', 'OLD_CONFIG'))
		)
		if happy:
			self._cleared_settings = True # stops writing any more prefs
			self._app.window.showInfo(
				title = 'Happy Ballzz',
				message = 'Restored settings. Please restart QShot!'
			)
		else:
			self._app.window.showError(
				title = 'Something went wrong',
				message = 'Failed to restore preferences'
			)

	def clear_preferences(self):
		_PREFSLOG.info('Restore defaults')
		self._settings.clear_preferences()
		self._cleared_settings = True

		# Clear ugly old settings as well
		from qshot.qt import QtCore
		_QSETTINGS_ID = [qshot.__id2__, 'OLD_CONFIG']
		settings = QtCore.QSettings(*_QSETTINGS_ID)
		settings.clear()

	def _validate_widget(self, item):
		if not hasattr(item, 'objectName'):
			raise RuntimeError('Trying to save preferences on object with no objectName property or method')
		if callable(getattr(item, 'objectName')):
			name = item.objectName()
		else:
			name = item.objectName
		if not name:
			raise RuntimeError('objectName not set')
		if not isinstance(name, basestring):
			raise TypeError('objectName must be string')
		return name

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


class QtSettings(object):
	def __init__(self, app):
		_PREFSLOG.debug('')
		from qshot.qt.QtCore import QSettings
		self._app = app # Can't connect - app.registry doesn't exist yet
		self._id_2018 = app.id_2018

		if qshot.DEV2024.qsettings_py3:
			from qshot.qt import qsettings # avoid circular
			self._qsettings = qsettings.getQSettings(*self._id_2018) # ('qshot-3.0'/'qshot-3.0-py3', 'QshotWindow')
			self._saved_settings = qsettings.allKeysValues(self._qsettings)
		else:
			self._qsettings = QSettings(*self._id_2018)
			self._saved_settings = {}

	def settings(self, refresh=False):
		tm = time.time()

		if not qshot.DEV2024.qsettings_py3:
			#from qshot.qt import qsettings # avoid circular
			#self._saved_settings  = qsettings.allKeysValues(
			#	self._id_2018[0], self._id_2018[0], self._qsettings
			#)
			#else:
			self._saved_settings = {}
			if not self._saved_settings or refresh:
				for k in self._qsettings.allKeys():
					try:
						value = self._qsettings.value(k)
						self._saved_settings[k] = value
					except Exception as err: # TypeError, UnicodeDecodeError
						msg = "app.preferences: QVariant %s" % k
						self._app.report_message(msg, level='error')
				#if echo:
				#	print(list(self._saved_settings.keys()))
				#	print(list(self._saved_settings.keys().get('children', {})))
				#	print(list(self._saved_settings.keys().get('widgets', {})))
				_PREFSLOG.debug('Got QSettings in {:.2f} seconds'.format(time.time()-tm))
		return self._saved_settings

	def set_preference_value(self, key, value):
		#_PREFSLOG.debug('')
		set_preference_value(self._app, self._qsettings, 'set_preference_value.%s' % key, key, value)

	def saveAppPrefs(self, data, writeJson=None):
		_PREFSLOG.nag('Saving settings')
		tm = time.time()
		self._saved_settings.setdefault('children', {})
		for k, v in data.items():
			saved = set_preference_value(
				self._app, self._qsettings, prefix='prefs.%s' % k, key=k, value=v
			)
			self._saved_settings[k] = saved

		if qshot.DEV2024.qsettings_json:
			self._qsettings._write_qsettings()
		elif qshot.DEV2024.qsettings_json_write or writeJson:
			from qshot.qt.qsettings import JsonSettings
##			piss = self.savedQsettings.copy()
##			piss.pop('entitylist_selections', None)
			JsonSettings(*self._id_2018).saveJsonBitch(self._saved_settings)


		_PREFSLOG.info('Saved QSettings in {:.2f} seconds'.format(time.time()-tm))
		self.settings()

	def clear_preferences(self):
		_PREFSLOG.debug('')
		self._qsettings.clear()


def check_type(app, prefix, data):
	from qshot.qt import QtCore, Qt
	if data is None:
		return None
	if isinstance(data, (basestring, int, long, float, dt.date, dt.datetime, QtCore.QByteArray)):
		return data

	if isinstance(data, (list, tuple, dict)):
		if isinstance(data, tuple):
			data = list(data)
		if isinstance(data, list):
			cleaned = []
			for i, v in enumerate(data):
				result = check_type(app, '%s[%i]' % (prefix, i), v)
				if result is not None:
					cleaned.append(result)
				##print("list %s[%i] = '%s'" % (prefix, i, result))

		elif isinstance(data, dict):
			cleaned = {}
			for k, v in data.items():
				result = check_type(app, '%s.%s' % (prefix, k), v)
				if result is not None:
					cleaned[k] = result

		# Should preferably return None when list/dict is empty,
		# but this has a bunch of side effects, so won't bother yet
		return cleaned

	elif isinstance(data, Qt.SortOrder):
		return data

	else:
		try:
			cPickle.dumps(data)
		except:
			msg = 'PrefsPickleFuck: %s' % prefix
			qshot.report_exception()
			qshot.RAISE_HELL(msg)
			return None
		print("data %s = '%s'" % (prefix, data))
		return None

def set_preference_value(app, qsettings, prefix, key, value):
	cleaned = check_type(app, prefix+'--'+key, value)
	if cleaned is not None:
		qsettings.setValue(key, cleaned)
		##print('     set {prefix} - {key} = {valuestr}'
		##      .format(valuestr=unicode(cleaned)[:100], **locals()))
		return cleaned
	else:
		##print('Dont set {prefix} - {key} = {valuestr}'
		##      .format(valuestr=unicode(value)[:100], **locals()))
		return False

def _demo():
	import time
	import uuid

	class SomeObject(object):
		def __init__(self, app):
			self.app = qshot.connect_app2018(self, app)

		def objectName(self):
			return 'SomeFunkyObject'

		def getPreferences(self):
			return {'foo': time.time(),
			        'bar': str(uuid.uuid1())}

	class AnotherObject(SomeObject):
		objectName = 'AnotherFunkyObject'

	class HereWeGoAgain(SomeObject):
		def __init__(self, app, objectName):
			super(HereWeGoAgain, self).__init__(app)
			self.objectName = objectName

	from .application import DemoApplication
	app = DemoApplication(id_2018=('AppTest', 'PrefsTest'))

	obj1 = SomeObject(app)
	obj2 = AnotherObject(app)
	obj3 = HereWeGoAgain(app, 'I Like this Object')

	prefs = app.preferences2018
	prefs.test_pref = time.time()
	prefs.save()


if __name__=='__main__':
	_demo()