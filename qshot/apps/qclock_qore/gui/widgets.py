# -*- coding: utf-8 -*-
# pyright: reportGeneralTypeIssues=false

import datetime as dt
import qshot
from qshot import icons2 as qicons
from qshot.apps.qclock_old.ui import header_ui
from qshot.apps.qclock_old.ui import header2_ui
from qshot.qt import QtGui, QtCore, Qt, qthelpers as qth
from .. import config
from qshot.qsix import unicode

class Header(QtGui.QWidget):
	submitClicked = QtCore.Signal()
	reloadClicked = QtCore.Signal()
	dateChanged = QtCore.Signal(object)
	userChanged = QtCore.Signal(object)

	def __init__(self, parent, user, date):
		super(Header, self).__init__(parent)
		if qshot._SHOW_OLD_QCLOCK_PAGE:
			self.setFixedHeight(88)
			self.ui = header_ui.Ui_Form()
		else:
			self.setFixedHeight(72)
			self.ui = self.ui = header2_ui.Ui_Form()

		if hasattr(self.ui, 'dateEdit'):
			app = qshot.get_app(self) # type: qshot.apps.qclock_qore.app.QClock
			if config.SUBSCRIBE:
				app.subscribe(self, 'date') # old gui only
			else:
				app._app_connect(self)

		self.ui.setupUi(self)
		if not qshot._PY3 and hasattr(self.ui, 'py3warning'):
			self.ui.py3warning.hide()
		self.ui.logoButton.setIcon(qicons.launcher.clock.QIcon)
		self.ui.reloadButton.setIcon(qicons.actions.reload.QIcon)

		self.ui.userCombo.setup(user['login'])
		self.ui.userCombo.userSelectedSignal.connect(self.userChanged)

		if qshot._SHOW_OLD_QCLOCK_PAGE:
			qth.setValue(self.ui.dateEdit, date)
			self.ui.dateEdit.dateChanged.connect(
				lambda x: self.dateChanged.emit(x.toPyDate()))
			self.ui.dateEdit.setMaximumDate(dt.date.today())
			self.ui.datePrevious.clicked.connect(self.ui.dateEdit.stepDown)
			self.ui.dateNext.clicked.connect(self.ui.dateEdit.stepUp)
			self.ui.submitButton.clicked.connect(self.submitClicked)
		self.ui.reloadButton.clicked.connect(self.reloadClicked)

		self.ui.logoButton.clicked.connect(lambda: logoButtonCLicked)

	if config.SUBSCRIBE:
		def propsChanged(self, props):
			print("propsChanged: '%s' (%s)" % (self.objectName(), self))
			self.props = props
			qth.setValue(self.ui.dateEdit, props['date'], blockSignals=True)

	def showEvent(self, e):
		self.ui.widget.setAutoFillBackground(True) # just Qt being silly
		super(Header, self).showEvent(e)





class SummaryWidget(QtGui.QWidget):

	def __init__(self, parent):
		super(SummaryWidget, self).__init__(parent)
		if config.SUBSCRIBE:
			app = qshot.get_app(self) # type: qshot.apps.qclock_qore.app.QClock
			app.subscribe(self, ['tasks', 'activities', 'date'])
		self.ui = self
		self.mainLayout = QtGui.QHBoxLayout(self)

		self.l_date = QtGui.QLabel(self)
		font = QtGui.QFont()
		font.setPointSize(8)
		self.l_date.setFont(font)
		self.l_date.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.mainLayout.addWidget(self.l_date)

		self.mainLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
		                                          QtGui.QSizePolicy.Minimum))

		self.l_total = QtGui.QLabel('')
		font = QtGui.QFont()
		font.setPointSize(13)
		self.l_total.setFont(font)
		self.l_total.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.mainLayout.addWidget(self.l_total)

	if config.SUBSCRIBE:
		def propsChanged(self, props):
			print("propsChanged: '%s' (%s)" % (self.objectName(), self))
			self.refresh(tasks = props['tasks'],
						 tasksSelected = None, #self.taskFrame.page.selectedEntities(),
						 activities = props['activities'],
						 activitiesSelected = None, #self.workFrame.page.selectedEntities(),
						 date = props['date'])

	def refresh(self, tasks, tasksSelected, activities, activitiesSelected, date):
		allRows = tasks +  activities
		if allRows:
			totaTotal = sum([(float(t['hours']) or 0) for t in allRows if t['hours']])
			if totaTotal < 8:
				color = ''
			elif totaTotal < 12:
				color = '<font color=orange>'
			else:
				color = '<font color=red>'
			self.ui.l_total.setText('Total: %s%.1f hrs' % (color, totaTotal))
		else:
			self.ui.l_total.setText('')
		self.l_date.setText(date.strftime('%A, %b %d'))


class ContextLabel(QtGui.QLabel):
	def __init__(self, parent, app):
		super(ContextLabel, self).__init__(parent)
		self.app = app._app_connect(self)
		self.setStyleSheet('color:grey')

	def contextChanged(self, context):
		self.setText(u'  Context: ' + unicode(context))
"""
class DateSelect(QtGui.QWidget):
	def __init__(self, parent):
		super(DateSelect, self)

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setSpacing(0)
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.datePrevious = QtGui.QPushButton(self.widget)
		self.datePrevious.setMaximumSize(QtCore.QSize(20, 25))
		self.datePrevious.setFocusPolicy(QtCore.Qt.NoFocus)
		self.datePrevious.setStyleSheet(_fromUtf8("QToolTip {color: black; background-color: rgb(255,255,225)}"))
		self.datePrevious.setFlat(True)
		self.datePrevious.setObjectName(_fromUtf8("datePrevious"))
		self.horizontalLayout_4.addWidget(self.datePrevious)

		self.dateNext = QtGui.QPushButton(self.widget)
		self.dateNext.setMaximumSize(QtCore.QSize(20, 25))
		self.dateNext.setFocusPolicy(QtCore.Qt.NoFocus)
		self.dateNext.setStyleSheet(_fromUtf8("QToolTip {color: black; background-color: rgb(255,255,225)}"))
		self.dateNext.setFlat(True)
		self.dateNext.setObjectName(_fromUtf8("dateNext"))
		self.horizontalLayout_4.addWidget(self.dateNext)
		self.horizontalLayout_2.addLayout(self.horizontalLayout_4)

		self.dateEdit = QtGui.QDateEdit(self.widget)
		self.dateEdit.setFocusPolicy(QtCore.Qt.NoFocus)
		self.dateEdit.setStyleSheet(_fromUtf8("QToolTip {color: black; background-color: rgb(255,255,225)}"))
		self.dateEdit.setCurrentSection(QtGui.QDateTimeEdit.DaySection)
		self.dateEdit.setCalendarPopup(True)
		self.dateEdit.setObjectName(_fromUtf8("dateEdit"))
		self.horizontalLayout_2.addWidget(self.dateEdit)
"""