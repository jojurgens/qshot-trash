# coding: utf-8

import json, pprint
from datetime import date, timedelta
import qshot
from qshot.qt import QtGui, Qt
import qshot.icons2 as qicons
import qshot.qgrid.columns as qgrid_columns
import qshot.gui.columns.icon_columns as icon_columns


import qshot.icons2 as QIcons
TT_ICON = qicons.logos.tripletex_16.QPixmap
FM_ICON = qicons.logos.filemaker_16.QPixmap

class ColumnConfig(qgrid_columns.ColumnConfig3):

	def getColumnsData(self):
		conf = [
			# code             name     dtype     editable   hidden/config
			['repo',           '',      'str',    False,     {'dataSetter': self.setRepo,
															  'cellDelegateClass': icon_columns.IconTextDelegate}],
			['code',           '',      'str',    False,     True],
			['author',         '',      'str',    False,     {'dataSetter': self.setAuthor}],
			['date',           '',      'str',    False,     {'dataSetter': self.setDate}],
			['sha',            '',      'str',    False,     True],
			['message',        '',      'str',    False,     {'dataSetter': self.setMessage}],
		]

		self.args = {
		    'no_grouping': ['code', 'sha', 'message'],
		    'defaultColumnWidths': {'author': 74, 'date': 66, 'repo': 76}
		}
		return conf

	def setAuthor(self, x, xx, colConfig, rowData):
		value = rowData['author']
		for name in ('Jo', 'Raymond', 'Frode'):
			if value.lower().startswith(name.lower()):
				value = name
		value = value.replace('mohrsen', 'Frode')
		return {
			'value': value,
			'display': value
		}

	def setMessage(self, x, xx, colConfig, rowData):
		msg = rowData['message'].replace('\n', ' - ')
		if msg.startswith('Merge'):
			msg = 'Merge'

		return {
			'value': rowData['message'],
			'display': msg
		}

	def setDate(self, x, xx, colConfig, rowData):
		date = rowData['date']
		datestr = date.strftime('%b %d')

		return {
			'value': date,
			'display': datestr,
			'cellData-hello':   '1qedee',
			'group': date.strftime('%B'),
			'groupSort': str(date), # this not working - shows month number not string
			'sort': str(date)
		}

	_icons = {
		'qshot_releases':  qicons.qshot_logo.QPixmap,
		'qshot':     qicons.qshot_logo.QPixmap,
		'studio':    qicons.qvisten.qvistenGreen.QPixmap,
		'qcache':    qicons.qshot.watermark.QPixmap,
		'qscripts':  qicons.apps.maya.QPixmap,
		'qnuke':     qicons.apps.nuke14.QPixmap,
		'qudini':    qicons.logos.houdini_16.QPixmap,
		'qpublish':  qicons.qshot.qpublish16.QPixmap,
		'light_toolbox':  qicons.qshot.info.QPixmap
	}
	def setRepo(self, x, xx, colConfig, rowData):
		value = rowData['repo']
		return {
			'value': value,
			'display': value,
			'pixmap': self._icons.get(value)
	}

from qshot.qt import QtGui
font = QtGui.QFont()
font.setPixelSize(11)
QtGui.QApplication.instance().setFont(font)