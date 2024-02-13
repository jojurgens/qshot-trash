# Removed Version box Oldest/Newest/Either radioButtons. Not terribly intuitive
# and most likely nobody cares and only want to search for 'newest' in any case.
# Last seen in 027b349377b9da85ad1bf93b217e24250cf784c8

__all__ = [
	'DateBox', 'VersionDateBox', 'SlateDateBox',
	'ShotVersionDateBox',  'GalleryDateBox', 'date_clause'
]

import time
import datetime as dt
import pprint

import qshot
import qshot.api as api
from qshot.api import Keywords as kw
from qshot.qt import QtGui, QtCore
import qshot.qt.qthelpers as qth
from qshot.qt.widgets.separator import Separator
from qshot import loggers
from qshot.gui.sidebar import sidebar_box2
PRINT_CONDITIONS = False
_PREFSLOG = loggers.getLogger('qshot.PREFS.gui_main')
_QSHOT_3 = qshot.__version__.startswith('3')

class DateBox(sidebar_box2.Box2):
	signal_box_is_dirty = QtCore.pyqtSignal(bool)
	signal_box_changed_2015 = QtCore.pyqtSignal()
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
		super(DateBox, self).__init__(*args, **kwargs)

	def buildBox(self):
		self._log.debug('')
		self.gui = self._ui_file.Ui_Form()
		self.gui.setupUi(self)

		self.mainLayout = QtGui.QHBoxLayout()
		self.setLayout(self.mainLayout)
		self.gui.enableFilters.cbClicked.connect(self._enableFiltersClicked)

		self.gui.w_start_date.setDate(QtCore.QDate.currentDate())
		self.gui.w_end_date.setDate(QtCore.QDate.currentDate())

		if hasattr(self.gui, 'b_setToday'):
			self.gui.b_setToday.clicked.connect(lambda: self.setDateRange('today'))
			self.gui.b_setThisWeek.clicked.connect(lambda: self.setDateRange('thisWeek'))
			self.gui.b_setThisMonth.clicked.connect(lambda: self.setDateRange('thisMonth'))

		self._blockingSignal = True
		for k, v in self.gui.__dict__.items():
			if isinstance(v, QtGui.QCheckBox):
				if k!='enableFilters':
					v.cbClicked.connect(lambda: self._emitSignal(caller=k))
			elif isinstance(v, (QtGui.QDateEdit)):
				v.dateChanged.connect(lambda: self._emitSignal(caller=k))
			elif isinstance(v, (QtGui.QComboBox)):
				v.currentIndexChanged.connect(lambda: self._emitSignal(caller=k))

		self.gui.w_before_after.currentIndexChanged.connect(self._changedBeforeAfter)

		if hasattr(self.gui, 'buttonGroup'):
			# Was using buttonTogggled w PySide2, but that won't work with PyQt4. Test this!
			self.gui.buttonGroup.buttonClicked.connect(
			    lambda *x: self._emitSignal(caller='buttonGroup'))

		del self._blockingSignal
		self._buildDebugBar()

	def setDateRange(self, what):
		from qshot.lib.helpers import days_in_week
		today = dt.date.today()
		def qtDate(date):
			return QtCore.QDate(date.year, date.month, date.day)
		if what=='today':
			start = end = qtDate(today)
		elif what=='thisWeek':
			days = days_in_week()
			start = days[0]
			end = today
		elif what=='lastWeek':
			days = days_in_week(offset=-1)
			start = days[0]
			end = days[1]
		elif what=='thisMonth':
			start = dt.date(today.year, today.month, 1)
			end = today
		self.gui.w_start_date.setDate(start)
		self.gui.w_end_date.setDate(end)
		self.gui.w_end_date.setEnabled(True)
		self.gui.w_end_date_enable.setChecked(True)
		self.gui.enableFilters.setChecked(True)
		self._enableFiltersClicked(True)

	def getGuiValues(self):
		data = {}
		for k in self._filterWidgets:
			widget = getattr(self.gui, 'w_'+k, None)
			if widget:
				data[k] = qth.getValue(widget)
		data['enabled'] = self.isActive()
		if 'step' in self._filterWidgets:
			data['step'] = [x.code for x in self.gui.w_step.getCheckedData()]
		data['filter_column'] = self._filterColumn
		return data

	def getCondition(self, caller='?'):
		self._log.nag('dateBox_get_filters - caller:%s' % caller)
		if not self.isActive():
			return {}

		args = self.getGuiValues()
		if not args['end_date_enable']: # Do not filter by end date if 'Until' checkbox is off
			args['end_date'] = None

		# If start and end have same values, we'll just do a basic `equals` query
		args['before_after'] = ('On' if args['start_date']==args['end_date']
		                        else args['before_after'])
		if 'filter_column' not in args:
			args['filter_column'] = self._filterColumn

		clauses = self._fromDateClause(**args)

		if isinstance(clauses, dict):
			conditions = clauses
		else:
			conditions = {
			    'conditions': clauses,
			    'operator': 'all'
			}
		if PRINT_CONDITIONS:
			pprint.pprint(conditions)
		return conditions

	def _fromDateClause(self, start_date, end_date, before_after,
						filter_column, **swallow):
		clause_operators = {'On/Before': kw.smaller_or_equal,
			                'On': 'is',
			                'On/After': kw.larger_or_equal}
		clauses = date_clause(filter_column,
							  clause_operators[before_after],
							  start_date, end_date)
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
		#self.gui.widget.setEnabled(True)
		for k, w in self.gui.__dict__.items():
			if k=='enableFilters':
				continue
			if isinstance(w, QtGui.QWidget) and w.isEnabled():
				if state:
					w.setStyleSheet('')
				else:
					w.setStyleSheet('color: rgb(180,180,180)')

	def setInactive(self, state):
		assert isinstance(state, bool)
		self.setActive(not state)

	def isActive(self):
		return self.gui.enableFilters.isChecked()

	def _enableFiltersClicked(self, state):
		self.setActive(state)
		self._emitSignal(caller='enableFiltersClicked', force=True)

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

	def appPrefs_boxApplyState(self, blockSignals=True):
		_PREFSLOG.debug('appPrefs_boxApplyState')
		prefs = self._appPrefsPassToBox.copy()
		if prefs.pop('enabled', False):
			qth.setValue2(self.gui.enableFilters, True)
			self.setActive(True)
		else:
			self.setActive(False)

		if prefs.get('end_date_enable'):
			self.gui.w_end_date.setEnabled(True)
		for k, v in prefs.items():
			if k=='step':
				self.gui.w_step.setValues(v, True)
			else:
				widget = getattr(self.gui, 'w_'+k, None)
				if widget:
					qth.setValue2(widget, v, blockSignals=blockSignals)

class VersionDateBox(DateBox):
	signal_box_changed_2015 = QtCore.pyqtSignal()
	import qshot.gui.sidebar.datefilterbox.ui.sidebar_version_date_ui as _ui_file
	_filterColumn = 'newest'

	def buildBox(self):
		super(VersionDateBox, self).buildBox()
		if hasattr(self.gui, 'l_step'):
			self.gui.l_step.hide()
			self.gui.w_step.hide()


class SlateDateBox(VersionDateBox):
	import qshot.gui.sidebar.datefilterbox.ui.sidebar_slate_date_ui as _ui_file
	_filterWidgets = [
		'enableFilters', 'before_after', 'column',
		'start_date', 'end_date', 'end_date_enable',
		#'newest', 'oldest', 'oldest_or_newest'
	]
	filterColumn = 'newest'

	def getGuiValues(self):
		values = super(SlateDateBox, self).getGuiValues()
		if self.gui.w_oldest.isChecked():
			values['filter_column'] = 'shoot_start'
		elif self.gui.w_newest.isChecked():
			values['filter_column'] = 'shoot_end'
		else:
			values['filter_column'] = 'either'
		return values

	def _fromDateClause(self, start_date, end_date, before_after,
						filter_column, **swallow):
		clause_operators = {'On/Before': kw.smaller_or_equal,
			                'On': 'is',
			                'On/After': kw.larger_or_equal}

		if filter_column=='either':
			oldest = date_clause('shoot_start', clause_operators[before_after],
								 start_date, end_date)
			newest = date_clause('shoot_end', clause_operators[before_after],
								 start_date, end_date)
			cond = {
			    '_whatsthis': 'VersionDateBox._fromDateClause - oldest_or_newest',
			    'conditions': [oldest[0], newest[0]],
			    'operator': 'any'
			}
			return cond
		else:
			clauses = date_clause(filter_column, clause_operators[before_after],
			                       start_date, end_date)
			return clauses


class ShotVersionDateBox(VersionDateBox):
	_filterWidgets = [
		'enableFilters', 'before_after', 'step',
		'start_date', 'end_date', 'end_date_enable',
	]
	def __init__(self, *args, **kwargs):
		self._previousConditions = None
		self._previousResult = None
		self._previousCall = None
		super(ShotVersionDateBox, self).__init__(*args, **kwargs)

	def buildBox(self):
		super(ShotVersionDateBox, self).buildBox()
		self.gui.l_step.show()
		self.gui.w_step.show()
		self.gui.w_step._populateStepCombo(self.config_page.page_type,
		                                   self.config_page.project,
		                                   playableOnly=False)
		self.gui.w_step.finishedEditing.connect(
				lambda *x: self._emitSignal(caller='stepCombo'))

	def getCondition(self, caller='?'):
		conditions = VersionDateBox.getCondition(self)
		if not conditions:
			return

		extra_filters = [
		    ['project_id', 'is', self.config_page.project['id']]]

		selectedSteps = [x.code for x in self.gui.w_step.getCheckedData()]
		if selectedSteps:
			extra_filters.append(['step', 'is', selectedSteps])

		if conditions['operator']=='all':
			conditions['conditions'].extend(extra_filters)
		else:
			conditions = {
			    '_whatsthis': 'ShotVersionDateBox.getCondition',
			    'conditions': [
			        conditions,
			        {
			            'conditions': extra_filters,
			            'operator': 'all'
			        }],
			    'operator': 'all'
			}
		if self._previousConditions==conditions:
			if self._previousCall and time.time()-self._previousCall < 1:
				# Reuse previous result, so that we avoid firing several
				# identical queries in a row
				self._previousCall = time.time()
				return self._previousResult
		self._previousConditions = conditions

		versions = api._fnd('Version', conditions=conditions, map_entity=False,
		                    columns=['code','id','shotname','shot_id','newest','oldest'],
		                    query_name='q::ShotVersionDateBox')

		if versions:
			if _QSHOT_3:
				versions = versions['data']
			if PRINT_CONDITIONS:
				print('Ugly ass query with %i versions' % len(versions))
			result = ['id', 'is', [v['shot_id'] for v in versions]]
		else:
			# Hack, ensure query will return nothing
			result = ['id', 'is', -1]
		self._previousResult = result
		self._previousCall = time.time()
		return result


class GalleryDateBox(VersionDateBox):
	import qshot.gui.sidebar.datefilterbox.ui.sidebar_assetfile_date_ui as _ui_file
	_filterColumn = {
		'Date Added': 'created_at',
		'File Saved': 'file_modified',
		'Status Changed': 'status_changed'
	}

	def getGuiValues(self):
		data = super(GalleryDateBox, self).getGuiValues()
		selectedFilterColumn = self.gui.w_filter_column.currentText()
		data['filter_column'] = self._filterColumn.get(selectedFilterColumn,
													   'file_modified')
		return data



class __TaskDateBox(DateBox): # not in use
	import qshot.gui.sidebar.datefilterbox.ui.sidebar_task_date_ui as _ui_file
	def buildBox(self):
		super(TaskDateBox, self).buildBox()
		self.gui.verticalLayout_2.insertWidget(1, Separator(self))
		self.gui.verticalLayout_2.insertWidget(3, Separator(self))

		self.gui.select_today.cbClicked.connect(self.select_today)
		self.gui.calendarWidget.selectionChanged.connect(self._emitSignal)

	def select_today(self):
		today = dt.date.today()
		self.gui.calendarWidget.setSelectedDate(
			QtCore.QDate(today.year, today.month, today.day))
		self.gui.enableFilters.setChecked(True)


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
	qapp = QtGui.QApplication([])
	applyStyle()

	versionBox = VersionDateBox(None, 'MaBox', {})
	versionBox.show()

	slateBox = SlateDateBox(None, 'MaBox', {})
	slateBox.show()

	#shotVersionsBox = ShotVersionDateBox(None, 'MaBox', {})
	#shotVersionsBox.show()

	galleryBox = GalleryDateBox(None, 'MaBox', {})
	galleryBox.show()

	qapp.exec_()
