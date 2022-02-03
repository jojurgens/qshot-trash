# -*- coding: utf-8-*-

from __future__ import absolute_import
from qsix import *
import qshot.icons2 as qicons
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt import qtwidgets2 as qtw
from qshot.gui import toolbar3
from qshot.entities.skattefunn.page import skattefunn_config as conf


class ToolBar(toolbar3.ToolBar):
	page_type = 'Skattefunn'

	def _addToolBarItems(self):
		qtw.PushButton('Show Report',
					   parentLayout = self.mainLayout,
					   clicked = self.showReport)

		def makeButton(label, code, hotKey, width=50):
			#if hotKey:
			#	label += '  - %s' % hotKey
			#	width += 20

			return qtw.PushButton(label, width = width,
								  toolTip = conf.TOOLTIPS[code],
								  parentLayout = self.mainLayout,
								  clicked = lambda *x: self.signal_command.emit('clickaButt', {'value': code}),
								  styleSheet = 'background-color:{}; color:{}'.format(*conf.COLORS[code]))

		for label, code in (['Realtime:  ', None],
						   ['Proto',      'prototype2'],
						   ['Beta 1',     'beta1'],
						   ['Debrief',    'debrief'],
						   ['Stabil',     'stabil'],
						   ['Beta 2',      'beta2'],
						   ['   Batch:  ', None],
						   ['Send',       'sende_data'],
						   ['Log',        'log'],
						   ['Rapport',    'rapport'],
						   ['Sky',        'sky'],
						   ['DataAvh',    'sporing'],
						   ['Prio',       'prioritere'],
						   ):
			if not code:
				qtw.Label(label, parentLayout=self.mainLayout,
						  styleSheet='font-weight:bold;font-size:12px')
			else:
				hotKey = conf.HOTKEYS.get(code)
				#if hotKey:
				#	label += ' (%s)' % hotKey
				makeButton(label, code, hotKey)

	def showReport(self):
		self.dialog = ReportDialog(self)
		self.dialog.show()
		self.resize(400, 600)

class ReportDialog(QtGui.QDialog):
	def __init__(self, parent):
		super(ReportDialog, self).__init__(parent)
		self.setWindowTitle('ShittyFun')
		self.setWindowIcon(qicons.icons.heart.QIcon)

		with qtw.VBoxLayout(self) as lay:
			self.setLayout(lay)

			self.textEdit = QtGui.QTextEdit(self)
			self.textEdit.setFrameShape(QtGui.QFrame.NoFrame)
			self.textEdit.setStyleSheet('font: 9pt "courier";')
			lay.addWidget(self.textEdit)

			butt = qtw.PushButton('Refresh', clicked=self.refresh)
		self.refresh()

	def refresh(self):
		from qshot.api import execute_query
		data = execute_query(u'SELECT skatteactivity, username as User, ROUND(SUM(skattehours), 1) AS Hours'
							 ' FROM Skattefunn'
							 ' WHERE skattefunny=1'
							 ' GROUP BY skatteactivity, username')
		from qshot.lib.prettytable import PrettyTable

		x = PrettyTable(['Activity', 'User', 'Hours'])
		x.align["Activity"] = "l"
		x.align["User"] = "l"
		x.align["hours"] = "r"
		x.reversesort = True
		x.sortby = "Hours"
		x.float_format = "6.1"
		for row in data:
			x.add_row([row[u'skatteactivity'].capitalize(),
			           row['User'].split(' ')[0],
			           row['Hours']])
		print(x)
		self.textEdit.setText(str(x))



