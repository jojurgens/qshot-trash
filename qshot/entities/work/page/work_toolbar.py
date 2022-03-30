from qshot.qsix import *
from datetime import datetime, date
from calendar import monthrange
import pprint
import qshot
from qshot import api
import qshot.icons2 as qicons
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt import qtwidgets2 as qtw
from qshot.gui import toolbar3
from qshot.apps.qclock.sync_hours_helpers import _log1, _log2

from qshot import loggers
LOG = loggers.getLogger('qshot.qclock.create')
LOG.setLevel(loggers.NAG)


class ToolBar(toolbar3.ToolBar):
	page_type = 'Work'
	shitHackSignal = QtCore.Signal()
	_log = loggers.getLogger(__name__+'.ToolBar')

	def __init__(self, *args, **kwargs):
		toolbar3.ToolBar.__init__(self, *args, **kwargs)
		if not self.app18.app_id or (self.app18.app_id[1] != 'QshotWindow' and self.page_type=='Work'):
			# HackSmack - we have diferent needs in Work Page and QClock gui,
			# so just inject additional widgets into toolbar when running QClock.
			# No time to clean it up. Sorry
			# (app_id should be QClock of course)
			from qshot.entities.work.page.work_toolbar_qclock import MegaNiceToolbar
			self.megaWidget = MegaNiceToolbar(self)

	def _addToolBarItems(self):
		lab = qtw.Label(self, 'Qore TimeLogs    ',
		                styleSheet='color:rgb(200,200,200);font-weight:bold; font-size:14px',
		                parentLayout=self.mainLayout)
		self.mainLayout.addWidget(lab)

		self.buildDateWidgets()
		qtw.Label(self,
	              ('This is a live view of all none-QShot hour entries in Qore - reformatted so that each row represents a single day.'
	               '\nChanges made to hours and comments here, are auto saved to Qore'),
	              styleSheet='color:rgb(180,180,180)',
	              parentLayout=self.mainLayout)

		self.useTestDatabase = QtGui.QCheckBox('Use Test Database')
		self.useTestDatabase.clicked.connect(self.shitHackSignal)
		#self.mainLayout.addWidget(self.useTestDatabase)
		self.useTestDatabase.hide()

	def buildDateWidgets(self):
		now = datetime.now()
		lastDayInMonth = monthrange(now.year, now.month)[1]
		self.fromDateEnabled, self.fromDate = self.dateWidget('From: ', date(now.year, now.month, 1))
		self.toDateEnabled, self.toDate = self.dateWidget('To: ', date(now.year, now.month, lastDayInMonth))
		self.mainLayout.addWidget(qtw.Label('      '))

	def dateWidget(self, label, defaultDate):
		checkbox = qtw.CheckBox(self, label)

		widget = QtGui.QDateEdit(self)
		widget.setCalendarPopup(True)
		widget.dateChanged.connect(self.shitHackSignal)
		widget.setEnabled(False)
		widget.setDate(defaultDate)

		checkbox.clicked.connect(widget.setEnabled)
		checkbox.clicked.connect(self.shitHackSignal)

		self.mainLayout.addWidget(checkbox)
		self.mainLayout.addWidget(widget)
		self.mainLayout.addWidget(qtw.Label('  '))
		return checkbox, widget

	def guiValues(self):
		return {
			'fromDateEnabled': self.fromDateEnabled.isChecked(),
			'toDateEnabled': self.toDateEnabled.isChecked(),
			'fromDate': self.fromDate.date().toPyDate(),
			'toDate': self.toDate.date().toPyDate()
		}




def _demo(exec_=True):
	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	widget = ToolBar(None, None, None)
	from qshot.qt.style import applyStyle
	applyStyle()
	if exec_:
		widget.show()
		qapp.exec_()
	return widget

if __name__=='__main__':
	_demo()

