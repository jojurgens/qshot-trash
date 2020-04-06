__all__ = ['Preferences']
import time
import warnings
import qshot
import qshot.loggers2 as lg

#_LOG = lg.getLogger(__name__)
_PREFSLOG = lg.getLogger('qshot.PREFS.core_preferences')

DEFAULTS = {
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
            'faster_server':   False,
            #qshot.constants.RV_FAST: False,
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
	                             }}}
    }

SEPARATE_SIDEBARS = False

class _Constants:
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
	def __init__(self, app, preference_defaults, save_prefs_to_db):
		if not isinstance(app.id_2018, (list, tuple)):
			qshot.RAISE_HELL('App has no version number - settings will not be saved')
		_PREFSLOG.info(str(app))
		self._app = app # app ok
		self._cleared_settings = False

		# The following are set when reading prefs - but we set them here to help
		# with code completion in Wing/PyCharm. Note that these are QshotGui only - need to refactor
		#if app.id_2018[0]=='Qshot':
		self.children = {}

		if SEPARATE_SIDEBARS:
			self.sidebars = {}
		self.widgets = {}

		self._settings = QtSettings(self._app)
		for k, v in self._settings.settings().items():
			self.__dict__[k] = v

		self._stateful_widgets = {}
		this = self.__dict__
		if preference_defaults:
			for k, v in preference_defaults.items():
				if k not in this and k!='_meta':
					this[k] = v
		else: # stupid, I know
			for k, v in DEFAULTS.items():
				if k not in this and k!='_meta':
					this[k] = v

		if (app.id_2018[1] in ('QshotWindow','EntityWindowApp')
		    or app.id_2018[0]=='MsSync'):
			self.playPrefs = {}
			self._setupPlaybackPrefs()

	_marker = object()
	def get(self, key, default=_marker):
		_PREFSLOG.debug("Get preferences for '%s'" % key)
		# Hack - when creating a duplicate page, reuse prefs from first one
		# YOU FUCKING BALL OF WOOL
		# I don't think this works - or has even been implemented
		##for x in '[1] [2] [3] [4] [5] [6] [7] [8] [9]'.split(' '):
		##	if x in key:
		##		key = key.replace(x, '[0]')
		##		break
		# Todo: When creating a NEW MultiPage, reuse the prefs for the CURRENTLY visible page
		if key in self.__dict__:
			x = self.__dict__[key]
		elif key in self.children.keys():
			x = self.children[key]
		elif SEPARATE_SIDEBARS and key in self.sidebars.keys():
			x = self.sidebars[key]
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
		return self.__dict__.keys()

	def __getitem__(self, key):
		return self.__dict__[key]

	def __setitem__(self, key, value):
		self.__dict__[key] = value

	def set_preference_value(self, key, value):
		self._settings.set_preference_value(key, value)

	def save_preferences(self):
		_PREFSLOG.debug("")
		if self._cleared_settings: # This is usually True if user has selected "Clear P" in gui. If so, do nothing
			return
		current_settings = self._settings.settings() # not in use!
		data = self.__dict__.copy() # Settings are stored on Preferences object. Should probably store it on one attr
		[data.pop(k) for k in data.keys() if k.startswith('_')] # Remove stuff on this class that are NOT actually prefs

		children = {}
		for item in self._app.registry.connected_list:
			# Loop through all widgets that are known to app and call the relevant
			# save prefs methods on those that have any.
			if any([hasattr(item, x) for x in ('getPreferences','currentState')]):
				qshot.RAISE_HELL('getPreferences')
			# Really stupid method naming, to make locating things in the code
			# easier. Will rename it all at some point:
			if any([hasattr(item, x) for x in ('mainPageGetPreferences',
			                                   'getPreferences_grid',
			                                   'appPrefs_sidebarGetState',
			                                   'statefulWidgetState',
			                                   'thisFuckingPrefsSavingRefactor')]):
				name = self._validate_widget(item)

				if name in children:
					print('Duplicate objectName: %s' % name)
					continue

				# The save preference methods are named differently, to make
				# them easier to locate when searching for usages.
				if hasattr(item, 'appPrefs_sidebarGetState'):
					if SEPARATE_SIDEBARS:
						continue
					prefs = item.appPrefs_sidebarGetState()
				elif hasattr(item, 'getPreferences_grid'):
					from qshot.qgrid2 import Controller, GridPreferences
					Controller.getPreferences_grid  # navigation helper
					GridPreferences.update  # navigation helper
					prefs = item.getPreferences_grid()
				elif hasattr(item, 'mainPageGetPreferences'):
					prefs = item.mainPageGetPreferences()
				else:
					# StatefulWidget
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

		if SEPARATE_SIDEBARS:
			builtSidebars = self.__save_sidebars()
			data['sidebars'].update(builtSidebars)
		else:
			data.pop('sidebars', None)

		# Parts of the prefs are still in the old GuiConfig system, so call save
		# on that as well. The actual data will be written by that class.
		if hasattr(self._app, 'global_config'):
			self._app.global_config.save()

		self._settings.save(data)
		##import pprint
		##ksjdksjdj = self.children['sabeltann/Shot-page[0]/SideBar']['boxes'].copy()
		##ksjdksjdj.pop('taskfiltersBANANA')
		##ksjdksjdj.pop('qube')
		##ksjdksjdj_clean = check_type(None, '', ksjdksjdj)
		##print(pprint.pformat(ksjdksjdj_clean))
		_PREFSLOG.debug("")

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

	def __save_sidebars(self, echo=False): # not used, I think
		_PREFSLOG.info('__save_sidebars')
		import qshot.gui.sidebar.sidebar as sidebar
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
					prefs = item.appPrefs_sidebarGetState(updateBoxPrefs=True)
					prefs # breakpoint 2018-04-03

				if prefs==qshot.constants.restore_defaults:
					# eh, forgot how this was supposed to work
					sidebars.pop(name, None)
				elif prefs:
					sidebars[name] = prefs
		return sidebars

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

	def _setupPlaybackPrefs(self):
		_PREFSLOG.nag('')
		this = self.__dict__
		for k,v in DEFAULTS['playback'].items():
			if k not in self.playPrefs:
				self.playPrefs[k] = v

		handle_length = self.playPrefs.get('handle_length')
		if not handle_length or isinstance(handle_length, (int,long)):
			self.playPrefs['handle_length'] = DEFAULTS['playback']['handle_length']

		if 'quicktime' not in self.playPrefs:
			self.playPrefs['quicktime'] = {
				'play_with_rv': False,
				'play_with_quicktime': True,
				'auto_load': False,
				'auto_play': True,
				'loop': False,
				'play_audio': True
			}
		self.playPrefs.setdefault('play_audio', True)
		self.playPrefs.pop('audio', None)
		self.playPrefs['quicktime'].setdefault('play_audio', True)
		self.playPrefs['play_with'] = 'rv'
		self.playPrefs['audio_offset'] = 0

class QtSettings(object):
	def __init__(self, app):
		_PREFSLOG.debug('')
		from qshot.qt.QtCore import QSettings
		self._app = app # Can't connect - app.registry doesn't exist yet
		self._id_2018 = app.id_2018 # ('qshot-3.0', 'QshotWindow'), etc
		self._qsettings = QSettings(*self._id_2018)
		self._saved_settings = None

	def settings(self, refresh=False, echo=False):
		tm = time.time()
		self._saved_settings = {}
		if not self._saved_settings or refresh:
			for k in self._qsettings.allKeys():
				try:
					value = self._qsettings.value(k)
					self._saved_settings[k] = value
				except TypeError as err:
					msg = "app.preferences: QVariant %s" % k
					self._app.report_message(msg, level='error', add_traceback=True)

		if not self._saved_settings:
			self._saved_settings = {}
		elif echo:
			print self._saved_settings.keys()
			print self._saved_settings.get('children', {}).keys()
			print self._saved_settings.get('widgets', {}).keys()
		_PREFSLOG.debug('Got QSettings in {:.2f} seconds'.format(time.time()-tm))
		return self._saved_settings

	def set_preference_value(self, key, value):
		#_PREFSLOG.debug('')
		set_preference_value(self._app, self._qsettings, 'set_preference_value.%s' % key, key, value)

	def save(self, data):
		_PREFSLOG.nag('Saving settings')
		tm = time.time()
		self._saved_settings.setdefault('children', {})
		for k, v in data.items():
			saved = set_preference_value(self._app, self._qsettings, 'prefs.%s' % k, k, v)
			self._saved_settings[k] = saved

		_PREFSLOG.info('Saved QSettings in {:.2f} seconds'.format(time.time()-tm))
		self.settings()

	def clear_preferences(self):
		_PREFSLOG.debug('')
		self._qsettings.clear()


import cPickle
import datetime as dt
def check_type(app, prefix, data):
	from qshot.qt import QtCore
	if data is None:
		return None
	if isinstance(data, (basestring, int, float, long, dt.date, dt.datetime, QtCore.QByteArray)):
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

	else:
		if 'Bobby' in unicode(data):
			# temp hack for goddamn Bobby. Already removed in main branch
			return {
			    'code': data.code,
			    'id': data.id
			}
		else:
			try:
				cPickle.dumps(data)
			except Exception as err:
				msg = 'PrefsPickleFuck: %s' % prefix
				app.report_message(msg, level='critical', add_traceback=True)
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

	from application import Application
	app = Application(id_2018=('AppTest', 'PrefsTest'))
	app.preferences2018.keys()

	obj1 = SomeObject(app)
	obj2 = AnotherObject(app)
	obj3 = HereWeGoAgain(app, 'I Like this Object')

	prefs = app.preferences2018
	prefs.test_pref = time.time()
	prefs.save()


if __name__=='__main__':
	_demo()