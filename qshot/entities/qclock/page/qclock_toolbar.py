from qshot.qsix import range2

import os
import datetime as dt
import qshot
import qshot.lib.helpers as h
from qshot.qt import QtCore, QtGui, QtCore
import qshot.qt.style as qtstyle
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw
import qshot.qt.qtwidgets2 as qtw2
from qshot import loggers2 as loggers
from qshot.gui import toolbar3
import qshot.entities.work.page.work_toolbar
import qshot.apps.qclock.config as qcl

LOG = qshot.loggers.getLogger(__name__)

class ToolBar(qshot.entities.work.page.work_toolbar.ToolBar):

	def _addToolBarItems(self):
		self.mainLayout.addWidget(qtw.Label('Week:  '))
		self.weekWidget = WeekSelector(self)
		self.mainLayout.addWidget(self.weekWidget)

		self.mainLayout.addWidget(qtw.Label('  '))
		cb = qtw.CheckBox(self, 'Hide empty rows',
						  #clicked=self.hideEmptyChanged, # no workie, why?
						  parentLayout=self.mainLayout)
		cb.clicked.connect(self.hideEmptyChanged)

		try:
			layout = self.mainLayout.children()[0]
			layout.addWidget(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
			                                   QtGui.QSizePolicy.Minimum))
		except:
			self.addWidget(qtw.Label(self, '                         ',
				                     sizePolizy=[QtGui.QSizePolicy.Expanding,
				                                 QtGui.QSizePolicy.Minimum]))
		if qshot.DEBUGMODE and not qshot._SHOW_OLD_QCLOCK_PAGE:
			from qshot.lib.qdebug.widgets import build_debugbar
			bar = build_debugbar(self)
			self.mainLayout.addWidget(bar)
			self.mainLayout.addWidget(QtGui.QLabel('   '))

		qtw.PushButton(self, 'Add Activities',
					   clicked = self.addActivities,
					   styleSheet = qtstyle.STYLESHEET.BUTTON_CSS['blue'],
					   parentLayout=self.mainLayout)

	def hideEmptyChanged(self, state):
		LOG.nag('hide_empty_changed')
		app = qshot.get_app(self)
		app.message_from_child(qcl.constants.HIDE_EMPTY_CHANGED, hide_empty=state)

	def addActivities(self):
		app = qshot.get_app(self)
		app.message_from_child(qcl.constants.SHOW_ADD_ACTIVITIES_DIALOG, {})


class WeekSelector(QtGui.QWidget):
	def __init__(self, parent):
		super(WeekSelector, self).__init__(parent)
		app = qshot.get_app(self)
		try:
			app._app_connect(self)
		except:
			app.register_widget('WeekSelector', self) # Old Qshot app

		with qtw2.HBoxLayout(self) as self.mainLayout:
			self._setPrevious = qtw2.PushButton(self, text='<',
												flat=True, width=20,
												clicked=lambda: self.stepWeek(-1))
			self._setNext = qtw2.PushButton(self, text='>',
											flat=True, width=20,
											clicked=lambda: self.stepWeek(1))
			self._combo = WeekCombo(self)
			self._combo.currentIndexChanged.connect(self.weekChanged)
		self.mainLayout.setContentsMargins(0,0,0,0)
		self.mainLayout.setSpacing(0)

	def stepWeek(self, direction):
		self._combo.stepWeek(direction)

	def weekChanged(self, index):
		LOG.debug('weekChanged')
		app = qshot.get_app(self)
		app.message_from_child(qcl.constants.WEEK_CHANGED, week=index+1)

	def contextChanged(self, context):
		LOG.nag('contextChanged')
		self._combo.setCurrentIndex(context.week-1)

class WeekCombo(qtw2.Combo):
	def __init__(self, parent):
		super(WeekCombo, self).__init__(parent)
		currentWeek = dt.date.today().isocalendar()[1]
		for i in range2(1, 53):
			dates = h.days_in_week(2022, i) # jaaa jeg veeeeet
			text = '%i (%s - %s)' % (i,
								   dates[0].strftime('%b %d'),
								   dates[1].strftime('%b %d'))
			item = QtGui.QStandardItem(text)
			self.model().appendRow(item)
			if i==currentWeek:
				font = item.font()
				font.setBold(True)
				item.setFont(font)
				item.setForeground(QtGui.QColor('yellow'))
				if not qshot.DEBUGMODE:
					break
		self.view().setMinimumWidth(150)

	def stepWeek(self, direction):
		idx = self.currentIndex()
		self.setCurrentIndex(idx + direction)