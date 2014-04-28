from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.icons as qicons
import qshot.gui.widgetss.statusCombo as cbCombo
import qshot.gui.widgets as widgets
import qshot.gui.toolbar3 as tb3
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)




class ToolBar(tb3.ToolBar):
	page_type = 'Shot'
	signal_assetfile_filters_changed = QtCore.pyqtSignal()

	__debug = register_logger(_LOGNAME+'.ToolBar').debug

	def __init__(self, *args, **kwargs):
		super(ToolBar, self).__init__(*args, **kwargs)

	def add_items(self):
		self.__debug('')

##		ICONS = [
##			cbCombo.Entry('Concept', 'Concept'),
##			cbCombo.Entry('Design', 'Design'),
##			cbCombo.Entry('Turnaround', 'Turnaround'),
##			cbCombo.Entry('RenderTest', 'RenderTest'),
##		    cbCombo.Entry('Reference', 'Reference')]

		types = [{'name':x} for x in ('Concept', 'Design', 'Turnaround',
				                      'RenderTest', 'Reference')]

##		self.filter_type = cbCombo.IconCheckBoxCombo(self, ICONS)
##		self.filter_type.setMinimumWidth(120)
##		self.filter_type.lineEdit().showText_yesReally_wtf = True
##
##		self.filter_type.checkStateChanged.connect(
##		    lambda: self.signal_assetfile_filters_changed.emit())

		self.filter_type = widgets.EntityCombo2(self, types)

		self.filter_type.changed.connect(
		    lambda: self.signal_assetfile_filters_changed.emit())

		self.filter_approved_checkbox = QtGui.QCheckBox('Show approved only')
		self.filter_approved_checkbox.clicked.connect(
		    lambda: self.signal_assetfile_filters_changed.emit())

		self.mainLayout.addWidget(QtGui.QLabel('Type: '))
		self.mainLayout.addWidget(self.filter_type)
		self.mainLayout.addWidget(QtGui.QLabel('  '))
		self.mainLayout.addWidget(self.filter_approved_checkbox)

	def _emit_filters_changed(self):
		self.__debug('')
		self.signal_assetfile_filters_changed.emit()