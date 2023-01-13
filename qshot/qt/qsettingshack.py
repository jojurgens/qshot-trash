from qshot.qsix import cPickle as _cpickle
import os as _os

ENABLED = _os.path.exists(_os.path.expandvars('%userprofile%/_qshot/enable_settings_hack.txt'))

class QSettingsHack(object):
	def __init__(self, group, name):
		self.group = group
		self.name = name
		from qshot import Path
		self.pickleFile = Path('%%userprofile%%/_qshot/qshot_settings/%s/%s-qsettings.pickle'
							   % (group, name)).expandvars()
		self.jsonFile = Path('%%userprofile%%/_qshot/qshot_settings/%s/%s-qsettings.json'
							 % (group, name)).expandvars()
		if self.pickleFile.exists():
			with open(self.pickleFile, 'r') as f:
				try:
					self.settings = _cpickle.load(f)
				except:
					self.settings = {}
		else:
			self.pickleFile.parent.mkdir()
			self.clear()
			self.settings = {}
		self.currentGroup = self.settings

	def __repr__(self):
		splat = super(QSettingsHack, self).__repr__().split(' ')
		text = '%s (%s/%s) %s' % (splat[0], self.group, self.name, ' '.join(splat[1:]))
		return text

	# c:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\logview\logview\window.py
	# beginReadArray - https://doc.qt.io/qt-5/qsettings.html#beginReadArray
	# Adds prefix to the current group and starts reading from an array. Returns the size of the array.
	# beginWriteArray
	# endArray

	def beginGroup(self, key):
		self.currentGroup.setdefault(key, {})
		self.previousGroup = self.currentGroup
		self.currentGroup = self.currentGroup[key]

	def endGroup(self):
		self.currentGroup = self.previousGroup

	def clear(self):
		# todo: Does clearing affect all of settings or the current group?
		self.pickleFile.remove()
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
		import json
		from bson import json_util

		##with open(self.jsonFile, 'w') as f:
		##	jsonData = json.dumps(self.settings,
		##						  indent = 4,
		##						  default = json_util.default)
		##	f.write(jsonData)

		with open(self.pickleFile, 'w') as f:
			_cpickle.dump(self.settings, f)


def qsettings_encode(o):
	from qshot.qt.QtCore import QByteArray #, QString
	#if 'QByteArray' in str(type(o)):
	#	#hexed = o.toHex()
	#	#byteArray2 = QByteArray.fromHex(hexed)
	#	#assert o == byteArray2
	#	#return hexed
	#	'<<<%s>>>' % o
	try:
		return u'BALLZZ! <<<%s>>>' % o
	except:
		return 'BALLZZ!'
