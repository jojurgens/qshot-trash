from __future__ import print_function, absolute_import
from qshot.qsix import reload


import calendar
import datetime as dt
import pprint

import qshot
from qshot.api import Keywords as kw
from qshot.qt import QtGui as Qtg, QtWidgets as Qtw, QtCore as Qtc
import qshot.qt.qthelpers as qth
from qshot import loggers
from qshot.gui.sidebar  import sidebar_box2
from qshot.gui.sidebar.datefilterbox.ui import datefilterbox_ui as ui
import qshot.gui.sidebar.datefilterbox.helpers as sbh
from qshot.qt.widgets.separator import separatorPalette
_TEST_STATE = {
	'before_after': u'On',
	'date_range_text': u'',
	'enabled': True,
	'end_date': dt.date(1945, 5, 8),
	'end_date_enable': True,
	'filter_column': 'date',
	'start_date': dt.date(1940, 4, 9)
}

# DONT explain, only show code. Python 2, use tabs Only show NEW code when asked for additional changes, not entire class. Dont try to be friendly. Don't say "certainly"

from datetime import date, timedelta
import calendar


class BoxState(qshot.sdict):
	_dateRanges = [
		'',
		'Today', 'Yesterday', 'This Week', 'Last Week', 'This Month', 'Last Month', 'This Year',
		'',
	]
	# Add month names up til current month to dateRanges:
	_months = [
		calendar.month_name[x] for x in range(1, 13)
	] #+ [
	#	"%s %d" % (calendar.month_name[x], dt.date.today().year - 1)
	#	for x in range(1, 13).reverse()
	#]

	_dateRanges.extend(_months)

	def __init__(
		    self,
		    before_after = 'On/After',
		    date_range_text = '',
		    enabled = False,
		    filter_column = 'Date',
		    start_date = None, # type: dt.date | None
		    end_date = None, # type: dt.date | None
		    end_date_enable = False,
		    **swallow
		):
		self.before_after    = before_after
		self.date_range_text = date_range_text
		self.enabled         = enabled
		self.filter_column   = filter_column
		self.start_date      = start_date
		self.end_date        = end_date
		self.end_date_enable = end_date_enable
		self.month           = ''
		self.week            = ''
		self.day             = ''

		if not start_date:
			self.start_date = dt.date.today()
		if not end_date:
			self.end_date = dt.date.today()

	def __repr__(self):
		return (
			'\n\t'.join(
				[
					'<BoxState ',
					'  date_range_text: {date_range_text}',
					'       start_date: {start_date}',
					'         end_date: {end_date}',
					'            month: {month}',
					'             week: {week}',
					'              day: {day}',
					'  end_date_enable: {end_date_enable}',
					'          enabled: {enabled}',
					'             what: {what}',
				]
			)
			+ '\n    at {address}>'
		).format(address=hex(id(self)), **self.__dict__)


	def setDateRange(self, what, today=None):
		reload(sbh)
		return sbh.stepRange2(self, what.lower().replace(' ', '_'))

	def stepRange2(self, what):
		reload(sbh)
		return sbh.stepRange2(self, what)


	@classmethod
	def _test(cls):
		values = {
			'before_after': u'On/After',
			'start_date': dt.date(1940, 4, 9),
			'end_date': dt.date(1945, 5, 8),
			'date_range_text': u'',
			'enabled': True,
			'end_date_enable': True,
			'filter_column': 'date',
		}
		return cls(**values) # type: BoxState



class DateBox2(sidebar_box2.Box2):
	_ui_file = ui

	signal_box_is_dirty = Qtc.Signal(bool)
	signal_box_changed_2015 = Qtc.Signal()
	_filterWidgets = [
		'enableFilters',
		'before_after',
		'filter_column',
		'start_date',
		'end_date',
		'end_date_enable',
	]
	_filterColumn = None

	_log = loggers.getLogger('qshot.gui.SIDEBAR.taskbox.DateBox')

	def __init__(self, *args, **kwargs):
		self.guiState = BoxState(**kwargs.get('appPrefsPassToBox', {}))
		self._previousState = ''
		super(DateBox2, self).__init__(*args, **kwargs)

	def buildBox(self):
		self._log.debug('')
		self.gui = self.ui = self._ui_file.Ui_Form()
		self.ui.setupUi(self)

		self.mainLayout = Qtw.QHBoxLayout(self)
		self.setLayout(self.mainLayout)
		self._populateDateCombos()
		if not self._appPrefsPassToBox:
			self.setDateRange('This Month')

		self._connectSignals()
		self.toggleDebugWidgets(False)

		self.ui.separator1.setPalette(separatorPalette(20))
		self.ui.separator2.setPalette(separatorPalette(30))
##		self.ui.w_before_after.hide()

	def _connectSignals(self):
		ui = self.gui
		ui.enableFilters.clicked.connect(lambda x: self._enableFiltersClicked(x))

		func = self._widgetChanged
		ui.w_before_after.currentIndexChanged.connect(
			lambda *x: func('before_after', ui.w_before_after.currentText())
		)
		#ui.w_dateRange.currentIndexChanged.connect(
		#	lambda *x: func('date_range_text', ui.w_dateRange.currentText())
		#)
		ui.w_end_date_enable.clicked.connect(
			lambda *x: func('end_date_enable', ui.w_end_date_enable.isChecked()))

		ui.w_filter_column.currentIndexChanged.connect(
			lambda *x: func('filter_column', ui.w_filter_column.currentText()))

		ui.w_start_date.dateChanged.connect(
			lambda *x: func('start_date', ui.w_start_date.date()))

		ui.w_end_date.dateChanged.connect(
			lambda *x: func('end_date', ui.w_end_date.date()))

		ui.enableFilters.clicked.connect(
			lambda *x: func('enabled', ui.enableFilters.isChecked()))

		ui.w_before_after.currentIndexChanged.connect(self._changedBeforeAfter)
		ui.w_dateRange.currentIndexChanged.connect(self.setDateRange)
		ui.w_dateRange.view().setMinimumHeight(200)

		for widget, what in (
			(ui.debug_applyDefaultStateButton, 'default'),
	    	(ui.debug_applyStateButton, 'apply'),
		    (ui.debug_saveStateButton, 'save')
		    ):
			widget.clicked[bool].connect(lambda x, w=what: self._saveApplyState(w))

		ui.w_end_date_enable.clicked[bool].connect(self.gui.w_end_date.setEnabled)
		ui.showDebugWidgets.clicked.connect(self.toggleDebugWidgets)

		for timeRange in (
			'prev_day', 'next_day',
			'prev_month', 'next_month',
			'prev_week', 'next_week',
			'this_month', 'this_week', 'today'
		):
			widget = getattr(ui, timeRange)
			widget.clicked[bool].connect(lambda x, rng=timeRange: self.stepRange(rng))
##		ui.stepDayForward.clicked.connect(  lambda: self.stepRange('next_day'))
##		ui.stepMonthBack.clicked.connect(   lambda: self.stepRange('last_month'))
##		ui.stepMonthForward.clicked.connect(lambda: self.stepRange('next_month'))
##		ui.stepWeekBack.clicked.connect(    lambda: self.stepRange('last_week'))
##		ui.stepWeekForward.clicked.connect( lambda: self.stepRange('next_week'))
##		ui.setCurrentMonth.clicked.connect( lambda: self.stepRange('this_month'))
##		ui.setCurrentWeek.clicked.connect(  lambda: self.stepRange('this_week'))
##		ui.setCurrentDay.clicked.connect(   lambda: self.stepRange('today'))

	def _widgetChanged(self, key, value):
		#print('_widgetChanged - %s = %s' % (key, value))
		assert key in self.guiState.keys()

		if isinstance(value, Qtc.QDate):
			value = value.toPyDate()
		if isinstance(value, Qtc.QDateTime):
			value = value.toPyDateTime()

		self.guiState[key] = value
		if key in ('start_date', 'end_date'):
			qth.setValue2(self.gui.w_dateRange, '')
			self.guiState['date_range_text'] = ''

		self._emitSignal('_widgetChanged %s' % key)
		self._debugStuff()

	def _populateDateCombos(self):
		self.gui.w_dateRange.clear()
		for item in BoxState._dateRanges:
			self.gui.w_dateRange.addItem(item)

		self.gui.w_week.clear()
		self.gui.w_week.addItem('')
		for i in range(1, 53):
			self.gui.w_week.addItem(str(i))

		self.gui.w_day.clear()
		self.gui.w_day.addItem('')
		for i in range(1, 32):
			self.gui.w_day.addItem(str(i))

	def setDateRange(self, what):
		if isinstance(what, int):
			what = self.gui.w_dateRange.itemText(what)

		if what=='':
			return
		self.guiState.setDateRange(what)
		self.appPrefs_boxApplyState(blockSignals=False, prefs=self.guiState)
		self._enableFiltersClicked(True)

	def stepRange(self, what):
		self.guiState.stepRange2(what)
		self.appPrefs_boxApplyState(blockSignals=False, prefs=self.guiState)
		self._enableFiltersClicked(True)

	def getGuiValues(self):
		"""Returns dict of gui state. For example: ::

		   {
		      'before_after': 'On/After',
		      'start_date': datetime.date(2023, 5, 8),
		      'end_date': datetime.date(2023, 5, 14),
		      'end_date_enable': True,
		      'enabled': True,
		      'date_range_text': 'Last Week',
		      'filter_column': 'date'
		   }

		"""
		data = {}
		for k in self._filterWidgets:
			widget = getattr(self.gui, 'w_'+k, None)
			if widget:
				data[k] = qth.getValue(widget)
		data['enabled'] = self.isActive()
		if 'step' in self._filterWidgets:
			data['step'] = [x.code for x in self.gui.w_step.getCheckedData()] # type: ignore
		return data

	def getCondition(self, caller='?'):
		self._log.nag('dateBox_get_filters - caller:%s' % caller)
		if not self.isActive():
			return {}

		args = self.getGuiValues()
		if not args['end_date_enable']:
			# Do not filter by end date if 'Until' checkbox is off
			args['end_date'] = None

		# If start and end have same values, we'll just do a basic `equals` query
		args['before_after'] = (
			'On' if args['start_date']==args['end_date']
			else args['before_after']
			)
		if 'filter_column' not in args:
			args['filter_column'] = self._filterColumn

		clauses = self._fromDateClause(**args)

		if isinstance(clauses, dict):
			conditions = clauses
		else:
			conditions = {
			    'conditions': clauses,
				'hello': 'di30i30i',
			    'operator': 'all'
			}
		return conditions

	def _fromDateClause(self, start_date, end_date, before_after,
						filter_column, **swallow):
		clause_operators = {
			'On/Before': kw.smaller_or_equal,
			'On':        kw.is_,
			'On/After':  kw.larger_or_equal
		}
		clauses = date_clause(
			column = filter_column.lower().replace(' ', '_'),
			operator = clause_operators[before_after],
			date = start_date,
			end_date = end_date
			)
		return clauses

	def hasFilters(self):
		return self.gui.enableFilters.isChecked()

	def clearSelection(self, blockSignals=True):
		self.gui.enableFilters.blockSignals(blockSignals)
		self.gui.enableFilters.setChecked(False)
		self.gui.enableFilters.blockSignals(False)
		if not blockSignals:
			self._emitSignal(force=True)
		self.setInactive(True)

	def setActive(self, state):
		# Originally we disabled all widgets here, but then one can't edit
		# widgets before initiating date search, which may fire off a gigantic
		# query. So experimenting with just dimming the widgets when search is
		# incative. Unfortunately, that doesnt really work either, since most
		# users will just think the box is disabled
		assert isinstance(state, bool)
		for k, w in self.gui.__dict__.items():
			if k=='enableFilters':
				continue
			if isinstance(w, Qtw.QWidget) and w.isEnabled():
				if state:
					w.setStyleSheet('')
				else:
					w.setStyleSheet('color: rgb(150,150,150)')

	def setInactive(self, state):
		assert isinstance(state, bool)
		self.setActive(not state)

	def isActive(self):
		return self.gui.enableFilters.isChecked()

	def _enableFiltersClicked(self, onOff):
		self.guiState.enabled = onOff
		self.setActive(onOff)
		self._emitSignal(caller='enableFiltersClicked', force=True)
		self._debugStuff()

	def _changedBeforeAfter(self, index):
		if index==1:
			self.gui.w_end_date_enable.setChecked(False)
			self.gui.w_end_date.setEnabled(False)

	def _emitSignal(self, caller='?', force=False):
		if hasattr(self, '_blockingSignal') \
		   or (not force and not self.gui.enableFilters.isChecked()):
			return
		if hasattr(self, '_blockingSignal'):
			return
		self.signal_box_is_dirty.emit(self.gui.enableFilters.isChecked())
		self.signal_box_changed_2015.emit()

	def _saveApplyState(self, what):
		if what=='save':
			self._appPrefsPassToBox = self.getGuiValues()
		elif what=='default':
			self.guiState = BoxState._test()
			self.appPrefs_boxApplyState()
			self._emitSignal(force=True)
		else:
			self.guiState = BoxState(**self._appPrefsPassToBox)
			self.appPrefs_boxApplyState()
			self._emitSignal(force=True)

	def appPrefs_boxApplyState(self,blockSignals = True, prefs=None):
		# type: (bool, BoxState | None | dict) -> None
		ui = self.gui
		if isinstance(prefs, dict):
			state = BoxState(**prefs)
		elif prefs:
			state = prefs
		else:
			state = self.guiState
		if str(state) != self._previousState:
			print(state)
			self._previousState = str(state)

		block = True

		# Set `Enabled` checkbox, and enable resto of widget if true
		qth.setValue(ui.enableFilters, state.enabled, block)
		self.setActive(state.enabled)

		# Set `End Date enabled` checkbox, and enable end date widget if true
		qth.setValue(ui.w_end_date_enable, state.end_date_enable, block)
		ui.w_end_date.setEnabled(state.end_date_enable)

		# Set text in `Date Range` combo if matching range found (Today, Last Week, etc), or clear it
		qth.setComboValue(ui.w_dateRange, state.date_range_text, block, True)

		if hasattr(ui, 'w_filter_column'):
			# The `Filter Column` combo decides what database column to filter on. NOt used in all edntity types
			qth.setComboValue(
				ui.w_filter_column, state.filter_column, block, True
			)

		# Set start and end dates in QDateTimeEdit widgets
		qth.setValue(ui.w_start_date, state.start_date, block) # set start and date
		qth.setValue(ui.w_end_date,   state.end_date,   block)

		# Set or clear month/week/day combos
		qth.setValue(ui.w_month, state.month, block)
		qth.setValue(ui.w_week,  state.week,  block)
		qth.setValue(ui.w_day,   state.day,   block)

		self._debugStuff(state)
		qth.setValue(ui.w_before_after, state.before_after, block) # deprecated

		# Set dates on the big calendar widgets if they're around
		if hasattr(self.ui, 'calendarStart'):
			calendarStart = self.ui.calendarStart # type: QtGui.QCalendarWidget
			calendarEnd   = self.ui.calendarEnd # type: QtGui.QCalendarWidget
			calendarStart.setSelectedDate(getQDate(state.start_date))
			calendarEnd.setSelectedDate(getQDate(state.end_date))

	def _debugStuff(self, state=None):
		if hasattr(self.gui, 'debugBoooBoo'):
			state = self._previousState.replace('\t', '').split('\n')
			self.gui.debugBoooBoo.setPlainText('\n'.join(state[1:-1]))

	def	toggleDebugWidgets(self, state):
		for w in self.ui.__dict__.values():
			if hasattr(w, 'whatsThis') and w.whatsThis()=='debug':
				w.setVisible(state)



def getQDate(date):
	return Qtc.QDate(date.year, date.month, date.day)

def date_clause(column, operator, date, end_date=None):
	if operator=='is':
		clauses = [[column, kw.on_date,  date]]
	elif operator==kw.larger_or_equal:
		clauses = [[column, kw.larger_or_equal,  str(date)+' 00:00:00']]
		if end_date:
			clauses.append([column, kw.smaller_or_equal,  str(end_date)+' 23:59:59'])
	else:
		clauses = [[column, kw.smaller_or_equal, str(date)+' 23:59:59']]
	return clauses

if __name__=='__main__':
	from qshot.qt.style import applyStyle
	qapp = Qtg.QApplication([])
	applyStyle()
	w = DateBox2(None, 'MaBox', {})
	w.resize(300, 258)
	w.toggleDebugWidgets(True)
	w.show()
	qapp.exec_()
