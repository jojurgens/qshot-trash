
if __name__ == '__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import os, sys, imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()

from qshot.qsix import reload


import calendar
import datetime as dt
from fnmatch import fnmatch

import qshot
from qshot.api import Keywords as kw
import qshot.qt.all as qt
from qshot.qt import Qt
from qshot.qt import qthelpers as qth
from qshot.qt import qtwidgets2 as qtw
from qshot import icons2 as qicons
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

_LOCALE = qt.QLocale(qt.QLocale.English, qt.QLocale.UnitedStates)

PISSPUNK= True
class BoxState(qshot.sdict):

	dateRanges = (
		 "Today",
		 "Yesterday",
		 "Last 2 Days",
		 "Last 3 Days",
		 "This Week",
		 "Last Week",
		 "Last 2 Weeks",
		 "Last 3 Weeks",
		 "This Month",
		 "Last Month",
		 "Last 2 Months",
		 "Last 3 Months",
		 "This Year"
	)
	#defaults = {
	#	'day': None, 'week': None, 'what': 'this_week', 'month': None,
	#	'enabled': True, 'end_date': None, 'start_date': None, 'filter_column': 'date',
	#	'date_range_text': '', 'end_date_enable': False
	#}

	def __init__(
		    self,
			what = '',
		    #before_after = 'On/After',
		    #date_range_text = '',
		    enabled = False,
		    filter_column = 'date',
		    start_date = None, # type: dt.date | None
		    end_date = None, # type: dt.date | None
		    end_date_enable = True,
			today = None, # type: dt.date | None
			num_days = 0,
		    **swallow
		):
		self.what = what

		# gui specific:
		self.what = ''
		self.num_days = num_days
		self.enabled = enabled
		self.filter_column = 'date'
		self.end_date_enable = end_date_enable

		reload(sbh)
		self.daterange = sbh.DateRange(start_date, end_date, today)

		if what in (
			'today', 'yesterday', 'tomorrow',
			'this_year', 'this_week', 'last_week',
			'this_month', 'last_month'
			) or any([
				fnmatch(what, x) for x in ('last_*_days', 'last_*_weeks', 'last_*_months')
			]):
			self.set_daterange(what)

	def __repr__(self):
		return (
			'\n   '.join([
		        '<BoxState ',
		        '           what: {what}',
		        'date_range_text: {daterange[date_range_text]}',
		        '     start_date: {daterange[start_date]}',
		        '       end_date: {daterange[end_date]}',
		        '          month: {daterange[month]}',
		        '           week: {daterange[week]}',
		        '            day: {daterange[day]}',
		        '       num_days: {num_days}',
		        'end_date_enable: {end_date_enable}',
		        '        enabled: {enabled}',
		    ]) + '\n    at {address}>'
		).format(address=hex(id(self)), **self.__dict__)

	def set_num_days(self, value):
		# type: (int) -> None
		self.num_days = value
		if value:
			self.set_daterange('last_%i_days' % value)

	def set_daterange(self, what, today=None):
		what = what.lower().replace(' ', '_')
		self.what = what
		return self.daterange.get(what.lower().replace(' ', '_'))

	def get_daterange(self, what):
		self.what = what
		return self.daterange.get(what)

	def get_conditions(self):
		#if 'filter_column' not in args:
		#	args['filter_column'] = self._filterColumn
		dateRange = self.daterange

		if not self.end_date_enable:
			return {
			    'conditions': [
					[self.filter_column, 'larger_or_equal', dateRange.start_date]
				],
				'hello': 'di30i30i',
			    'operator': 'all'
			}
		else:
			if dateRange.start_date == dateRange.end_date:
				clauses = [[self.filter_column, 'is', dateRange.start_date]]
			else:
				clauses = [
				    [self.filter_column, 'larger_or_equal', dateRange.start_date],
					[self.filter_column, 'smaller_or_equal', dateRange.end_date]
				]
			return {
			    'conditions': clauses,
				'hello': 'di30i30iqw23',
			    'operator': 'all'
			}

	def values(self):
		daterange = self.daterange
		return  {
			'day':                         daterange.day,
			'week':                       daterange.week,
			'what':                            self.what,
			'month':                     daterange.month,
			'enabled':                      self.enabled,
			'end_date':               daterange.end_date,
			'start_date':           daterange.start_date,
			'filter_column':          self.filter_column,
			'date_range_text': daterange.date_range_text,
			'end_date_enable':      self.end_date_enable,
		}



class DateFilterBox(sidebar_box2.Box2):
	_ui_file = ui

	signal_box_is_dirty = qt.Signal(bool)
	signal_box_changed_2015 = qt.Signal()
	_filterWidgets = [
		'enableFilters',
		'before_after',
		'filter_column',
		'start_date',
		'end_date',
		'end_date_enable',
	]
	_filterColumn = ''

	_log = loggers.getLogger('qshot.gui.SIDEBAR.taskbox.DateBox')

	def __init__(self, *args, **kwargs):
		self.guiState = BoxState(**kwargs.get('appPrefsPassToBox', {}))
		self._previousState = ''
		self.calendarsDialog = None # type: qt.QWidget | None
		super(DateFilterBox, self).__init__(*args, **kwargs)

	def buildBox(self):
		self._log.debug('')
		self.gui = self.ui = self._ui_file.Ui_Form()
		self.ui.setupUi(self)

		self.mainLayout = qt.QHBoxLayout(self)
		self.setLayout(self.mainLayout)
		self._populateDateCombos()

		if not self._appPrefsPassToBox:
			self.setDateRange('This Month')

		self._connectSignals()
		self.toggleDebugWidgets(False)

		for name, widget in self.ui.__dict__.items():
			if 'separator' in name.lower():
				widget.setPalette(separatorPalette(30))

		self.ui.w_month._enableWheelEvent = True
		self.ui.w_week._enableWheelEvent = True
		self.ui.w_day._enableWheelEvent = True

		_fixCalendar(self.gui.calendarStart)
		_fixCalendar(self.gui.calendarEnd)
		self.ui.w_start_date.setLocale(_LOCALE)
		self.ui.w_end_date.setLocale(_LOCALE)
		if hasattr(self.ui, 'w_before_after'):
			self.ui.w_before_after.hide()
		self.ui.w_end_date_enable.hide()

		for w in (
			self.ui.w_num_days, self.ui.w_dateRange,
			self.ui.w_month, self.ui.w_week, self.ui.w_day
			):
			w.ENABLE_SCROLLWHEEL_VALUECHANGE = True

	def _connectSignals(self):
		ui = self.ui

		# gui specific (not part of DateRange class)
		ui.enableFilters.clicked.connect(lambda x: self._enableFiltersClicked(x))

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

		ui.w_month.currentIndexChanged.connect(
			lambda x: self.stepRange('month:' + ui.w_month.currentText())
		)
		ui.w_week.currentIndexChanged.connect(
			lambda x: self.stepRange('week:' + ui.w_week.currentText())
		)
		ui.w_day.currentIndexChanged.connect(
			lambda x: self.stepRange('day:' + ui.w_day.currentText())
		)

		# ..............................................................................

		ui.w_num_days.valueChanged.connect(self.setNumDays)
		ui.showCalendarsButton.clicked.connect(self.toggleCalendarsDialog)

##		ui.showCalendars.clicked.connect(self._resizeHack)
		# Date widgets that emit specific dates:
		ui.w_start_date.dateChanged.connect(
			lambda *x: self.setDateRange(
				'start_date:%s' % ui.w_start_date.date().toPyDate().strftime('%Y-%m-%d')
			))
		ui.w_end_date.dateChanged.connect(
			lambda *x: self.setDateRange(
				'end_date:%s' % ui.w_end_date.date().toPyDate().strftime('%Y-%m-%d')
			))

		self._connectCalendarSignals(ui.calendarStart, ui.calendarEnd)
		self.ui.lastDaysCheckBox.clicked.connect(
			lambda: self.setNumDays(0, True, False)
		)

	def _connectCalendarSignals(self, startCal, endCal):
		# Add signals to QCalendarWidgets
		startCal.clicked.connect(
			lambda *x: self.setDateRange(
				'start_date:%s' % startCal.selectedDate().toPyDate().strftime('%Y-%m-%d')
			))
		endCal.clicked.connect(
			lambda *x: self.setDateRange(
				'end_date:%s' % endCal.selectedDate().toPyDate().strftime('%Y-%m-%d')
			))

		startCal.currentPageChanged.connect(
			lambda year, month: self.setDateRange(
				'start_date:%s' % dt.datetime(year, month, 1).strftime('%Y-%m-%d')
			)
		)
		endCal.currentPageChanged.connect(
			lambda year, month: self.setDateRange(
				'end_date:%s' % dt.datetime(
					year, month, calendar.monthrange(year, month)[1]
				).strftime('%Y-%m-%d')
			))

	def _populateDateCombos(self):
		#self.gui.w_dateRange.clear()
		#for item in BoxState._dateRanges:
		#	self.gui.w_dateRange.addItem(item)

		self.gui.w_week.clear()
		self.gui.w_week.addItem('')
		for i in range(1, 53):
			self.gui.w_week.addItem(str(i))

		self.gui.w_day.clear()
		self.gui.w_day.addItem('')
		for i in range(1, 32):
			self.gui.w_day.addItem(str(i))

	def setNumDays(self, value, setValue=False, refreshGui=True):
		if setValue:
			qth.setValue(self.ui.w_num_days, value, blockSignals=True)

		self.ui.lastDaysCheckBox.setChecked(value>0)
		# self.ui.lastDaysCheckBox.setVisible(value>0) maybe not need this
		self.ui.l_num_days1.setEnabled(value>0)
		self.ui.l_num_days2.setEnabled(value>0)
		self.ui.w_num_days.setStyleSheet(
			'' if value else 'background-color: yellow'
		)

		self.guiState.set_num_days(value)

		if refreshGui:
			self.appPrefs_boxApplyState(blockSignals=False, prefs=self.guiState)
			self._enableFiltersClicked(True)

	def setDateRange(self, what):
		self.setNumDays(0, True, False)

		if isinstance(what, int):
			what = self.gui.w_dateRange.itemText(what)

		if what=='':
			return

		self.guiState.set_daterange(what)
		self.appPrefs_boxApplyState(blockSignals=False, prefs=self.guiState)
		self._enableFiltersClicked(True)

	def stepRange(self, what):
		self.setNumDays(0, True, False)
		self.guiState.get_daterange(what)
		self.appPrefs_boxApplyState(blockSignals=False, prefs=self.guiState)
		self._enableFiltersClicked(True)

	def getGuiValues(self):
		"""This method is called when saving preferences. In most of sidebar boxes
		implementations, this method will collect values directly from the gui, but
		in this case we'll return a dict of the main settings in BoxState instead.
		"""
		return self.guiState.values()

	def getCondition(self, caller='?'):
		self._log.nag('dateBox_get_filters - caller:%s' % caller)
		if not self.isActive():
			return {}
		return self.guiState.get_conditions()

	def hasFilters(self):
		return self.gui.enableFilters.isChecked()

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
			if isinstance(w, qt.QWidget) and w.isEnabled():
				if state:
					w.setStyleSheet('')
				else:
					w.setStyleSheet('color: rgb(150,150,150)')

	def setInactive(self, state, force=False):
		"""
		Called from SideBar when user clicks Clear Filters, but disabling this
		automatically may initiate loading of tens of thousands of items, so we'll
		just ignore it
		"""
		# FixMe: Should check upstairs if other filters are active
		pass

	def clearSelection(self, blockSignals=True):
		self.gui.enableFilters.blockSignals(blockSignals)
		self.gui.enableFilters.setChecked(False)
		self.gui.enableFilters.blockSignals(False)
		if not blockSignals:
			self._emitSignal(force=True)
		self.setInactive(True)

	def isActive(self):
		return self.gui.enableFilters.isChecked()

	def _enableFiltersClicked(self, onOff):
		self.guiState.enabled = onOff
		self.setActive(onOff)
		self._emitSignal(caller='enableFiltersClicked', force=True)
		self._debugStuff()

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
		if str(state.daterange) != self._previousState:
			print(state)
			self._previousState = str(state)

		block = True

		# Set `Enabled` checkbox, and enable resto of widget if true
		qth.setValue(ui.enableFilters, state.enabled, block)
		self.setActive(state.enabled)

		# Set `End Date enabled` checkbox, and enable end date widget if true
		##qth.setValue(ui.w_end_date_enable, state.daterange.end_date_enable, block)
		##ui.w_end_date.setEnabled(state.daterange.end_date_enable)

		# Set text in `Date Range` combo if matching range found (Today, Last Week, etc), or clear it
		qth.setComboValue(ui.w_dateRange, state.daterange.date_range_text, block, True)

		if hasattr(ui, 'w_filter_column'):
			# The `Filter Column` combo decides what database column to filter on. NOt used in all edntity types
			qth.setComboValue(
				ui.w_filter_column, state.filter_column, block, True
			)

		# Set start and end dates in QDateTimeEdit widgets
		qth.setValue(ui.w_start_date, state.daterange.start_date, block) # set start and date
		qth.setValue(ui.w_end_date,   state.daterange.end_date,   block)

		# Set or clear month/week/day combos
		qth.setValue(ui.w_month, state.daterange.month, block)
		qth.setValue(ui.w_week,  state.daterange.week,  block)
		qth.setValue(ui.w_day,   state.daterange.day,   block)

		self._debugStuff(state)

		# Set dates on the big calendar widgets if they're around
		if hasattr(self.ui, 'calendarStart'):
			calendarStart = self.ui.calendarStart # type: QtGui.QCalendarWidget
			calendarEnd   = self.ui.calendarEnd # type: QtGui.QCalendarWidget
			calendarStart.blockSignals(True)
			calendarStart.setSelectedDate(getQDate(state.daterange.start_date))
			calendarStart.blockSignals(False)

			calendarEnd.blockSignals(True)
			calendarEnd.setSelectedDate(getQDate(state.daterange.end_date))
			calendarEnd.blockSignals(False)

		if self.calendarsDialog:
			calendarStart = self.calendarsDialog.calendarStart # type: QtGui.QCalendarWidget
			calendarEnd   = self.calendarsDialog.calendarEnd # type: QtGui.QCalendarWidget
			calendarStart.blockSignals(True)
			calendarStart.setSelectedDate(getQDate(state.daterange.start_date))
			calendarStart.blockSignals(False)

			calendarEnd.blockSignals(True)
			calendarEnd.setSelectedDate(getQDate(state.daterange.end_date))
			calendarEnd.blockSignals(False)

	def _debugStuff(self, state=None):
		if hasattr(self.gui, 'debugBoooBoo'):
			state = self._previousState.replace('\t', '').split('\n')
			self.gui.debugBoooBoo.setPlainText('\n'.join(state[1:-1]))

	def	toggleDebugWidgets(self, visible):
		if visible:
			self.ui.debugWidget.show()
		else:
			self.ui.debugWidget.hide()

	def toggleCalendarsDialog(self):
		if not self.calendarsDialog:
			self.calendarsDialog = CalendarDialog(self)
			pos = self.mapToGlobal(self.ui.showCalendarsButton.pos())
			self.calendarsDialog.move(pos.x()+200, pos.y())
			self._connectCalendarSignals(
				self.calendarsDialog.calendarStart,
				self.calendarsDialog.calendarEnd
			)
		if self.calendarsDialog.isVisible():
			self.calendarsDialog.hide()
			self.ui.showCalendarsButton.setText('Show Calendars Window')
		else:
			self.calendarsDialog.show()
			self.ui.showCalendarsButton.setText('Hide Calendars Window')



def getQDate(date):
	return qt.QDate(date.year, date.month, date.day)

def _fixCalendar(widget):
	widget.setFirstDayOfWeek(Qt.Monday)  # Set Monday as the first day of the week if needed
	widget.setVerticalHeaderFormat(qt.QCalendarWidget.NoVerticalHeader)
	widget.setLocale(_LOCALE)
	widget.hide()

	calendarView = None
	for i in widget.children():
		if isinstance(i, qt.QTableView):
			calendarView = i
			hh = calendarView.horizontalHeader()
			#vh = calendarView.verticalHeader()
			font = calendarView.font()
			font.setPointSize(6)
			calendarView.setFont(font)

			hh.setMinimumSectionSize(0)
			#vh.setMinimumSectionSize(0)

class CalendarDialog(qt.QDialog):
	def __init__(self, parent):
		super(CalendarDialog, self).__init__(parent)
		self.setWindowTitle('Happy Calendar Box')
		self.setWindowIcon(qicons.launcher.calendar.QIcon)

		with qtw.VBoxLayout(self) as self.mainLayout:
			with qtw.VBoxLayout() as self.vbox:
				qtw.Label(
					'Start Date', self,
					styleSheet='font-weight: bold; font-size: 11px'
				)
				self.calendarStart = qt.QCalendarWidget(self)
				self.calendarStart.setFirstDayOfWeek(Qt.Monday)
				self.calendarStart.setLocale(_LOCALE)
				self.calendarStart.setGridVisible(True)
				self.calendarStart.clicked.connect(lambda *x: self._clicked('start'))
				self.calendarStart.currentPageChanged.connect(lambda *x: self._currentPageChanged('start'))
				self.vbox.addWidget(self.calendarStart)
			with qtw.VBoxLayout() as self.vbox:
				qtw.Label(
					'End Date', self,
					styleSheet='font-weight: bold; font-size: 12px'
				)
				self.calendarEnd = qt.QCalendarWidget(self)
				self.calendarEnd.setFirstDayOfWeek(Qt.Monday)
				self.calendarEnd.setLocale(_LOCALE)
				self.calendarEnd.setGridVisible(True)
				self.calendarEnd.clicked.connect(lambda *x: self._clicked('start'))
				self.calendarEnd.currentPageChanged.connect(lambda *x: self._currentPageChanged('start'))
				self.vbox.addWidget(self.calendarEnd)

		for calendar in (self.calendarStart, self.calendarEnd):
			calendar.setFirstDayOfWeek(Qt.Monday)
			calendar.setLocale(_LOCALE)
			calendar.setGridVisible(True)

			calendarView = None
			for i in calendar.children():
				if isinstance(i, qt.QTableView):
					calendarView = i
					hh = calendarView.horizontalHeader()
					#vh = calendarView.verticalHeader()
					font = calendarView.font()
					font.setPointSize(6)
					calendarView.setFont(font)
					hh.setMinimumSectionSize(0)

	def closeEvent(self, e):
		self.hide()
		e.ignore()

	def _clicked(self, *args):
		print('clicked')
	def _currentPageChanged(self, *args):
		print('currentPageChanged')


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
	from qshot.qt import set_windows_app_id
	from qshot.lib.qdebug.widgets import make_debug_hotkeys
	from qshot.qt.style import applyStyle
	qapp = qt.QApplication([])
	applyStyle()
	w = DateFilterBox(None, 'MaBox', {})
	w.resize(300, 283)
	make_debug_hotkeys(w)
	set_windows_app_id('sklkjdksjdkjskdj')
	w.show()
	qapp.exec_()
