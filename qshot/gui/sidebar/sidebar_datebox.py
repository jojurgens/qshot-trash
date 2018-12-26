import qshot
import qshot.api as api
import qshot.config as CONFIG
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
from qshot.qt.widgets.separator import Separator
from qshot.gui.sidebar import sidebar_box2 as sidebar_box2
import qshot.loggers2 as _loggers

class DateBox(sidebar_box2.Box2):
	signal_box_is_dirty = QtCore.pyqtSignal(bool)
	signal_box_changed_2015 = QtCore.pyqtSignal()
	import qshot.ui.sidebar_task_date_ui as _ui_file

	_log = _loggers.getLogger('qshot.SIDEBAR.taskbox.DateBox')

##	def __init__(self, parent, *args, **kwargs):
##		super(DateBox, self).__init__(parent)
##		self.DICT = self.__dict__
##		self.config_page = config_page
##		self._appPrefsPassToBox = appPrefsPassToBox
##		self.build()

	# Old style, in case we need it when restoring this box
	"""
	class DateBox(QtGui.QWidget):
	signal_box_is_dirty = QtCore.pyqtSignal(bool)
	signal_boxfilters2_changed = QtCore.pyqtSignal()
	signal_reloadBox = QtCore.Signal(str) # not in use
	import qshot.ui.sidebar_task_date_ui as _ui_file

	_log = _loggers.getLogger('qshot.SIDEBAR.taskbox.DateBox')

	def __init__(self, parent, what, APPX, **swallow):
		super(DateBox, self).__init__(parent)
		self.appx = qshot.core.connect_to_app2(self, APPX, 'DateBox')
		self.what = what
		self.build()
	"""

	def buildBox(self):
		self._log.debug('')
		self.gui = self._ui_file.Ui_Form()
		self.gui.setupUi(self)

		self.mainLayout = QtGui.QHBoxLayout(self)
		self.setLayout(self.mainLayout)

		self.gui.verticalLayout_2.insertWidget(1, Separator(self))
		self.gui.verticalLayout_2.insertWidget(3, Separator(self))

		for k, v in self.gui.__dict__.items():
			if isinstance(v, QtGui.QRadioButton):
				v.toggled.connect(self._emitSignal)
		self.gui.comboBox.currentIndexChanged.connect(self._emitSignal)
		self.gui.calendarWidget.selectionChanged.connect(self._emitSignal)
		self.gui.enable_filters.clicked[bool].connect(self._emitSignal)
		self.gui.selectToday.clicked[bool].connect(self.select_today)
		self._buildDebugBar()

	def _emitSignal(self, *x):
		self.signal_box_is_dirty.emit(self.gui.enable_filters.isChecked())
		self.signal_boxfilters2_changed.emit()

	def getCondition(self, caller='?'):
		if not self.gui.enable_filters.isChecked():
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
		self.gui.enable_filters.setChecked(True)

	def clearSelection(self, blockSignals=True):
		self.gui.enable_filters.blockSignals(blockSignals)
		self.gui.enable_filters.setChecked(False)
		self.gui.enable_filters.blockSignals(False)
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
	#import qshot.ui.sidebar_version_date_simplified_ui as _ui_file
	import qshot.ui.sidebar_version_date_ui as _ui_file


	def buildBox(self):
		self._log.debug('')
		self.gui = self._ui_file.Ui_Form()
		self.gui.setupUi(self)
		self.mainLayout = self.gui.verticalLayout_2

		self.gui.enable_filters.clicked.connect(lambda state: self.setActive(state))
		self.gui.w_start_date.setDate(QtCore.QDate.currentDate())
		self.gui.w_end_date.setDate(QtCore.QDate.currentDate())

		for k, v in self.gui.__dict__.items():
			if isinstance(v, (QtGui.QCheckBox, QtGui.QRadioButton)):
				v.clicked.connect(lambda: self._emitSignal())
			if isinstance(v, (QtGui.QDateEdit)):
				v.dateChanged.connect(lambda: self._emitSignal())
			if isinstance(v, (QtGui.QComboBox)):
				v.currentIndexChanged.connect(lambda: self._emitSignal())
		self._buildDebugBar()

	def _emitSignal(self):
		self.signal_box_is_dirty.emit(self.gui.enable_filters.isChecked())
		self.signal_box_changed_2015.emit()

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
		return conditions

	def _fromDateClause(self, oldest, newest, oldest_or_newest,
	                    start_date, end_date, before_after, **swallow):
		clause_operators = {'On/Before': 'smaller_or_equal',
			                'On': 'is',
			                'On/After': 'larger_or_equal'}

		if oldest_or_newest:
			oldest = date_clause('oldest', clause_operators[before_after],
			                      start_date, end_date)
			newest = date_clause('newest', clause_operators[before_after],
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
			column = 'oldest' if oldest else 'newest'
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
			if k.startswith('-hello'):
				pass # debug data
			elif k == 'enabled':
				self.setActive(v)
			else:
				widget = getattr(self.gui, 'w_'+k)
				qth.setValue2(widget, v)

	def setActive(self, state):
		self.gui.widget.setEnabled(state)
		qth.setValue2(self.gui.enable_filters, state)
		self.gui.w_before_after.setEnabled(state)
		self.gui.w_end_date_enable.setEnabled(state)
		self.gui.w_end_date.setEnabled(state and self.gui.w_end_date_enable.isChecked())
		qth.setValue2(self.gui.enable_filters, state)
		##layout = QtGui.QHBoxLayout(self)

	def setInactive(self, state):
		self.setActive(not state)

	def isActive(self):
		return self.gui.enable_filters.isChecked()

	def clearSelection(self, blockSignals=True):
		self.blockSignals(blockSignals)
		self.setInactive(True)
		if blockSignals:
			self.blockSignals(False)




# 2.7.6 step combo in datebox
"""


	def build(self):
		self.config_page = self.parent().config_page
		self.gui = sidebar_version_date_ui.Ui_Form()
		self.gui.setupUi(self)

		if self.config_page['page_type']=='Shot':
			combo = self.addStepCombo()

		self.gui.w_from_date.setDate(QtCore.QDate.currentDate())
		self.gui.w_until_date.setDate(QtCore.QDate.currentDate())

		#SIGNAL = self.signal_boxfilters2_changed
		for k, v in self.gui.__dict__.items():
			if isinstance(v, (QtGui.QCheckBox, QtGui.QRadioButton)):
				v.toggled.connect(self._emit_signal)
			if isinstance(v, (QtGui.QDateEdit)):
				v.dateChanged.connect(self._emit_signal)
		self.gui.w_before_after.currentIndexChanged.connect(self._emit_signal)
		self.gui.enable_filters.clicked.connect(self.setActive)

	def addStepCombo(self):
		steps = config_tasks.get_steps3('Shot', self.config_page['projectname'],
		                                playable=True)
		combo = qshot.gui.widgets.statusCombo.IconCheckBoxCombo(self, steps)
		combo.finishedEditing.connect(self._emit_signal)
		combo.setFixedWidth(120)
		combo.view().setMinimumWidth(140)
		self.gui.stepCombo = combo
		# Ugly shit code, I know
		self.gui.stepComboLayout = QtGui.QHBoxLayout()

		stepLabel = QtGui.QLabel('Step')
##		stepLabel.setMinimumSize(QtCore.QSize(89, 0))
##		stepLabel.setMaximumSize(QtCore.QSize(89, 16777215))
		stepLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.gui.stepComboLayout.addWidget(stepLabel)

		self.gui.stepComboLayout.addWidget(combo)
		self.gui.verticalLayout_2.addLayout(self.gui.stepComboLayout)

##		combo.view().setMinimumHeight(len(statuses)*16)
##		combo.setEnabled(len(statuses)>0)

##		previously_selected_steps = self.get_saved_settings()
##		if previously_selected_steps:
##			combo.setValues3(previously_selected_steps, blockSignals=True)
##		return combo

"""

class ShotVersionDateBox(VersionDateBox):

	def getCondition(self, caller='?'):
		conditions = VersionDateBox.getCondition(self)
		if not conditions:
			return

		extra_filters=[['project_id', 'is', self.config_page.project['id']],
			           ['master', 'is', True]]
		step = ''
		import qshot.gui.pages._stuff as stuff
		parent = self.parent()
		for i in range(20):
			if isinstance(parent, stuff.EntityPage_mainWidget):
				step = parent.daddy.step
				break
			parent = parent.parent()

		if step in ('date','step','', None):
			extra_filters.append(['step', 'is_not', ['assetsim',
			                                         'vfx',
			                                         'cache_anim']]) # dbconfig
		elif step:
			extra_filters.append(['step', 'is', step])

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

		from qshot.api.find import find
		versions = find('Version', conditions=conditions, map_entity=False,
		                columns=['code','id','shotname','shot_id','newest','oldest'],
		                query_name='q::ShotVersionDateBox')

		if versions:
			return ['id', 'is', [v['shot_id'] for v in versions['data']]]
		else:
			# Hack, ensure query will return nothing
			return ['id', 'is', -1]


class GalleryDateBox(VersionDateBox):
	import qshot.ui.sidebar_assetfile_date_ui as _ui_file

	def _fromDateClause(self, column, start_date, end_date, before_after, **swallow):
		column = {
		    'Date Added': 'created_at',
		    'File Saved': 'file_modified',
		    'Status Changed': 'status_changed'
		    }[column]

		clause_operators = {'On/Before': 'smaller_or_equal',
			                'On': 'is',
			                'On/After': 'larger_or_equal'}
		clauses = date_clause(column, clause_operators[before_after],
		                      start_date, end_date)
		return clauses


def date_clause(column, operator, date, end_date=None):
	if operator=='is':
		clauses = [[column, 'larger_or_equal',  str(date)+' 00:00:00']]
		#if not end_date:
		clauses.append([column, 'smaller_or_equal', str(date)+' 23:59:59'])
	elif operator=='larger_or_equal':
		clauses = [[column, 'larger_or_equal',  str(date)+' 00:00:00']]
		if end_date:
			clauses.append([column, 'smaller_or_equal',  str(end_date)+' 23:59:59'])
	else:
		clauses = [[column, 'smaller_or_equal', str(date)+' 23:59:59']]
	return clauses#[{'conditions': clauses, 'operator': 'all'}]