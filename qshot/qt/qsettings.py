"""
Standalone class that emulates QtCore.QSettings. Settings are saved as
json files rather than being written to registry. If ``ENABLED`` is true,
Qshot will replace the original class with this one.
"""
import sys
import json
import pprint
import imp
import time
import datetime as dt

import qshot
from qshot import Path
from qshot.qsix import cPickle
from qshot.qt import QtCore, QtGui, Qt
from qshot.qt.delayedSignalProxy import SignalProxy

if 0:
	# the main methods around the place that do prefs saving:
	import qshot.qt, qshot.core.preferences, qshot.gui.main_config, qshot.gui.misc

	qshot.qt._patch_qsettings
	qshot.gui.main.QshotWindow.saveWindowSettings
	qshot.core.preferences.QtSettings.save
	qshot.core.preferences.Preferences.save_backup
	qshot.core.preferences.Preferences.restore_backup
	qshot.gui.main_config.GuiConfig.get_saved_settings

	qshot.gui.misc.ConfigMenu.signal_save_settings
	qshot.gui.misc.ConfigMenu.signal_backup_settings
	qshot.gui.misc.ConfigMenu.signal_restore_settings


class JsonQSettings(QtCore.QObject):
	"""
	Overrides QtCore.QSettings in order to use JsonSettings instead of default QSettings format.
	This class provides the same interface as standard QSettings, so that the gui will work
	the same no matter which fornat is chosen. This is NOT a complete replacementfor Qt's
	QSettings - ony the parts used by Qshot.
	"""
	saveSignal = QtCore.Signal()
	saveSignalProxy = None

	def __init__(self, group, name):
		super(JsonQSettings, self).__init__()
		self._group = group
		self._name = name
		self._jsonSettings = JsonSettings(group, name)
		self._settings = self.read()
		self._currentGroup = self._settings

		if not self.saveSignalProxy:
			self.__class__.saveSignalProxy = SignalProxy(
				self, self.saveSignal, delay=0.5, slot=self._write_qsettings
			)

	def __repr__(self):
		splat = super(JsonQSettings, self).__repr__().split(' ')
		text = '%s (%s/%s) %s' % (splat[0], self._group, self._name, ' '.join(splat[1:]))
		return text

	def read(self):
		if self._jsonSettings.filepath.exists():
			tm = time.time()
			settings = self._jsonSettings.read()
			print('Read settings in {:.2f} seconds from {}'.format(
				time.time()-tm, self._jsonSettings.filepath.stem
			))
		else:
			settings = {}
		return settings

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

	def write(self):
		JsonSettings(self._group, self._name).save(self._settings)
	_write_qsettings = write

	# FixMe:
	#     c:\qvisten_pipeline\qshot\packages\logview\logview\window.py
	#     beginReadArray - https://doc.qt.io/qt-5/html#beginReadArray
	#     Adds prefix to the current group and starts reading from an array. Returns the size of the array.
	#     beginWriteArray
	#     endArray

def getQSettings(group, name):
	# type: (str, str) -> QtCore.QSettings | JsonQSettings
	qsettings = QtCore.QSettings(group, name)
	# Note: It's possible to save QSettings as ini files, but most of it will just be
	#       QVariant binary data, so we're sticking to readable json settings files
	#       eg: QtCore.QSettings('qsettings-%s-%s.ini' % (group, name), QtCore.QSettings.IniFormat)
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
	# type: (QtCore.QSettings | JsonQSettings) -> dict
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


# ======================================================================================

class JsonSettings(object):

	def __init__(self, group, name, filepath=''):
		self.group = group#.replace('-py3', '')
		self.name = name
		self.filepath = Path(filepath) or settings_path(group, name, 'json')

	def __repr__(self):
		splat = super(JsonSettings, self).__repr__().split(' ')
		text = '%s (%s/%s) %s' % (splat[0], self.group, self.name, ' '.join(splat[1:]))
		return text

	def save(self, data):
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
		self.filepath.parent.mkdir()
		extra_data['__qsettings'] = savedata.get('__qsettings')
		with open(self.filepath, 'w') as f:
			json.dump(savedata, f, indent=4, sort_keys=True, default=self._json_encoder)

		filepath2 = self.filepath.replace('.json', '--%s.json' % extra)
		with open(filepath2, 'w') as f:
			json.dump(extra_data, f, indent=4, sort_keys=True, default=self._json_encoder)

		print('Write {}: {:.2f} sec:'.format(self.filepath.bslash, time.time()-tm))
		return self.filepath

	def read(self):
		"""
		Read `settings.json` and `settings--children.json`/`settings--widgets.json`
		and combine into one dict
		"""
		data = self._read_json(self.filepath)

		extra = 'children' if self.name.lower()=='qshotwindow' else 'widgets'
		filepath2 = self.filepath.replace('.json', '--%s.json' % extra)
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
		if isinstance(obj, QtCore.QByteArray):
			return {
				'__qbytearray__': True,
				'data': obj.toBase64().data().decode('utf-8')
			}
		elif isinstance(obj, Qt.SortOrder):
			return {
				'__sortorder__': True,
				'data': int(obj)
			}
		elif isinstance(obj, dt.datetime):
			return {
				'__datetime__': True,
				'data': obj.strftime('%Y-%m-%d %H:%M:%S.%f')
			}
		elif isinstance(obj, dt.date):
			return {
				'__date__': True,
				'data': obj.strftime('%Y-%m-%d')}
		return obj

	def _json_decoder(self, dct):
		if '__qbytearray__' in dct:
			return QtCore.QByteArray.fromBase64(dct['data'].encode('utf-8'))
		elif '__sortorder__' in dct:
			return (
				Qt.SortOrder.DescendingOrder
				if dct['data'] == 0 else
				Qt.SortOrder.AscendingOrder
			)
		elif '__datetime__' in dct:
			return dt.datetime.strptime(dct['data'], '%Y-%m-%d %H:%M:%S.%f')
		elif '__date__' in dct:
			return dt.datetime.strptime(dct['data'], '%Y-%m-%d').date()
		return dct

	def _giorgio_moroder(self):
		print('poof')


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
	# type: (str, str, str) -> tuple(Path, dict)
	if not backupfile:
		backupfile = latest_backup(group, name)

	json_settings = JsonSettings(group, name, backupfile)
	settings = json_settings.read()

	from qshot.qt.QtCore import QSettings
	qsettings = QSettings(group, name)
	for k, v in settings.items():
		qsettings.setValue(k, v)
	return backupfile, settings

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

def getSetting(key):
	from qshot.gui.main_config import GuiConfig
	if key=='mediaviewer':
		settings = QtCore.QSettings(*GuiConfig._QSETTINGS_ID)
		return settings.value(key)

if __name__=='__main__':
	poof1 = JsonSettings('qshot-3.0', 'QshotWindow').save()
	poof2 = JsonSettings('qshot-3.0', 'OLD_CONFIG').save()
