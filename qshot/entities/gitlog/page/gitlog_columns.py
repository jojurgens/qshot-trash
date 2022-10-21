# coding: utf-8

import json, pprint
from datetime import date, timedelta
import qshot
from qshot import qgrid
from qshot.qt import QtGui, Qt
import qshot.icons2 as qicons
import qshot.gui.columns.icon_columns as icon_columns
import qshot.entities.gitlog.page.gitlog_config as conf


import qshot.icons2 as QIcons
TT_ICON = qicons.logos.tripletex_16.QPixmap
FM_ICON = qicons.logos.filemaker_16.QPixmap

class ColumnConfig(qgrid.columns.ColumnConfig3):

	_repoIcons   = {x['code']: x['icon'].QPixmap for x in conf.REPOS if x}#.scaled(16, 16, Qt.IgnoreAspectRatio, Qt.SmoothTransformation) for x in conf.REPOS}
	_authorIcons = {x['code']: x['icon'].QPixmap.scaled(16, 16, Qt.IgnoreAspectRatio, Qt.SmoothTransformation) for x in conf.AUTHORS if x}

	def getColumnsData(self):
		conf = [
			# code             name     dtype     editable   hidden  config
			['repo',           '',      'str',    False,    False,  {'dataSetter': self.setRepo,
																	 'cellDelegateClass': icon_columns.IconTextDelegate}],
			['code',           '',      'str',    False,    True,   {}],
			['author',         '',      'str',    False,    False,  {'dataSetter': self.setAuthor,
																	  'cellDelegateClass': icon_columns.IconTextDelegate}],
			['year',           '',      'int',    False,    True,   {}],
			['month',          '',      'int',    False,    True,   {}],
			['date',           '',      'date',   False,    False,  {'dataSetter': self.setDate}],
			['sha',            '',      'str',    False,    True,   {}],
			['message',        '',      'str',    False,    False,  {'dataSetter': self.setMessage}],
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
			'display': value,
			'icon': self._authorIcons.get(rowData['author'])
		}

	def setMessage(self, x, xx, colConfig, rowData):
		msg = rowData['message'].strip().replace('\n', ' - ')
		if msg.startswith('merge'):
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
			'group': date.strftime('%A, %b %d'),
			'groupSort': str(date), # this not working - shows month number not string
			'sort': str(date)
		}

	def setRepo(self, x, xx, colConfig, rowData):
		value = rowData['repo']
		return {
			'value': value,
			'display': value,
			'pixmap': self._repoIcons.get(value)
	}

from qshot.qt import QtGui
font = QtGui.QFont()
font.setPixelSize(11)
QtGui.QApplication.instance().setFont(font)