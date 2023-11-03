"""
Standalone class that emulates QtCore.QSettings. Settings are saved as
json files rather than being written to registry. If ``ENABLED`` is true,
Qshot will replace the original class with this one.
"""
import os
import json
import pprint
import imp
import time
import datetime as dt

import qshot
from qshot import Path
from qshot.qsix import cPickle
from qshot.qt import QtCore
from qshot.qt.delayedSignalProxy import SignalProxy


class QSettingsHack(QtCore.QObject):
	# If qshot.config.experimental.JSONPREFS, this completely replaces QtCOre.QSettings
	format = 'json'
	saveSignal = QtCore.Signal()
	saveSignalProxy = None

	def __init__(self, group, name):
		super(QSettingsHack, self).__init__()
		self.group = group
		self.name = name
		self.jsonHackyDoodle = JsonSettings(group, name)
		self.pickleFile = settingsPath(group, name, 'pickle')
		self.pyFile     = settingsPath(group, name, 'py')
		self.jsonFile   = settingsPath(group, name, 'json')

		self.settings = self.read()
		self.currentGroup = self.settings

		if not self.saveSignalProxy:
			self.__class__.saveSignalProxy = SignalProxy(
				self, self.saveSignal, delay=0.5, slot=self.save
			)

	def __repr__(self):
		splat = super(QSettingsHack, self).__repr__().split(' ')
		text = '%s (%s/%s) %s' % (splat[0], self.group, self.name, ' '.join(splat[1:]))
		return text

	def read(self, errors='strict'):
		tm = time.time()
		settings = {}
		if self.format == 'pickle' and self.pickleFile.exists():
			with open(self.pickleFile, 'r') as f:
				if errors=='strict':
					settings = cPickle.load(f)
				else:
					try:
						settings = cPickle.load(f)
					except Exception as err:
						if errors.startswith('warn'):
							print(repr(err))

		elif self.format=='python' and self.pyFile.exists():
			blarggh = imp.find_module(self.pyFile.stem, [self.pyFile.parent])
			module = imp.load_module(self.pyFile.stem, *blarggh)
			settings = module.SETTINGS
		elif self.format=='json' and self.jsonFile.exists():
			settings = self.jsonHackyDoodle._read_split_settings(self.jsonFile, self.group, self.name)

		print(
			'Read settings in {:.2f} seconds from {}'.format(
			time.time()-tm, self.pyFile.stem
		))
		return settings

	def beginGroup(self, key):
		self.currentGroup.setdefault(key, {})
		self.previousGroup = self.currentGroup
		self.currentGroup = self.currentGroup[key]

	def endGroup(self):
		self.currentGroup = self.previousGroup

	def clear(self):
		# todo: Does clearing affect all of settings or the current group?
		for f in (self.pyFile, self.pickleFile, self.jsonFile):
			if f.exists():
				f.remove()
		self.settings = {}

	def remove(self, key):
		self.currentGroup.pop(key, None)
		self.saveSignal.emit()

	def allKeys(self):
		# Does this operate on settings or current group?
		return list(self.settings.keys())

	def value(self, key, default=None):
		return self.currentGroup.get(key, default)

	def setValue(self, key, value):
		self.currentGroup[key] = value
		self.saveSignal.emit()

	def remove(self, key):
		self.currentGroup.pop(key, None)
		self.saveSignal.emit()

	def save(self):
		dumpSettings(self.group, self.name, assert_equal=False)


# c:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\logview\logview\window.py
# beginReadArray - https://doc.qt.io/qt-5/html#beginReadArray
# Adds prefix to the current group and starts reading from an array. Returns the size of the array.
# beginWriteArray
# endArray

def allKeysValues(group, name):
	settings = {}
	qsettings = QtCore.QSettings(group, name) # ('qshot-3.0', 'QshotWindow'), ['qshot-3.0', 'OLD_CONFIG']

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

	def __init__(self, group, name):
		self.group = group
		self.name = name

	def save(self, format='json', assert_equal=1):
		group, name = self.group, self.name
		settings = allKeysValues(group, name)

		filepath = settingsPath(group, name, format)
		filepath.parent.mkdir()

		tm = time.time()

		if format=='python':
			# Python and pickle formats are just for testing and will be removed
			formatted = pprint.pformat(settings, indent=4)

			if 'QByteArray' in formatted:
				for x in ('PyQt4', 'PyQt5', 'PyQt6', 'PySide2', 'PySide6'):
					formatted = formatted.replace(x + '.', '')

			text = (
				'import datetime\n'
				'from qshot.qt import QtCore\n\nSETTINGS = %s'
				% formatted
			)
			filepath.write(text)

		elif format=='pickle':
			from qshot.qsix import pickle
			with open(filepath, 'w') as f:
				pickle.dump(settings, f)

		elif format=='json':
			self._write_split_settings(filepath, group, name, settings)

		print('Write {}: {:.2f} sec:'.format(filepath.bslash, time.time()-tm))

		tm = time.time()
		if assert_equal:
			if format=='json':
				reread_settings = self._read_split_settings(filepath, group, name)
			elif format=='pickle':
				with open(filepath, 'r') as f:
					reread_settings = pickle.load(f)
			elif format=='python':
				import imp
				module = imp.load_module(
					filepath.stem, *imp.find_module(filepath.stem, [filepath.parent])
				)
				reread_settings = module.SETTINGS

			from qshot.lib.qdebug import compare_dicts
			compare_dicts(settings, reread_settings, raise_on_error=False)
			assert reread_settings == settings

			print('Read {}: {:.2f} sec:'.format(filepath.bslash.str, time.time()-tm))
		return filepath

	def _write_split_settings(self, filepath, group, name, settings):
		extra = 'children' if name.lower()=='qshotwindow' else 'widgets'
		settings = settings.copy()
		extra_data = settings.pop(extra, None)
		with open(filepath, 'w') as f:
			json.dump(settings, f, indent=4, sort_keys=True, default=self._json_encoder)

		with open(filepath.replace('.json', '--%s.json' % extra), 'w') as f:
			json.dump(extra_data, f, indent=4, sort_keys=True, default=self._json_encoder)
		json

	def _read_split_settings(self, filepath, group, name):
		# Read settings.json and settings--children.json/settings--widgets.json+
		# and combine into one dict
		extra = 'children' if name.lower()=='qshotwindow' else 'widgets'

		with open(filepath, 'r') as f:
			data = json.load(f, object_hook=self._json_decoder)

		with open(filepath.replace('.json', '--%s.json' % extra), 'r') as f:
			extra_data = json.load(f, object_hook=self._json_decoder)

		data[extra] = extra_data
		return data

	def _json_encoder(self, obj):
		if isinstance(obj, QtCore.QByteArray):
			return {'__qbytearray__': True, 'data': obj.toBase64().data().decode('utf-8')}
		elif isinstance(obj, dt.datetime):
			return {'__datetime__': True, 'data': obj.strftime('%Y-%m-%d %H:%M:%S.%f')}
		elif isinstance(obj, dt.date):
			return {'__date__': True, 'data': obj.strftime('%Y-%m-%d')}
		return obj

	def _json_decoder(self, dct):
		if '__qbytearray__' in dct:
			return QtCore.QByteArray.fromBase64(dct['data'].encode('utf-8'))
		elif '__datetime__' in dct:
			return dt.datetime.strptime(dct['data'], '%Y-%m-%d %H:%M:%S.%f')
		elif '__date__' in dct:
			return dt.datetime.strptime(dct['data'], '%Y-%m-%d').date()
		return dct

	def _giorgio_moroder(self):
		print('poof')



def settingsPath(group, name, format='json'):
	ext = 'py' if format=='python' else format
	return Path(
		'%%userprofile%%/_qshot/qshot_settings/%s/%s.%s'
		% (group.lower(), name.lower(), ext)
		).expandvars()

def dumpAll():
	poof1 = JsonSettings('qshot-3.0', 'QshotWindow').save()
	poof2 = JsonSettings('qshot-3.0', 'OLD_CONFIG').save()
	return poof1, poof2

"""
import pickle
_pickleDumpOrig = pickle.dump
_pickleDumpSOrig = pickle.dumps
_pickleloadOrig = pickle.load
_pickleloadsOrig = pickle.loads

def pikkDump(*args, **kwargs):
	return _pickleDumpOrig(*args, **kwargs)
pickle.dump = pikkDump

def pikkDumpS(*args, **kwargs):
	return _pickleDumpSOrig(*args, **kwargs)
pickle.dumps = pikkDumpS

def pikkLoad(*args, **kwargs):
	return _pickleloadOrig(*args, **kwargs)
pickle.load = pikkLoad

def pikkLoads(*args, **kwargs):
	return _pickleloadsOrig(*args, **kwargs)
pickle.loads = pikkLoads
"""

if __name__=='__main__':
	dumpAll()
