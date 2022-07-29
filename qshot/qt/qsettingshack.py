from qshot.qsix import cPickle as _cpickle
import os as _os

ENABLED = False #_os.path.exists(_os.path.expandvars('%userprofile%/_qshot/enable_settings_hack.txt'))

class QSettingsHack(object):
	def __init__(self, group, name):
		self.group = group
		self.name = name
		from qshot import Path
		self.picklefile = Path('%%userprofile%%/_qshot/qshot_settings/%s/%s-qsettings.pickle'
							 % (group, name)).expandvars()
		if self.picklefile.exists():
			with open(self.picklefile, 'r') as f:
				try:
					self.settings = _cpickle.load(f)
				except:
					self.settings = {}
		else:
			self.picklefile.parent.mkdir()
			self.clear()
			self.settings = {}
		self.currentGroup = self.settings

	def __repr__(self):
		splat = super(QSettingsHack, self).__repr__().split(' ')
		text = '%s (%s/%s) %s' % (splat[0], self.group, self.name, ' '.join(splat[1:]))
		return text


	def beginGroup(self, key):
		self.currentGroup.setdefault(key, {})
		self.previousGroup = self.currentGroup
		self.currentGroup = self.currentGroup[key]

	def endGroup(self):
		self.currentGroup = self.previousGroup

	def clear(self):
		# todo: Does clearing affect all of settings or the current group?
		self.picklefile.remove()
		self.settings = {}

	def remove(self, key):
		self.currentGroup.pop(key, None)
		self.save()

	def allKeys(self):
		# Does this operate on settings or current group?
		return list(self.settings.keys())

	def value(self, key, default=None):
		return self.currentGroup.get(key, default)

	def setValue(self, key, value):
		self.currentGroup[key] = value
		self.save()

	def remove(self, key):
		self.currentGroup.pop(key, None)
		self.save()

	def save(self):
		with open(self.picklefile, 'w') as f:
			_cpickle.dump(self.settings, f)

# c:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\logview\logview\window.py
# beginReadArray - https://doc.qt.io/qt-5/qsettings.html#beginReadArray
# Adds prefix to the current group and starts reading from an array. Returns the size of the array.
# beginWriteArray
# endArray