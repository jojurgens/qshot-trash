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
import qshot.loggers2 as _loggers
PRINT_CONDITIONS = False
# todo: Kind of a mess what methods are on DateBox and which are on VersionBox
#       A lot of this is remnants from the old Task data box
#       Will clean this up once we fix the task date box
class DateBox(sidebar_box2.Box2):
	signal_box_is_dirty = QtCore.pyqtSignal(bool)
	signal_box_changed_2015 = QtCore.pyqtSignal()

	_log = _loggers.getLogger('qshot.SIDEBAR.taskbox.DateBox')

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

	def getCondition(self, caller='?'):
		if not self.gui.enableFilters.isChecked():
			return {}
		start = self.gui.start.isChecked()
		end   = self.gui.end.isChecked()
		# hm, there's no In Progress chackbox any longer, is there?
		##ip    = self.gui.ip.isChecked()
		ip = False

		combo_value = qth.getValue(self.gui.comboBox)
		if combo_value=='':
			qth.setValue(self.gui.comboBox, 'On Selected Date') # hack
			return

		on    = combo_value=='On Selected Date'
		before= combo_value=='Before Selected Date'
		after = combo_value=='After Selected Date'
		custom = ''
		if combo_value not in ('On Selected Date','Before Selected Date','After Selected Date'):
			custom = combo_value

		date   = qth.getValue(self.gui.calendarWidget)
		self.gui.calendarWidget.selectedDate().toPyDate()

		values = {}
		if start or end or ip:
			values['what'] = 'start' if start else ('end' if end else 'ip')
			if on or before or after:
				values['when'] = 'on' if on else ('before' if before else 'after')

			if custom:
				values['custom'] = custom
			else:
				values['date'] = date
		return values

	def getGuiValues2019(self):
		return {}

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

	def loadTaskBox(self, *args, **kwargs):
		"""
		This is normally used to load values in Task box. It serves no purpose
		here - we just have this method to avoid errors."""
		pass

	def _buildDebugBar(self):
		if not CONFIG.debug2.sidebarBoxes_saveRestoreButtons:
			return
		if qshot.DEV:
			import sidebar_widgets as sbwidgets
			self.debugWidget = sbwidgets.DebugWidget(self)
			self.mainLayout.addWidget(self.debugWidget)

class VersionDateBox(DateBox):
	signal_box_changed_2015 = QtCore.pyqtSignal()
	import qshot.ui.sidebar_datebox.sidebar_version_date_ui as _ui_file

	_oldest_column = 'oldest'
	_newest_column = 'newest'

	def buildBox(self):
		super(VersionDateBox, self).buildBox()
		self.gui.l_step.hide()
		self.gui.w_step.hide()

	def _emitSignal(self, caller='?'):
		if hasattr(self, '_blockingSignal'):
			return
		self.signal_box_is_dirty.emit(self.gui.enableFilters.isChecked())
		self.signal_box_changed_2015.emit()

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

	def _fromDateClause(self, oldest, newest, oldest_or_newest,
	                    start_date, end_date, before_after, **swallow):
		clause_operators = {'On/Before': kw.smaller_or_equal,
			                'On': 'is',
			                'On/After': kw.larger_or_equal}

		if oldest_or_newest:
			oldest = date_clause(self._oldest_column, clause_operators[before_after],
			                      start_date, end_date)
			newest = date_clause(self._newest_column, clause_operators[before_after],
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
			column = self._oldest_column if oldest else self._newest_column
			clauses = date_clause(column, clause_operators[before_after],
			                       start_date, end_date)
			return clauses

	def getGuiValues(self):
		data = {}
		for k in ['before_after', 'column', 'end_date', 'end_date_enable',
		          'newest', 'oldest', 'oldest_or_newest', 'start_date']:
			widget = getattr(self.gui, 'w_'+k, None)
			if widget:
				data[k] = qth.getValue(widget)
		data['enabled'] = self.isActive()
		return data

	def appPrefs_boxApplyState(self, blockSignals=True):
		for k, v in self._appPrefsPassToBox.items():
			##if k.startswith('-hello'):
			##	pass # debug data
			if k == 'enabled':
				qth.setValue2(self.gui.enableFilters, v, blockSignals=blockSignals)
				self.setActive(v)
			elif not k.startswith('-hello'):
				widget = getattr(self.gui, 'w_'+k)
				qth.setValue2(widget, v, blockSignals=blockSignals)

	def setActive(self, state):
		# Maybe better to just dim the widgets while search is inactive, so we
		# can change the values without firing off nassive searches
		print('setActive', state)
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
				#print('RESUSE PREVIOUS RESULT')
				# Avoid firing several identical querues in a row
				self._previousCall = time.time()
				return self._previousResult
		self._previousConditions = conditions
		##if PRINT_CONDITIONS:
		##	print('VERSIONS PRE-QUERY')
		##	pprint.pprint(conditions)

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
	_oldest_column = 'shoot_start'
	_newest_column = 'shoot_end'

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