"""
`QSettingsOverride` overrides `QtCore.QSettings` in order to save Qt
preferences as json instead of default `QSettings` format, which uses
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

if 0:
	import qshot.qt, qshot.core.preferences, qshot.gui.main_config, qshot.gui.misc, qshot.gui.manage, qshot.qt.qsettings
	import qload.launch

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
	qshot.core.preferences.Preferences.save_backup
	qshot.core.preferences.Preferences.restore_backup
	qshot.gui.main_config.GuiConfig.get_saved_settings

	qshot.gui.misc.ConfigMenu.signal_save_settings
	qshot.gui.misc.ConfigMenu.signal_backup_settings
	qshot.gui.misc.ConfigMenu.signal_restore_settings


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

class QSettingsOverride(object):
	"""

	Emulates the behavior of `QtCore.QSettings`, using json files that are
	managed by the `JsonSettings` class. While the latter simply reads and writes
	a dict of settings,

	Handes caching and emulates the behavior of
	`QtCore.Qsettings` by providing replacements for most of the main methods
	found on `QtCore.Qsettings` for accessing and modifying settings, such as
	`beginGroup()`, `endGroup()`, `clear()`, `remove()`, `allKeys()`,
	`value()`, `setValue()`, `remove()` etc.
	"""
	#saveSignal = QtCore.Signal()
	#saveSignalProxy = None
	_cache = {}
	_cacheSettings = {}

	def __init__(self, group, name):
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
		if '-py3' in self._jsonSettings.filepath and not self._jsonSettings.filepath.exists():
			# No py3 settings saved yet, so auto import from py2 settings
			filepath = self._jsonSettings.filepath.replace('-py3', '')
		else:
			filepath = self._jsonSettings.filepath
		if filepath.exists():
			tm = time.time()
			settings = self._jsonSettings.read(filepath)
			print('Read Python 2 settings in {:.2f} seconds from {}'.format(
				time.time()-tm, self._jsonSettings.filepath
			))
		else:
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
		JsonSettings(self._group, self._name).saveJsonBitch(self._settings)

	@classmethod
	def saveOnQuit(cls, keys=None):
		if keys:
			for key in keys:
				if key in cls._cache:
					JsonSettings(*key).saveJsonBitch(cls._cache[key])
		else:
			for key in cls._cache:
				JsonSettings(*key).saveJsonBitch(cls._cache[key])


	def save(self):
		self._write_qsettings()

	#_write_qsettings = write

	# FixMe:
	#     c:\qvisten_pipeline\qshot\packages\logview\logview\window.py
	#     * beginReadArray - https://doc.qt.io/qt-5/html#beginReadArray
	#       Adds prefix to the current group and starts reading from an array. Returns the size of the array.
	#     * beginWriteArray
	#     * endArray

def getQSettings(group, name):
	# type: (str, str) -> QtCore.QSettings | QSettingsOverride
	qsettings = QtCore.QSettings(group, name)
	return qsettings # allKeysValues(qsettings)

def get_settings_debugdata(app):
	data = {
		'id': qshot.__id__,
		'id2': qshot.__id2__,
		'id_app': app.id_2018,
		'python': sys.version.split(' ')[0],
		'qsettings_py3': qshot.DEV2024.qsettings_py3,
		'qshot_version': qshot.__version__,
		'saved': dt.datetime.now()
	}
	return data

def allKeysValues(qsettings): # eg ('qshot-3.0-py3', 'QshotWindow')('qshot-3.0', 'QshotWindow'), ('qshot-3.0', 'OLD_CONFIG')
	# type: (QtCore.QSettings | QSettingsOverride) -> dict
	settings = {}

	failedKeys = []
	for k in qsettings.allKeys():
		if k=='mainwindow_instance': # ugly old bug, long gone
			raise Exception("remove('mainwindow_instance') # breakpoint 2015-12")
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

def settings_path(group, name, format='json',
				  backup=False, backup_date=None, auto_backup=False):
	# type: (str, str, str, bool, dt.datetime | None, bool) -> Path
	ext = 'py' if format=='python' else format
	if backup or auto_backup:
		backup_date = backup_date or dt.datetime.now()
		if auto_backup:
			path = Path(
				'%userprofile%/_qshot/settings_autosave/{group}/{date}/{name}.{ext}'
				.format(
					date = backup_date.strftime('%Y-%m-%d'),
					**locals()
				)).expandvars()
		else:
			path = Path(
				'%userprofile%/_qshot/settings_backup/{group}/{date}/{name}.{ext}'
				.format(
					date = backup_date.strftime('%Y-%m-%d_%H.%M.%S'),
					**locals()
				)).expandvars()
	else:
		path = Path(
			'%userprofile%/_qshot/settings/{group}/{name}.{ext}'
			.format(**locals())
		).expandvars()
	return path

# ======================================================================================

class JsonSettings(object):
	# Note: It's possible to save QSettings as ini files, but most of it will just be
	#       QVariant binary data, so we're sticking to readable json settings files
	#       eg: QtCore.QSettings('qsettings-%s-%s.ini' % (group, name), QtCore.QSettings.IniFormat)

	def __init__(self, group, name, filepath=''):
		self.group = group.replace('-py3', '')
		self.name = name
		self.filepath = Path(filepath) or settings_path(group, name, 'json')

	def __repr__(self):
		splat = super(JsonSettings, self).__repr__().split(' ')
		text = '%s (%s/%s) %s' % (splat[0], self.group, self.name, ' '.join(splat[1:]))
		return text

	def saveJsonBitch(self, data, filepath=''):
		# Note, if you get ValueError: Circular reference detected here, the most likely
		# reason is that the json encoder is barfin on some Qt value. See implementation
		# for QtCore.QByteArray and Qt.SortOrder below in self._json_encoder() for how
		# to handle this
		if not data:
			qsettings = getQSettings(self.group, self.name)
			data = allKeysValues(qsettings)

		tm = time.time()

		extra = 'children' if self.name.lower()=='qshotwindow' else 'widgets'
		savedata = data.copy()
		extra_data = savedata.pop(extra, None)

		filepath = Path(filepath) if filepath else self.filepath
		filepath.parent.mkdir()

		with open(filepath, 'w') as f:
			json.dump(savedata, f, indent=4, sort_keys=True, default=self._json_encoder)

		if extra_data:
			extra_data['__qsettings'] = savedata.get('__qsettings')
			filepath2 = filepath.replace('.json', '--%s.json' % extra)
			with open(filepath2, 'w') as f:
				json.dump(extra_data, f, indent=4, sort_keys=True, default=self._json_encoder)

		print('Write {}: {:.2f} sec:'.format(filepath.bslash, time.time()-tm))
		return filepath

	def read(self, filepath=''):
		"""
		Read `settings.json` and `settings--children.json`/`settings--widgets.json`
		and combine into one dict
		"""
		filepath = filepath or self.filepath
		data = self._read_json(filepath)


		if (self.group, self.name) == ('qshot-3.0', 'OLD_CONFIG'):
			data = _fix_tuple_keys('to_old', data)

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
		if isinstance(obj, tuple):#and obj and isinstance(obj[0], QtCore.QByteArray):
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

def dump_py2_settings(app_name):
	print('DUMPING %s SETTINGS-----------------------' % app_name)
	if qshot._NAVIGATION_HELPER:
		assert qshot._DEV24.qsettings_py2_dump_command
		from qshot.qt.qsettings import dump_py2_settings
		from qshot.gui.misc import ConfigMenu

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

		# Convert tuple keys
		if (group, name) == ('qshot-3.0', 'OLD_CONFIG'):
			data = _fix_tuple_keys('to_new', data)

		filepath = Path(
			'%userprofile%/_qshot/settings/qshot-py27/{group}-{name}.json'
			.format(**locals())
			).expandvars()
		JsonSettings(group, name, filepath).saveJsonBitch(data)
	print('DUMP %s SETTINGS DONE---------------------' % app_name)

def _fix_tuple_keys(direction, data):
	"""
	For example:
		{(943L, 'PlayItem'): [{'code': u'foo', 'entity_type': 'Playlist', 'id': 495}],
		(1008, 'Slate'): [{'code': u'q003.0', 'entity_type': 'Sequence', 'id': 3631}],
		(1476L, 'PlayItem'): [],
		(1476L, 'Slate'): [],
		(1546L, 'DeadJob'): []}

	is converted to a dict of {project_id: {entity_type: []
	"""
	if direction=='to_new':
		# New version that works with json
		newdata = {}
		if data.get('entitylist_selections'):
			if direction=='to_new':
				for (project_id, entity_type), items in data['entitylist_selections'].items():
					project_id = int(project_id)
					newdata.setdefault(project_id, {})[entity_type] = items
			else:
				# convert back to old format
				for project_id, items in data['entitylist_selections'].items():
					for entity_type, entities in items.items():
						newdata.setdefault((project_id, entity_type), []).extend(entities)
			data['entitylist_selections'] = newdata
	return data


if qshot._DEV24.qsettings_save_backup_command:
	def save_backup(group, name, backup_date=None, auto_backup=False):
		backupPath = settings_path(
			group, name, backup=True, backup_date=None, auto_backup=auto_backup
		)
		settings = JsonSettings(group, name, filepath=backupPath)
		settings.save()
		return backupPath

	def latest_backup(group, name, auto_backup=False):
		# type: (str, str, bool) -> Path
		backup_root = settings_path(group, name, backup=True, auto_backup=auto_backup)
		if backup_root.up(2).exists():
			backup_root = backup_root.up(2)
			# regext on folder names to assert that they\re actual backupfolders following the pattern '2023-11-03_21.21.08'
			backupDirs = [
				folder for folder in backup_root.dirs()
				if folder.fnmatch('*202*-*-*')
			]
			backupDirs.sort()
			if backupDirs:
				backupfile = backupDirs[-1] / name + '.json'
				if backupfile.exists():
					return backupfile
	"""
	def auto_backup(ids):
		# Make a new backup if latest backup is older than 24 hours
		now = dt.datetime.now()
		latest = latest_backup(*ids[0], auto_backup=True)
		if not latest or latest.modified() < (time.time() - 60*60*24):#24*60*60):
			for group, name in ids:
				save_backup(group, name, now, auto_backup=True)
			return True
		else:
			return False
	"""
	def restore_backup_dialog(parent, ids):
		# type: (QtGui.Qidget, list[list[str, str]]) -> bool
		happy = False
		startdir = settings_path(*ids[0]).up(2)
		fb = QtGui.QFileDialog(parent, 'Restore backup', startdir)
		fb.setFileMode(QtGui.QFileDialog.Directory)
		# get the selected folder
		if fb.exec_():
			backupdir = Path(fb.selectedFiles()[0])
			for group, name in ids:
				backupfile = backupdir / name + '.json'
				if backupfile.exists():
					restore_backup(group, name, backupfile)
					happy = True
		return happy

	def restore_backup(group, name, backupfile=''):
		# type: (str, str, str) -> tuple[Path, dict]
		if not backupfile:
			backupfile = latest_backup(group, name)

		json_settings = JsonSettings(group, name, backupfile)
		settings = json_settings.read()

		from qshot.qt.QtCore import QSettings
		qsettings = QSettings(group, name)
		for k, v in settings.items():
			qsettings.setValue(k, v)
		return backupfile, settings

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
	_patch_qsettings(force=True)
	qapp.aboutToQuit.connect(QSettingsOverride.saveOnQuit, QtCore.Qt.DirectConnection)

	widget2 = MyWidget2()
	widget2.show()

	qapp.exec_()


if __name__=='__main__':
	_demo()


