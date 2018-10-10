import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.loggers2 as _loggers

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

	def build(self):
		self._log.debug('')
		self.gui = self._ui_file.Ui_Form()
		self.gui.setupUi(self)

		layout = QtGui.QHBoxLayout(self)
		self.setLayout(layout)

		self.gui.verticalLayout_2.insertWidget(1, Separator(self))
		self.gui.verticalLayout_2.insertWidget(3, Separator(self))

		##SIGNAL = self.signal_boxfilters2_changed
		for k, v in self.gui.__dict__.items():
			if isinstance(v, QtGui.QRadioButton):
				v.toggled.connect(self._emit_signal)
		self.gui.comboBox.currentIndexChanged.connect(self._emit_signal)
		self.gui.calendarWidget.selectionChanged.connect(self._emit_signal)
		self.gui.enable_filters.clicked[bool].connect(self._emit_signal)
		self.gui.selectToday.clicked[bool].connect(self.select_today)

	def _emit_signal(self, *x):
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
		# return self.gui.enable_filters.isChecked()
		return len(self.getCondition()) > 0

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
			self._emit_signal()

	def loadTaskBox(self, *args, **kwargs):
		"""
		This is normally used to load values in Task box. It serves no purpose
		here - we just have this method to avoid errors."""
		pass


class VersionDateBox(DateBox):
	signal_box_changed_2015 = QtCore.pyqtSignal()
	import qshot.ui.sidebar_version_date_ui as _ui_file

	def build(self):
		self._log.debug('')
		self.gui = self._ui_file.Ui_Form()
		self.gui.setupUi(self)

		self.gui.w_from_date.setDate(QtCore.QDate.currentDate())
		self.gui.w_until_date.setDate(QtCore.QDate.currentDate())

		#SIGNAL = self.signal_boxfilters2_changed
		for k, v in self.gui.__dict__.items():
			if isinstance(v, (QtGui.QCheckBox, QtGui.QRadioButton)):
				v.toggled.connect(self._emit_signal)
			if isinstance(v, (QtGui.QDateEdit)):
				v.dateChanged.connect(self._emit_signal)
		self.gui.w_before_after.currentIndexChanged.connect(self._emit_signal)

	def _emit_signal(self, *x):
		self.signal_box_is_dirty.emit(self.gui.enable_filters.isChecked())
		self.signal_box_changed_2015.emit()

	def getCondition(self, caller='?'):
		self._log.nag('dateBox_get_filters - %s, caller:%s' % (self.what, caller))
		if not self.isActive():
			return {}

		args = self.getGuiValues()
		##oldest = (self.gui.w_oldest.isChecked()\
		##	       or self.gui.w_oldest_or_newest.isChecked())
		##newest = (self.gui.w_newest.isChecked() \
		##	        or self.gui.w_oldest_or_newest.isChecked())
		##if not oldest and not newest:
		##	return {}
		##if not args['oldest'] and not args['newest']:
		##	return {}

		##start_date = self.gui.w_start_date.date().toPyDate()
		##if self.gui.w_until.isChecked():
		##	end_date = self.gui.w_end_date.date().toPyDate()
		##else:
		##	end_date = None
		if not args['end_date_enable']: # Do not filter by end date if 'Until' checkbox is off
			args['end_date'] = None

		##before_after = self.gui.w_before_after.currentText()

		##conditions = []
#		conditions_enddate = []
		##clause_operators = {'On/Before': 'smaller_or_equal',
		##	                'On': 'is',
		##	                'On/After': 'larger_or_equal'}

		# only use is (=) operator when start_date and end_date have same value
		##if start_date==end_date:
		##	before_after = 'On'
		# If start and end have same values, we'll just do a basic `equals` query
		args['before_after'] = ('On' if args['start_date']==args['end_date']
		                        else args['before_after'])

		clauses = self._fromDateClause(**args)
#		#else:
#		#	clauses = _date_clause('oldest', clause_operators[before_after], start_date)
#		elif newest:
#			if before_after=='On':
#				clauses = _date_clause('newest', 'larger_or_equal', start_date)
#			else:
#				clauses = _date_clause('newest', clause_operators[before_after], start_date)

		# gotta fix condition nesting in api
		if isinstance(clauses, dict):
			conditions = clauses
		else:
			conditions = {
			    'conditions': clauses,
			    'operator': 'all'
			}

##		if args['end_date']:
##			if args['end_date'] == args['start_date']:
##				# If from and until dates are the same, shouldnt we just be getting
##				# jobs from that day? Not sure, so just ignore it
##				pass
##			else:
####				if args['oldest'] and args['newest']:
####					clauses2 = _date_clause('oldest', 'smaller_or_equal',
####					                       args['end_date'])
####					clauses2.extend(_date_clause('newest', 'smaller_or_equal',
####					                             args['end_date']))
####				else:
####					##field = 'oldest' if oldest else 'newest'
####					clauses2 = _date_clause('oldest' if args['oldest'] else 'newest',
####						                    'smaller_or_equal', args['end_date'])
####					##clauses2 = [['oldest', 'smaller_or_equal', end_date],
####					##	        ['newest',  'smaller_or_equal', end_date]]
####				##elif oldest:
####				##	clauses2 = [['oldest', 'smaller_or_equal', end_date]]
####				##elif newest:
####				##	clauses2 = [['newest', 'smaller_or_equal', end_date]]
##				clauses = self._fromDateClause(
##				                     oldest = args['oldest'],
##				                     newest = args['newest'],
##				                     start_date = None,
##				                     end_date = args['end_date'],
##				                     oldest_or_newest = args['oldest_or_newest'],
##				                     before_after = 'On/Before')
##				print 'anus'
##				print clauses
##				conditions['conditions'].extend(clauses)
##				#conditions = {
##				#    'conditions': [
##				#        conditions,
##				#        {
##				#            'conditions': clauses2,
##				#            'operator': 'any'
##				#        }
##				#    ],
##				#    'operator': 'all'
##				#}
		#if caller=='SideBar.getSidebarFilters':
		#	import pprint
		#	pprint.pprint(conditions)
		return conditions


	def _fromDateClause(self, oldest, newest, oldest_or_newest,
	                    start_date, end_date, before_after, **swallow):
		clause_operators = {'On/Before': 'smaller_or_equal',
			                'On': 'is',
			                'On/After': 'larger_or_equal'}

		if oldest_or_newest:
			## Searching by BOTH oldest and newest is kind'a hard, and the results
			## may seem a bit unclear, so we'll try to use only Newest and see how it goes
			# nah, it MIGHT be okay
			#clauses = []
			#clauses = _date_clause('oldest', clause_operators[before_after],
			#                       start_date, end_date)
			#clauses.extend(
			#    _date_clause('newest', clause_operators[before_after],
			#                 start_date, end_date))
			oldest = _date_clause('oldest', clause_operators[before_after],
			                      start_date, end_date)
			newest = _date_clause('newest', clause_operators[before_after],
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
			clauses = _date_clause(column, clause_operators[before_after],
			                       start_date, end_date)
			return clauses

	def getGuiValues(self):
		data = {}
		for k in ('start_date',
		          'end_date',
		          'oldest',
		          'newest',
		          'end_date_enable',
		          'before_after',
		          'column',
		          'oldest_or_newest'):
			widget = getattr(self.gui, 'w_'+k, None)
			if widget:
				data[k] = qth.getValue(widget)
		data['enabled'] = self.isActive()
		return data

	def appPrefs_boxGetState(self):
		return self.getGuiValues()

	def applySettings(self, settings=None):
		if not settings:
			qsettings = QtCore.QSettings(*qshot.__id__)
			settings = qsettings.value('widgets///'+self.objectName(), {})

		for k, v in settings.get('guiValues', {}).items():
			if k == 'enabled':
				self.gui.enable_filters.setChecked(v)
				self.setActive(v)
			else:
				##return values
				widget = getattr(self.gui, 'w_'+k)
				qth.setValue2(widget, v)

	def setActive(self, state):
		self.gui.widget.setEnabled(state)
		self.gui.w_before_after.setEnabled(state)
		self.gui.w_until.setEnabled(state)
		self.gui.w_until_date.setEnabled(state and self.gui.w_until.isChecked())
		qth.setValue2(self.gui.enable_filters, state)
		##layout = QtGui.QHBoxLayout(self)

	def setInactive(self, state):
		self.setActive(not state)

	def clearSelection(self, blockSignals=True):
		self.blockSignals(blockSignals)
		self.setInactive(True)
		if blockSignals:
			self.blockSignals(False)


class GalleryDateBox(VersionDateBox):
	import qshot.ui.sidebar_assetfile_date_ui as _ui_file

	def appPrefs_boxGetState(self):
		gui = self.gui
		data = {
		    'enabled':      not qth.getValue(gui.enable_filters),
		    'what':         ('file_date' if qth.getValue(gui.w_file_date)
		                     else ('date_added' if qth.getValue(gui.w_date_added) else '')),
		    'from_date':    qth.getValue(gui.w_from_date),
		    'until_date':   qth.getValue(gui.w_until_date),
		    'started':      qth.getValue(gui.w_started),
		    'finished':     qth.getValue(gui.w_finished),
		    'until':        qth.getValue(gui.w_until),
		    'before_after': qth.getValue(gui.w_before_after),
		    'started_or_finished': qth.getValue(gui.w_started_or_finished)
		}
		return data


def _date_clause(field, operator, date, date_until=None):
	if operator=='is':
		clauses = [[field, 'larger_or_equal',  str(date)+' 00:00:00']]
		if not date_until:
			clauses.append([field, 'smaller_or_equal', str(date)+' 23:59:59'])
	elif operator=='larger_or_equal':
		clauses = [[field, 'larger_or_equal',  str(date)+' 00:00:00']]
	else:
		clauses = [[field, 'smaller_or_equal', str(date)+' 23:59:59']]
	return [{'conditions': clauses, 'operator': 'all'}]