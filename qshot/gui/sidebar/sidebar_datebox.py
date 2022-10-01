# Removed Version box Oldest/Newest/Either radioButtons. Not terribly intuitive
# and most likely nobody cares and only want to search for 'newest' in any case.
# Last seen in 027b349377b9da85ad1bf93b217e24250cf784c8

from __future__ import print_function
import time
from datetime import timedelta
import pprint
import qshot
import qshot.api as api
from qshot.api import Keywords as kw
import qshot.config as CONFIG
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
from qshot.qt.widgets.separator import Separator
from qshot.gui.sidebar import sidebar_box2 as sidebar_box2
from qshot import loggers
PRINT_CONDITIONS = False

# todo: Kind of a mess what methods are on DateBox and which are on VersionBox
#       A lot of this is remnants from the old Task data box
#       Will clean this up once we fix the task date box
class DateBox(sidebar_box2.Box2):
	signal_box_is_dirty = QtCore.pyqtSignal(bool)
	signal_box_changed_2015 = QtCore.pyqtSignal()
	import qshot.ui.sidebar_datebox.sidebar_date_ui as _ui_file

	_log = loggers.getLogger('qshot.SIDEBAR.taskbox.DateBox')

	def buildBox(self):
		self._log.debug('')
		self.gui = self._ui_file.Ui_Form()
		self.gui.setupUi(self)

		self.mainLayout = QtGui.QHBoxLayout(self)
		self.setLayout(self.mainLayout)

		def enableFiltersClicked():
			state = self.gui.enableFilters.isChecked()
			self.setActive(state)
			self._emitSignal(caller='enableFiltersClicked')
		self.gui.enableFilters.cbClicked.connect(enableFiltersClicked)

		self.gui.w_start_date.setDate(QtCore.QDate.currentDate())
		self.gui.w_end_date.setDate(QtCore.QDate.currentDate())
		self._blockingSignal = True

		for k, v in self.gui.__dict__.items():
			if isinstance(v, QtGui.QCheckBox):
				if k!='enableFilters':
					v.cbClicked.connect(lambda: self._emitSignal(caller=k))
			#elif isinstance(v, QtGui.QRadioButton):
			#	v.clicked.connect(lambda: self._emitSignal(caller=k))
			elif isinstance(v, (QtGui.QDateEdit)):
				v.dateChanged.connect(lambda: self._emitSignal(caller=k))
			elif isinstance(v, (QtGui.QComboBox)):
				v.currentIndexChanged.connect(lambda: self._emitSignal(caller=k))
		if hasattr(self.gui, 'buttonGroup'):
			# Was using buttonTogggled w PySide2, but that won't work with PyQt4. Test this!
			self.gui.buttonGroup.buttonClicked.connect(
			    lambda *x: self._emitSignal(caller='buttonGroup'))
		del self._blockingSignal
		self._buildDebugBar()

	def getGuiValues(self):
		data = {}
		for k in ['enableFilters', 'before_after', 'column',
				  'start_date', 'end_date', 'end_date_enable',
		          'newest', 'oldest', 'oldest_or_newest']:
			widget = getattr(self.gui, 'w_'+k, None)
			if widget:
				data[k] = qth.getValue(widget)
		data['enabled'] = self.isActive()
		return data

	def getCondition(self, caller='?'):
		column = 'date'

		if not self.gui.enableFilters.isChecked():
			return {}
		guiValues = self.getGuiValues()

		start_date = guiValues['start_date']

		def datestr(date, plusminus):
			if plusminus=='+':
				return (date + timedelta(days=1)).strftime('%Y-%m-%d') + ' 00:00:00'
			else:
				return (date - timedelta(days=1)).strftime('%Y-%m-%d') + ' 23:59:59'

		if guiValues['before_after']=='On/Before':
			start_clause = [column, kw.smaller,
							datestr(start_date, '+')]
		elif guiValues['before_after']=='On/After':
			start_clause = [column, kw.larger,
							datestr(start_date, '-')]
		else:
			start_clause = [column, kw.on_date, start_date]

		if guiValues['end_date_enable']:
			end_clause = [column, kw.smaller,
						  datestr(start_date, '+')]
		else:
			end_clause = None

		return {
			'_whatsthis': 'DateBox',
			'conditions': [start_clause, end_clause] if end_clause else [start_clause],
			'operator': 'all'
		}


	def hasFilters(self):
		cond = self.getCondition()
		return cond is not None and len(self.getCondition()) > 0

	def select_today(self):
		today = dt.date.today()
		self.gui.calendarWidget.setSelectedDate(
			QtCore.QDate(today.year, today.month, today.day))
		self.gui.enableFilters.setChecked(True)

	def clearSelection(self, blockSignals=True):
		self.gui.enableFilters.blockSignals(blockSignals)
		self.gui.enableFilters.setChecked(False)
		self.gui.enableFilters.blockSignals(False)
		if not blockSignals:
			self._emitSignal()

	def setActive(self, state):
		# Maybe better to just dim the widgets while search is inactive, so we
		# can change the values without firing off nassive searches
		assert isinstance(state, bool)
		self.gui.widget.setEnabled(True)
		for k, w in self.gui.__dict__.items():
			if k=='enableFilters':
				continue
			if isinstance(w, QtGui.QWidget):
				if state:
					w.setStyleSheet('')
				else:
					w.setStyleSheet('color:grey')
		self.gui.w_end_date.setEnabled(state and self.gui.w_end_date_enable.isChecked())

	def setInactive(self, state):
		assert isinstance(state, bool)
		self.setActive(not state)

	def isActive(self):
		return self.gui.enableFilters.isChecked()

	def clearSelection(self, blockSignals=True):
		self.blockSignals(blockSignals)
		self.setInactive(True)
		if blockSignals:
			self.blockSignals(False)

	def _emitSignal(self, caller='?'):
		if hasattr(self, '_blockingSignal'):
			return
		self.signal_box_is_dirty.emit(self.gui.enableFilters.isChecked())
		self.signal_box_changed_2015.emit()

class VersionDateBox(DateBox):
	signal_box_changed_2015 = QtCore.pyqtSignal()
	import qshot.ui.sidebar_datebox.sidebar_version_date_ui as _ui_file

	def hasFilters(self):
		return self.isActive()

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

		clauses = self._fromDateClause(**args)

		if isinstance(clauses, dict):
			conditions = clauses
		else:
			conditions = {
			    'conditions': clauses,
			    'operator': 'all'
			}
		##if PRINT_CONDITIONS:
		##	pprint.pprint(conditions)
		return conditions

	def _fromDateClause(self, start_date, end_date, before_after, **swallow):
		clause_operators = {'On/Before': kw.smaller_or_equal,
			                'On': 'is',
			                'On/After': kw.larger_or_equal}
		clauses = date_clause('newest',
							  clause_operators[before_after],
							  start_date, end_date)
		return clauses

	def appPrefs_boxApplyState(self, blockSignals=True):
		for k, v in self._appPrefsPassToBox.items():
			##if k.startswith('-hello'):
			##	pass # debug data
			if k == 'enabled':
				qth.setValue2(self.gui.enableFilters, v, blockSignals=blockSignals)
				self.setActive(v)
			elif not k.startswith('-hello'):
				widget = getattr(self.gui, 'w_'+k, None)
				if widget:
					qth.setValue2(widget, v, blockSignals=blockSignals)


class ShotVersionDateBox(VersionDateBox):
	def __init__(self, *args, **kwargs):
		self._previousConditions = None
		self._previousResult = None
		self._previousCall = None
		super(ShotVersionDateBox, self).__init__(*args, **kwargs)

	def buildBox(self):
		super(ShotVersionDateBox, self).buildBox()
		self.gui.w_step._populateStepCombo(self.config_page.page_type,
		                                   self.config_page.project,
		                                   playableOnly=False)
		self.gui.w_step.finishedEditing.connect(self._emitSignal)

	def getCondition(self, caller='?'):
		conditions = VersionDateBox.getCondition(self)
		#print('dateBox_get_filters - caller:%s' % caller)
		if not conditions:
			return

		extra_filters = [
		    ['project_id', 'is', self.config_page.project['id']]]
		# Removed ['master', 'is', True] clause. Do we want this?
		# Removed functionality for using same step as is selected in page. Too much magic!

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
			if PRINT_CONDITIONS:
				print('Ugly ass query with %i versions' % len(versions['data']))
			result = ['id', 'is', [v['shot_id'] for v in versions['data']]]
		else:
			# Hack, ensure query will return nothing
			result = ['id', 'is', -1]
		##if PRINT_CONDITIONS:
		##	pprint.pprint(result)
		self._previousResult = result
		self._previousCall = time.time()
		return result


class GalleryDateBox(VersionDateBox):
	import qshot.ui.sidebar_datebox.sidebar_assetfile_date_ui as _ui_file

	def _fromDateClause(self, column, start_date, end_date, before_after, **swallow):
		column = {
		    'Date Added': 'created_at',
		    'File Saved': 'file_modified',
		    'Status Changed': 'status_changed'
		    }[column]

		clause_operators = {'On/Before': kw.smaller_or_equal,
			                'On': 'is',
			                'On/After': kw.larger_or_equal}
		clauses = date_clause(column, clause_operators[before_after],
		                      start_date, end_date)
		return clauses


class __TaskDateBox(DateBox): # not in use
	import qshot.ui.sidebar_datebox.sidebar_task_date_ui as _ui_file
	def buildBox(self):
		super(TaskDateBox, self).buildBox()
		self.gui.verticalLayout_2.insertWidget(1, Separator(self))
		self.gui.verticalLayout_2.insertWidget(3, Separator(self))

		self.gui.select_today.cbClicked.connect(self.select_today)
		self.gui.calendarWidget.selectionChanged.connect(self._emitSignal)


class SlateDateBox(VersionDateBox):
	import qshot.ui.sidebar_datebox.sidebar_slate_date_ui as _ui_file

	def _fromDateClause(self, oldest, newest, oldest_or_newest,
					start_date, end_date, before_after, **swallow):
		clause_operators = {'On/Before': kw.smaller_or_equal,
			                'On': 'is',
			                'On/After': kw.larger_or_equal}

		if oldest_or_newest:
			oldest = date_clause('shoot_start', clause_operators[before_after],
								 start_date, end_date)
			newest = date_clause('shoot_end', clause_operators[before_after],
								 start_date, end_date)
			cond = {
			    '_whatsthis': 'VersionDateBox._fromDateClause - oldest_or_newest',
			    'conditions': [
			        {
			            'conditions': oldest,
			            'operator': 'all'
			        },
			        {
			            'conditions': newest,
			            'operator': 'all'
			        }
			    ],
			    'operator': 'any'
			}
			return cond
		else:
			column = 'shoot_start' if oldest else 'shoot_end'
			clauses = date_clause(column, clause_operators[before_after],
			                       start_date, end_date)
			return clauses


def date_clause(column, operator, date, end_date=None):
	if operator=='is':
		clauses = [[column, kw.on_date,  date]]
		##if not end_date:
		#clauses.append([column, kw.smaller, str(date+dt.tiem)+' 23:59:59'])
	elif operator==kw.larger_or_equal:
		clauses = [[column, kw.larger_or_equal,  str(date)+' 00:00:00']]
		if end_date:
			clauses.append([column, kw.smaller_or_equal,  str(end_date)+' 23:59:59'])
	else:
		clauses = [[column, kw.smaller_or_equal, str(date)+' 23:59:59']]
	return clauses