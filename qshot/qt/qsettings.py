"""
Standalone class that emulates QtCore.QSettings. Settings are saved as
json files rather than being written to registry. If ``ENABLED`` is true,
Qshot will replace the original class with this one.
"""
import os as _os
import sys as _sys
import datetime as _dt
import pprint
import imp
import time
import qshot
from qshot.qsix import cPickle
from qshot import Path
from qshot.qt import QtCore
from qshot.qt.delayedSignalProxy import SignalProxy

# If ENABLED, the QSettingsHack class will completely replace QtCOre.QSettings
ENABLED = False # os.path.exists(os.path.expandvars('%userprofile%/_qshot/enable_settings_hack.txt'))
FORMAT = 'pickle'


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



class QSettingsHack(QtCore.QObject):
	saveSignal = QtCore.Signal()
	saveSignalProxy = None

	def __init__(self, group, name):
		super(QSettingsHack, self).__init__()
		self.group = group
		self.name = name
		self.format = FORMAT
		from qshot import Path
		self.pickleFile = Path('%%userprofile%%/_qshot/qshot_settings/%s/%s-qsettings.pickle'
							   % (group, name)).expandvars()
		self.pyFile = Path('%%userprofile%%/_qshot/qshot_settings/%s/%s_qsettings.py'
		                   % (group, name)).expandvars()

		self.settings = self.read()
		self.currentGroup = self.settings

		if not self.saveSignalProxy:
			self.__class__.saveSignalProxy = SignalProxy(self,
														 self.saveSignal,
														 delay = 0.5,
														 slot = self.save)
			print(self.saveSignalProxy)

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
			module = imp.load_module(self.pyFile.stem,
									  *imp.find_module(self.pyFile.stem,
														[self.pyFile.parent]))
			settings = module.SETTINGS
		print('Read settings in {:.2f} seconds from {}'
			  .format(time.time()-tm, self.pyFile.stem))
		return settings

	def beginGroup(self, key):
		self.currentGroup.setdefault(key, {})
		self.previousGroup = self.currentGroup
		self.currentGroup = self.currentGroup[key]

	def endGroup(self):
		self.currentGroup = self.previousGroup

	def clear(self):
		# todo: Does clearing affect all of settings or the current group?
		self.pyFile.remove()
		self.pickleFile.remove()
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
		print('save')
		tm = time.time()
		#if not self.pickleFile.parent.exists():
		#	self.pickleFile.parent.mkdir()
		if self.format=='pickle':
			saveSettings(self.pickleFile, self.settings, 'pickle')
		else:
			saveSettings(self.pyFile, self.settings, 'python')


# c:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\logview\logview\window.py
# beginReadArray - https://doc.qt.io/qt-5/qsettings.html#beginReadArray
# Adds prefix to the current group and starts reading from an array. Returns the size of the array.
# beginWriteArray
# endArray


def saveSettings(filepath, settings, format=FORMAT):
	tm = time.time()
	filepath = Path(filepath)

	if not filepath.parent.exists():
		filepath.parent.mkdir()

	if format=='pickle':
		with open(filepath, 'w') as f:
			cPickle.dump(settings, f)
	else:
		text = pprint.pformat(settings)
		print('    pprint in {tm:.2f} seconds'.format(tm = time.time()-tm))
		tm = time.time()
		for x in ('PyQt4', 'PyQt5', 'PyQt6', 'PySide2', 'PySide6'):
			text = text.replace(x+'.', '')
		text = (
			'import datetime',
			'from qshot.qt import QtCore',
			'',
			'SETTINGS = ' + text
		)
		with open(filepath, 'w') as f:
			f.write('\n'.join(text))

	tm = time.time() - tm
	print('Saved settings in {tm:.2f} seconds to {filepath}'.format(**locals()))

