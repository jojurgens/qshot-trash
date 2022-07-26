# -*- coding: utf-8-*-

from __future__ import absolute_import

import qshot.icons2 as qicons
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt import qtwidgets2 as qtw
from qshot.gui import toolbar3
from qshot.entities.skattefunn.page import skattefunn_config as conf
import qshot.entities.skattefunn.scripts.report as report
import qshot.qt.style.config.color
from qshot.qsix import reload

class ToolBar(toolbar3.ToolBar):
	page_type = 'Skattefunn'

	def _addToolBarItems(self):
		qtw.PushButton(' Show Report ',
					   styleSheet = qshot.qt.style.config.color.BUTTON_CSS['blue'],
					   parentLayout = self.mainLayout,
					   clicked = self.showReport)

		def makeButton(label, code, hotKey, width=50):
			if 'Unknown' in code:
				width = 60
			return qtw.PushButton(label, width = width,
								  toolTip = conf.TOOLTIPS[code],
								  parentLayout = self.mainLayout,
								  clicked = lambda *x: self.signal_command.emit('clickaButt', {'value': code}),
								  styleSheet = 'background-color:{}; color:{}'.format(*conf.COLORS[code]))

		qtw.Label('  RealTime: ', parentLayout=self.mainLayout,
				  toolTip = conf.REALTIME_TEXT)
		for label, code in (['Beta 1',     'beta1'],
							['Debrief',    'debrief'],
							['Stabil',     'stabil'],
							['Unknown1',   'Unknown1'],
							['   Batch:  ', None],
							['Send',       'sende_data'],
							['Log',        'log'],
							['Rapport',    'rapport'],
							['Sky',        'sky'],
							['DataAvh',    'sporing'],
							['Prio',       'prioritere'],
							['Unknown2',   'Unknown2'],
							):
			if not code:
				qtw.Label(label, parentLayout=self.mainLayout)
			else:
				hotKey = conf.HOTKEYS.get(code)
				makeButton(label, code, hotKey)

		qtw.Label(' ', parentLayout = self.mainLayout)
		qtw.PushButton(' Jupyter ',
					   parentLayout = self.mainLayout,
			           clicked = self.runJupyter,
			           icon = qicons.Icon(r"C:\Python27\Lib\site-packages\qtconsole\resources\icon\JupyterConsole.svg").QIcon)

	def showReport(self):
		self.dialog = ReportDialog(self)
		self.dialog.show()
		self.resize(1000, 900)

	def runJupyter(self):
		import os
		os.chdir(qshot.ROOT + '/entities/skattefunn/scripts')
		os.system('start jupyter-notebook')

class ReportDialog(QtGui.QDialog):
	def __init__(self, parent):
		super(ReportDialog, self).__init__(parent)
		self.setWindowTitle('ShittyFun')
		self.setWindowIcon(qicons.icons.heart.QIcon)

		with qtw.VBoxLayout(self) as lay:
			self.setLayout(lay)
			import qshot.qt.QtWebKit as QtWebKit
			from qshot.qt.QtWebKit import QWebView

			self.webview = QtWebKit.QWebView(self)
			lay.addWidget(self.webview)
			with qtw.HBoxLayout(self):
				butt = qtw.PushButton('Refresh', clicked=self.refresh)
				butt = qtw.PushButton('Save', clicked=self.saveReport)
		self.refresh()

	def refresh(self):
		reload(report)
		text = report.generate_html()
		self.webview.setHtml(text)

	def saveReport(self):
		import qshot.entities.skattefunn.scripts.report as report
		reload(report)
		text = report.generate_html()
		from qshot import Path
		htmlfile = Path(r'c:\qvisten_pipeline\qshot_dump\shittyfun_report.html')
		htmlfile.write(text)
		htmlfile.selectfile()


