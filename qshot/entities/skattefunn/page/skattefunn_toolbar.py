from __future__ import absolute_import
from qsix import *
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt import qtwidgets2 as qtw
from qshot.gui import toolbar3
from qshot.entities.skattefunn.page import skattefunn_config as conf


class ToolBar(toolbar3.ToolBar):
	page_type = 'Skattefunn'

	def _addToolBarItems(self):
		def makeButton(label, key):
			return qtw.PushButton(label, width=50,
								  toolTip=conf.TOOLTIPS[key],
								  parentLayout=self.mainLayout,
								  clicked = lambda *x: self.signal_command.emit('clickaButt', {'value': key}),
								  styleSheet='background-color:{}; color:{}'.format(*conf.COLORS[key]))

		for label, key in (['Realtime:  ', None],
						   ['Proto',      'prototype2'],
						   ['Beta',       'beta1'],
						   ['Debrief',    'debrief'],
						   ['Stabil',     'stabil'],
						   ['beta2',      'beta2'],
						   ['   Batch:  ', None],
						   ['Send',       'sende_data'],
						   ['Prio',       'prioritere'],
						   ['Log',        'log'],
						   ['Rapport',    'rapport'],
						   ['Sky',        'sky'],
						   ['DataAvh',      'sporing']):
			if not key:
				qtw.Label(label, parentLayout=self.mainLayout,
						  styleSheet='font-weight:bold;font-size:12px')
			else:
				makeButton(label, key)

	def guiValues(self):
		qssak
		return {
			#'fromDateEnabled': self.fromDateEnabled.isChecked(),
			#'toDateEnabled': self.toDateEnabled.isChecked(),
			#'fromDate': self.fromDate.date().toPyDate(),
			#'toDate': self.toDate.date().toPyDate()
		}