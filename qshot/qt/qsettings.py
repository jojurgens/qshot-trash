"""
`QSettingsOverride` overrides `QtCore.QSettings` in order to save Qt
preferences as json instead of default `QSettings` format. The latter uses
pickle and so has limited compatibility between different Python versions.

This is NOT a complete replacement for Qt's QSettings - only the parts
used by Qshot. It provides most of the main methods found on
`QtCore.Qsettings` for accessing and modifying settings, such as
`beginGroup()`, `endGroup()`, `clear()`, `remove()`, `allKeys()`,
`value()`, `setValue()`, `remove()`, etc

In most cases, preferences will initially have been saved using separate
functionality in Python 2 to `%userprofile%\_qshot\settings\qshot-py27`.
The first time Qshot runs under Python 3 and this custom implementation of
QSettings is used, it reads the existing Python 2/PyQ4 preferences from
there. If no such files exist, it will just return a limited set of
default preferences. From then on, files are saved to a Python 3 folder
that is separate from the Python 2 version of Qshot.

On startup, the launcher will call `qshot.qt._patch_qsettings()`, which
replaces `QtCore.QSettings` with `QSettingsOverride`. QSettingsOverride
reads all settings from the json files and stores them in a cache.

While running the application, when ever the code accesses standard
methods like `QSettings.value()`, `Qsettings.setValue()`, etc, the
corresponding methods on `QSettingsOverride` will be used instead,
returning or updating the cached values that were initially read from the
json files.

When the application is closed, the`qshot.qt.qsettings.QSettingsOverride.saveOnQuit`
method is called by the `QApplication.instance().aboutToQuit` signal, at
which point the cached settings values on `QSettingsOverride` are saved to
the json files.

When saving, the settings are saved to `%userprofile%\_qshot\settings\qshot-3.0-py3`.

Currently, settings are saved to several files. This is because Qshot has
used several different groups/names for storing QSettings over the years.
This will be cleaned once the move to Python 3 and the new json-based
preferences system is completely done - but for now, we're keeping
thing as they are to maximize compatibility.
"""
import sys, time, datetime as dt
import json

import qshot
from qshot import Path
from qshot.qt import QtCore, QtGui, Qt

from qshot import loggers
LOG = loggers.getLogger('qshot.SETTINGS.qsettings')
loggers.getLogger('qshot.SETTINGS_GET').setLevel(loggers.NAG)

if 0:
	import qshot.qt, qshot.core.preferences, qshot.gui.main_config, qshot.gui.misc, qshot.gui.manage, qshot.qt.qsettings
	import qload.launch

	# When running in Python 2, when this is True:
	qshot.DEV2024.qsettings_py2_dump_on_quit

	# if this is True:
	qshot.DEV2024.qsettings_json

	# The following launchers will initiate the saving of settings:
	qshot.gui.manage.launch()
	qshot.apps.qclock.__main__.run()
	qload.launch()

	# by calling:
	qshot.qt._patch_qsettings()

	# which replaces QtCore.QSettings with
	qshot.qt.qsettings.QSettingsOverride




	qshot.gui.main.QshotWindow.saveWindowSettings # calls app.preferences2018.save_preferences
	qshot.core.preferences.Preferences.save_preferences

	qshot.core.preferences.QtSettings.saveAppPrefs
	qshot.gui.main_config.GuiConfig.get_saved_settings


# Qshot uses many different groups/names for storing settings. While
# porting to new json based system, we will support all variants - when
# completely done, we'll merge everything
GROUP_NAMES = {
    'qshot': (
        ('qshot-3.0', 'QshotWindow'),
        ('qshot-3.0', 'OLD_CONFIG'),
        ('qshot', '3.0'),
        ('Qshot', 'qshot-3.0')
    ),
    'qclock': (
        ('qshot-3.0', 'qclock'),
        ('qshot-3.0', 'ActivityDialog')
    )
}
_known_groups_names = GROUP_NAMES['qshot'] + GROUP_NAMES['qclock']


def getQSettings(group, name):
	# type: (str, str) -> QtCore.QSettings | QSettingsOverride
	LOG.debug('Get QSettings for %s/%s' % (group, name))
	qsettings = QtCore.QSettings(group, name)
	return qsettings # allKeysValues(qsettings)

class QSettingsOverride(object):
	"""

	Emulates the behavior of `QtCore.QSettings`, using json files that are
	managed by the `JsonSettings` class.

	Handes caching and emulates the behavior of
	`QtCore.Qsettings` by providing replacements for most of the main methods
	found on `QtCore.Qsettings` for accessing and modifying settings, such as
	`beginGroup()`, `endGroup()`, `clear()`, `remove()`, `allKeys()`,
	`value()`, `setValue()`, `remove()` etc.
	"""
	#saveSignal = QtCore.Signal()
	#saveSignalProxy = None
	_cache = {}

	def __init__(self, group, name):
		LOG.debug('init QSettingsOverride')
		#super(QSettingsOverride, self).__init__()
		self._group = group#
		self._name = name
		key = (group, name)


		# debugging dirtyness
		if qshot._RUNNING_QCLOCK:
			if key not in (
			    ('qshot-3.0', 'qclock'),
			    ('qshot-3.0-py3', 'ActivityDialog')
		    ):
				qshot._BREAKPOINT
		else:
			if key not in _known_groups_names:
				qshot._BREAKPOINT

		# if settings with given group/name already read, use cached version.
		# Otherwise, read from file adn cache it
		if key in self._cache:
			self._settings = self._cache[key]
		else:
			self._jsonSettings = JsonSettings(group, name)
			self._settings = self.read()
			self._cache[key] = self._settings

		self._currentGroup = self._settings

		#if not self.saveSignalProxy:
		#	self.__class__.saveSignalProxy = SignalProxy(
		#		self, self.saveSignal, delay=0.5, slot=self._write_qsettings
		#	)

	def __repr__(self):
		splat = super(QSettingsOverride, self).__repr__().split(' ')
		text = '%s (%s/%s) %s' % (splat[0], self._group, self._name, ' '.join(splat[1:]))
		return text

	def read(self):
		import os
		if '-py3' in self._jsonSettings.filepath and not self._jsonSettings.filepath.exists() or os.getenv('KJKJHUIHUHUH'):
			# No py3 settings saved yet, so auto import from py2 settings
			filepath = settings_path(self._group, self._name, python_version=2)
			#self._jsonSettings.filepath.replace('qshot-3.0-py3', 'qshot-py27')
			if filepath.exists():
				LOG.warn('qsettings: No py3 settings found. Using py2 settings')
			else:
				LOG.warn('qsettings: No py2 settings found. Using defaults')
		else:
			filepath = self._jsonSettings.filepath

		if filepath.exists():
			tm = time.time()
			settings = self._jsonSettings.read(filepath)
			LOG.info(
			    'qsettings: Read settings in {:.2f} seconds from {}'.format(
				time.time()-tm, self._jsonSettings.filepath
			))
		else:
			LOG.warn('qsettings: No settings found. Using defaults')
			settings = {}
		return settings

	def all(self):
		return self._settings

	def beginGroup(self, key):
		self._currentGroup.setdefault(key, {})
		self._previousGroup = self._currentGroup
		self._currentGroup = self._currentGroup[key]

	def endGroup(self):
		self._currentGroup = self._previousGroup

	def clear(self):
		# todo: Does clearing affect all of settings or the current group?
		if self._jsonSettings.filepath.exists():
			self._jsonSettings.filepath.remove()
		self._settings = {}

	def remove(self, key):
		self._currentGroup.pop(key, None)
		#self.saveSignal.emit()

	def allKeys(self):
		# Does this operate on settings or current group?
		return list(self._settings.keys())

	def value(self, key, default=None):
		return self._currentGroup.get(key, default)

	def setValue(self, key, value):
		self._currentGroup[key] = value
		#self.saveSignal.emit()

	def remove(self, key):
		self._currentGroup.pop(key, None)
		#self.saveSignal.emit()

	def _write_qsettings(self):
		"""
		This is called by the following:
		 * qshot.gui.main_config.GuiConfig.save()
		 * qshot.core.preferences.QtSettings.save()
		 saveSignal on this class, temp disabled
		"""
		qshot.RAISE_HELL('QSettingsOverride._write_qsettings')
		JsonSettings(self._group, self._name)._saveJsonSettings(
		    self._settings, called_by='QSettingsOverride._write_qsettings'
		)

	def save(self):
		self._write_qsettings()

	@classmethod
	def saveOnQuit(cls, keys=None):
		LOG.debug('Save stuff')
		if keys:
			for key in keys:
				if key in cls._cache:
					JsonSettings(*key)._saveJsonSettings(cls._cache[key], called_by='QSettingsOverride.saveOnQuit')
		else:
			for key in cls._cache:
				JsonSettings(*key)._saveJsonSettings(
				    cls._cache[key], called_by='QSettingsOverride.saveOnQuit'
				)

	# FixMe:
	#     c:\qvisten_pipeline\qshot\packages\logview\logview\window.py
	#     * beginReadArray - https://doc.qt.io/qt-5/html#beginReadArray
	#       Adds prefix to the current group and starts reading from an array. Returns the size of the array.
	#     * beginWriteArray
	#     * endArray

def get_settings_debugdata(app):
	data = {
		'id': qshot.__id__,
		'id2': qshot.__id2__,
		'id_app': app.id_2018,
		'python': sys.version.split(' ')[0],
		'qshot_version': qshot.__version__,
		'saved': dt.datetime.now()
	}
	return data

def allKeysValues(qsettings):
	# type: (QtCore.QSettings | QSettingsOverride) -> dict
	LOG.debug('allKeysValues')
	settings = {}

	failedKeys = []
	for k in qsettings.allKeys():
		try:
			settings[k] = qsettings.value(k)
		except Exception as err:
			# TypeError: possibly a QVariant error, or Python 2/3 pickle error
			LOG.error('QSettings error - Config.get_saved_settings (%s): %s' % (k, repr(err)))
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

# ======================================================================================

class JsonSettings(object):
	# Note: It's possible to save QSettings as ini files, but most of it will just be
	#       QVariant binary data, so we're sticking to readable json settings files
	#       eg: QtCore.QSettings('qsettings-%s-%s.ini' % (group, name), QtCore.QSettings.IniFormat)

	def __init__(self, group, name, filepath=''):
		self.group = group.replace('-py3', '')
		self.name = name
		self.filepath = Path(filepath) or settings_path(group, name)

	def __repr__(self):
		splat = super(JsonSettings, self).__repr__().split(' ')
		text = '%s (%s/%s) %s' % (splat[0], self.group, self.name, ' '.join(splat[1:]))
		return text

	def _saveJsonSettings(self, data, filepath='', called_by=None):
		# Note, if you get ValueError: Circular reference detected here, the most likely
		# reason is that the json encoder is barfin' on some Qt data type. See implementation
		# for QByteArray and other types below in self._json_encoder() for how
		# to handle this
		if not data:
			qsettings = getQSettings(self.group, self.name)
			data = allKeysValues(qsettings)

		tm = time.time()

		extra = 'children' if self.name.lower()=='qshotwindow' else 'widgets'
		savedata = data.copy()
		extra_data = savedata.pop(extra, None)

		if (self.group, self.name) == ('qshot-3.0', 'OLD_CONFIG'):
			_remove_stupid_data(data)

		filepath = Path(filepath) if filepath else self.filepath
		filepath.parent.mkdir()

		with open(filepath, 'w') as f:
			json.dump(savedata, f, indent=4, sort_keys=True, default=self._json_encoder)

		if extra_data:
			extra_data['__qsettings'] = savedata.get('__qsettings')
			filepath2 = filepath.replace('.json', '--%s.json' % extra)
			with open(filepath2, 'w') as f:
				json.dump(extra_data, f, indent=4, sort_keys=True, default=self._json_encoder)

		LOG.debug(
		    'JsonSettings.save called by {} - Write {} in {:.2f} sec'.format(
		    called_by, filepath.bslash, time.time()-tm)
		)
		return filepath
	#_saveJsonSettings = save

	def read(self, filepath=''):
		"""
		Read `settings.json` and `settings--children.json`/`settings--widgets.json`
		and combine into one dict
		"""
		filepath = filepath or self.filepath
		data = self._read_json(filepath)
		LOG.debug('Read settings from %s' % filepath)

		if (self.group, self.name) == ('qshot-3.0', 'OLD_CONFIG'):
			_remove_stupid_data(data)

		extra = 'children' if self.name.lower()=='qshotwindow' else 'widgets'
		filepath2 = filepath.replace('.json', '--%s.json' % extra)
		data[extra] = self._read_json(filepath2)

		return data

	def _read_json(self, filepath): # type: (Path) -> dict
		if not filepath.exists():
			return {}
		try:
			with open(filepath, 'r') as f:
				return json.load(f, object_hook=self._json_decoder)
		except:
			qshot.report_exception(force=True)
			return {}

	def _json_encoder(self, obj):
		if isinstance(obj, tuple):
			obj
		if isinstance(obj, QtCore.QByteArray):
			return {
				'__qbytearray__': True, 'data': obj.toBase64().data().decode('utf-8'),
			}
		elif isinstance(obj, Qt.SortOrder):
			return {
			    '__sortorder__': True, 'data': int(obj)
			}
		elif isinstance(obj, QtCore.QPoint):
			return {
				'__qpoint__': True, 'data': (obj.x(), obj.y())
			}
		elif isinstance(obj, QtCore.QSize):
			return {
				'__qsize__': True, 'data': (obj.width(), obj.height())
			}
		elif isinstance(obj, QtCore.QPoint):
			return {
				'__qsize__': True, 'data': (obj.x(), obj.y())
			}
		elif isinstance(obj, QtCore.QRect):
			return {
				'__qrect__': True, 'data': (obj.x(), obj.y(), obj.width(), obj.height())
			}
		elif isinstance(obj, dt.datetime):
			return {
				'__datetime__': True, 'data': obj.strftime('%Y-%m-%d %H:%M:%S.%f')
			}
		elif isinstance(obj, dt.date):
			return {
				'__date__': True, 'data': obj.strftime('%Y-%m-%d')}
		return obj

	def _json_decoder(self, dct):
		if '__qbytearray__' in dct:
			return QtCore.QByteArray.fromBase64(dct['data'].encode('utf-8'))
		elif '__sortorder__' in dct:
			return (
				Qt.SortOrder.DescendingOrder if dct['data'] == 0 else Qt.SortOrder.AscendingOrder
			)
		elif '__qpoint__' in dct:
			return QtCore.QPoint(*dct['data'])
		elif '__qsize__' in dct:
			return QtCore.QSize(*dct['data'])
		elif '__qrect__' in dct:
			return QtCore.QRect(*dct['data'])
		elif '__datetime__' in dct:
			return dt.datetime.strptime(dct['data'], '%Y-%m-%d %H:%M:%S.%f')
		elif '__date__' in dct:
			return dt.datetime.strptime(dct['data'], '%Y-%m-%d').date()
		return dct

	def _giorgio_moroder(self):
		print('poof')

def writeAll():
	tm = time.time()
	for key in QSettingsOverride._cache:
		JsonSettings(*key)._saveJsonSettings(
		    QSettingsOverride._cache[key], called_by='writeAll'
		)
	LOG.debug('writeAll finished in {:.2f} seconds'.format(time.time()-tm))

def dump_py2_settings(app_name):
	r"""
	C:\Users\jo\_qshot\settings\qshot3-py2\qshot-3.0-QshotWindow.json
	C:\Users\jo\_qshot\settings\qshot3-py2\qshot-3.0-OLD_CONFIG.json
	C:\Users\jo\_qshot\settings\qshot3-py2\qshot-3.0.json
	"""
	if 0:
		# C:\Users\jo\_qshot\settings\qshot3-py2\Qshot-qshot-3.0.json
		# C:\Users\jo\_qshot\settings\qshot3-py3\Qshot-qshot-3.0.json
		##    ['heltsuper/Shot-page[0]/SubTabs-bottom-geometry', 'heltsuper/Shot-page[0]/SubTabs-bottom-state',
		##     '.../SubTabs-right-geometry', '.../SubTabs-right-state',
		##
		##     "sabeltann2/Shot-page[0]-mainTabIndex": 1,
		##     "sabeltann2/Shot-page[1]-mainTabIndex": 1,
		##     "sabeltann2/Shot-page[2]-mainTabIndex": 1,
		##     ]
         #
		qshot.__id2__ # = 'qshot-3.0'
		qshot.application.QshotApp._app_id_2018 # = ['Qshot', qshot.__id2__]

		# possibly only used for:
		(qshot.gui.pages.entity_page.EntityPage.saveSettings,
		 qshot.gui.pages.entity_page.EntityPage.restoreSettings)

		qshot.__id2__ # apperantly used for various demosm, and Gallery toolbar
		from qshot.entities.assetfile.page.assetfile_toolbar import ToolBar
		ToolBar.save_settings, ToolBar.saved_settings2
		from qload.gui.sidebar.assetlist import demo #

	assert sys.version_info.major==2
	LOG.info('DUMPING %s py2 SETTINGS' % app_name)

	if sys.version_info.major==3:
		raise Exception('Only use this with Python 2')

	for group, name in GROUP_NAMES[app_name]:
		qsettings = getQSettings(group, name)
		data = allKeysValues(qsettings)

		# Delete some suckers that won't be stored as json
		for k, v in data.items():
			if any(k.endswith(x) for x in (
				'SubTabs-bottom-geometry',
				'SubTabs-bottom-state',
				'SubTabs-right-geometry',
				'SubTabs-right-state'
			)):
				data.pop(k)

		if (group, name) == ('qshot-3.0', 'OLD_CONFIG'):
			_remove_stupid_data(data)

		JsonSettings(group, name)._saveJsonSettings(data, called_by='dump_py2_settings')
	LOG.info('DUMP %s py2 SETTINGS DONE' % app_name)

def _connectAboutToQuit(app_name, callback=dump_py2_settings):
	loggers.getLogger('qshot.SETTINGS')._log(
	    loggers.DEBUG,
	    'Connect QApplication.aboutToQuit to %s()' % callback.__name__,
	    None
	)
	QtGui.QApplication.instance().aboutToQuit.connect(
        lambda: callback(app_name)
    )

def _remove_stupid_data(data):
	if 'entitylist_selections' in data:
		LOG.warn('Remove entitylist_selections from saved settings')
		data.pop('entitylist_selections')


def settings_path(group, name, python_version=sys.version_info.major):
	# type: (str, str, str) -> Path
	ext = 'py' if format=='python' else format
	assert isinstance(python_version, int)
	path = Path(
		'%userprofile%/_qshot/settings/qshot3-py{python_version}/{group}-{name}.json'
		.format(py_version=sys.version_info.major, **locals())
		).expandvars()
	return path

def _demo():
	from qshot.qt import QtGui, QtCore, _patch_qsettings

	class MyWidget(QtGui.QWidget):
		"""
		# A custom QWIdget class with a save and restore method. The text in the
		# QLineEdit will be saved and restored when the widget is closed and
		# opened again.
		"""
		def __init__(self, parent=None):
			super(MyWidget, self).__init__(parent)
			self.text = QtGui.QLineEdit()
			self.text.setPlaceholderText('Type something here')
			layout = QtGui.QVBoxLayout(self)
			layout.addWidget(self.text)

			# Add a close button
			self.closeButton = QtGui.QPushButton("Close")
			self.closeButton.clicked.connect(self.close)
			layout.addWidget(self.closeButton)

			self.settings = QSettingsOverride('Demo', 'QSettingsDemo')
			self.restore()

		def save(self):
			self.settings.setValue('text', self.text.text())
			self.settings.save()

		def restore(self):
			self.text.setText(self.settings.value('text', ''))

		def closeEvent(self, event):
			self.save()
			event.accept()

	qapp = QtGui.QApplication([])
	widget = MyWidget()
	widget.show()
	qapp.exec_()

	# Similar, but in this case the settings are saved automatically
	# when exiting the application:
	class MyWidget2(QtGui.QWidget):
		def __init__(self, parent=None):
			super(MyWidget2, self).__init__(parent)
			self.text = QtGui.QLineEdit()
			self.text.setPlaceholderText('Type something here')
			self.text.textChanged.connect(self.saveSettings)
			layout = QtGui.QVBoxLayout(self)
			layout.addWidget(self.text)

			# Add a close button
			self.closeButton = QtGui.QPushButton("Quit")
			self.closeButton.clicked.connect(qapp.quit)
			layout.addWidget(self.closeButton)

			self.settings = QSettingsOverride('Demo', 'QSettingsDemo')
			self.restore()

		def saveSettings(self, text):
			self.settings.setValue('text2', text)

		def restore(self):
			self.text.setText(self.settings.value('text2', ''))

	QSettingsOverride._cache = {}
	_patch_qsettings()
	qapp.aboutToQuit.connect(QSettingsOverride.saveOnQuit, QtCore.Qt.DirectConnection)

	widget2 = MyWidget2()
	widget2.show()

	qapp.exec_()


if __name__=='__main__':
	_demo()
