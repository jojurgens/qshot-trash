import datetime as dt
import json
import sys
import time

import qshot
from qshot import Path, loggers
from qshot.qt import QtCore, Qt
from qshot.qt.settings import helpers
##from qshot.qt.settings.qsettings import , allKeysValues, LOG, QSettingsOverride
from .qsettings import getQSettings, allKeysValues
from . import helpers

LOG = loggers.getLogger('qshot.SETTINGS.json_settings')

class JsonSettings(object):
	# Note: It's possible to save QSettings as ini files, but most of it will just be
	#       QVariant binary data, so we're sticking to readable json settings files
	#       eg: QtCore.QSettings('qsettings-%s-%s.ini' % (group, name), QtCore.QSettings.IniFormat)
	_cleared_settings = False
	def __init__(self, group, name, filepath=''):
		self.group = group.replace('-py3', '')
		self.name = name
		self.filepath = Path(filepath) or helpers.settings_path(group, name)

	def __repr__(self):
		splat = super(JsonSettings, self).__repr__().split(' ')
		text = '%s (%s/%s) %s' % (splat[0], self.group, self.name, ' '.join(splat[1:]))
		return text

	def _saveJsonSettings(self, data, filepath='', called_by=None):
		# Note, if you get ValueError: Circular reference detected here, the most likely
		# reason is that the json encoder is barfin' on some Qt data type. See implementation
		# for QByteArray and other types below in self._json_encoder() for how
		# to handle this
		if self._cleared_settings:
			return

		if not data:
			qsettings = getQSettings(self.group, self.name)
			data = allKeysValues(qsettings)

		tm = time.time()

		extra = 'children' if self.name.lower()=='qshotwindow' else 'widgets'
		savedata = data.copy()
		extra_data = savedata.pop(extra, None)

		if (self.group, self.name) == ('qshot-3.0', 'OLD_CONFIG'):
			helpers._remove_stupid_data(savedata)

		filepath = Path(filepath) if filepath else self.filepath # type: qshot.Path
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
			helpers._remove_stupid_data(data)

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

	def _to_int(self, obj):
			try:
				return int(obj) # qt 4/6
			except:
				return obj.value # qt 6

	def _json_encoder(self, obj):
		if isinstance(obj, tuple):
			obj
		if isinstance(obj, QtCore.QByteArray):
			return {
				'__qbytearray__': True, 'data': obj.toBase64().data().decode('utf-8'),
			}
		elif isinstance(obj, Qt.SortOrder):
			return {
			    '__sortorder__': True, 'data': self._to_int(obj)
			}
		elif isinstance(obj, Qt.Orientation):
			return {
			    '__orientation__': True, 'data': self._to_int(obj)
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
		elif '__orientation__' in dct:
			return (
				Qt.Orientation.Horizontal if dct['data'] == 1 else Qt.Orientation.Vertical
			)
		elif '__qpoint__' in dct:
			return QtCore.QPoint(*dct['data'])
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