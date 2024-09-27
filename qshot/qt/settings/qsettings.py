"""
Overrides `QtCore.QSettings` in order to use `JsonSettings` instead of
default `QSettings` format, which uses the pickle format and so has no
compatibility between certain Python versions.

This class provides the same interface as standard `QSettings`, so that
the gui will work the same no matter which fornat is chosen. This is NOT
a complete replacement for Qt's QSettings - only the parts used by Qshot.

In most cases, preferences will initially have been saved using separate
functionality in Python 2 to `%userprofile%\_qshot\settings\qshot-py27`.
The first time Qshot runs under Python 3 and this custom implementation of
`QSettings` is used, it reads the existing Python 2/PyQ4 preferences from
there. If no such files exist, it will just return a limited set of
default preferences.

On startup, the launcher will call `qshot.qt._patch_qsettings()`, which
replaces `QtCore.QSettings` with `QSettingsOverride`.

`QSettingsOverride` reads all settings from the json files and stores them
in a cache. While running the application, when ever the code accesses
`QSettings.value()`, `Qsettings.setValue()`, etc, the corresponding
methods `QSettingsOverride` will be used instead of `QtCore.QSettings`,
returning or updating the cached values that were initially read from the
json files.

When the application is closed, `qshot.qt.qsettings.QSettingsOverride.saveOnQuit`
is called by the `QApplication.instance().aboutToQuit` signal - at which point
the cached settings values on `QSettingsOverride` are saved to the json files.

The settings are saved to `%userprofile%\_qshot\settings\qshot-3.0-py3`.

Currently, settings are saved to several files. This is because Qshot has
used several different QSettings groups/names for storing settings over the years.
This will (eventually) be cleaned (some sunny day) once the move to Python 3
and the new json-based preferences system is completely done - but for now,
we're keeping thing as they are to maximize compatibility and to increase
general confusion

"""
import sys, time

import qshot
from qshot.qt import QtCore
from qshot import loggers
from . import helpers

LOG = loggers.getLogger('qshot.SETTINGS.qsettings')
loggers.getLogger('qshot.SETTINGS_GET').setLevel(loggers.NAG)


# Qshot uses many different groups/names for storing settings. While
# porting to new json based system, we will support all variants - when
# completely done, we'll merge everything
GROUP_NAMES = {
    'qshot': (
		('qshot', 'denos'),
        ('qshot-3.0', 'QshotWindow'),
        ('qshot-3.0', 'OLD_CONFIG'),
        ('qshot', '3.0'),
        ('Qshot', 'qshot-3.0'),
		('qshot', 'main'),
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
		from .json_settings import JsonSettings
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
		if (
			'-py3' in self._jsonSettings.filepath
			and not self._jsonSettings.filepath.exists()
		) or '-reset_settings' in sys.argv:
			# No py3 settings saved yet, so auto import from py2 settings
			filepath = helpers.settings_path(self._group, self._name, python_version=2)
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
		from .json_settings import JsonSettings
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


if __name__=='__main__':
	_demo()
