import os
import datetime as dt
import qshot
import qshot.lib.helpers as h
from qshot.qt import QtCore, QtGui, QtCore
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw
from qshot import loggers2 as loggers
from qshot.gui import toolbar3
import qshot.entities.work.page.work_toolbar

class ToolBar(qshot.entities.work.page.work_toolbar.ToolBar):
	page_type = 'QClock'
	shitHackSignal = QtCore.Signal()
	_log = loggers.getLogger(__name__+'.ToolBar')

	def _addToolBarItems(self):
		self.mainLayout.addWidget(qtw.Label('Week:  '))
		self.weekCombo = WeekCombo(self)
		self.mainLayout.addWidget(self.weekCombo)
		self.weekCombo.currentIndexChanged.connect(self.weekChanged)

	def weekChanged(self, index):
		app = qshot.get_app(self)
		app.something_happened('week_changed', week=index+1)



class WeekCombo(QtGui.QComboBox):
	def __init__(self, parent):
		super(WeekCombo, self).__init__(parent)
		app = qshot.get_app(self)
		app.register_widget('WeekCombo', self)
		for i in range(1, 53):
			dates = h.days_in_week(2022, i) # jaaa jeg veeeeet
			text = '%i (%s)' % (i, dates[0].strftime('%b %d'))
			self.addItem(text)
		#week = dt.datetime.today().isocalendar()[1]
		#self(self, str(week))

	def contextChanged(self, context):
		self.setCurrentIndex(context.week-1)
