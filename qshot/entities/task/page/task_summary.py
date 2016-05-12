import datetime as dt
import os, time
from random import randint
import qshot
from qshot.qt import QtGui, Qt, QtCore
import qshot.icons2 as qicons
import qshot.config as CONFIG
import qshot.configg.gui as CONFIG2
import qshot.config_tasks as config_tasks
import qshot.lib.timedate as timedate
if qshot.QGRID1:
	import qshot.qgrid.config as QGRID_CONFIG2
	import qshot.qgrid.columns as qgrid_columns
	import qshot.qgrid.delegates as qgrid_delegates

import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)
TIMING = qshot.loggers.TIMING_DELEGATES['task_summary']
THIS_WEEK = timedate.get_days_in_week()
NEXT_WEEK = timedate.get_days_in_week(offset=1)
DURATION_STR = True
DONT_CREATE_IF_NO_TASK = False

TASK_DISPLAY = {
        'show_all_tasks': False,
        'show_assigned_waiting': False,
        'show_unassigned_waiting': False,
        'show_assigned_omit': False,
        'show_unassigned_omit': False,
        'show_time_range': True}

##import qshot.icons2 as qicons
##
##def set_date(self):
##	reloax(timedate)
##	data = self._rowSourceData.get(self._columnConfig.code)
##	self.value = data and data or ''
##	self.value_sort = self.value
##	if self.value:
##		self.value_display = '%s\n%s' %\
##		    (self.value.strftime('%B %d'), timedate.pretty_day(self.value))
##		if self.value == dt.date.today():
##			self.pixmap = qicons.icons.calendar12.getQPixmap()
##		elif self.value < dt.date.today():
##			self.pixmap = qicons.arrow.thin_left_8.getQPixmap()
##		else:
##			self.pixmap = qicons.arrow.thin_right_8.getQPixmap()
##
##	else:
##		self.value_display = ''



def is_this_week(date):
	if not date:
		return False
	try:
		return date >= THIS_WEEK[0] and date <= THIS_WEEK[1]
	except:
		# TASK DATETIME SCHEMA
		return (date >= dt.datetime.combine(THIS_WEEK[0], dt.datetime.min.time())\
		       and date <= dt.datetime.combine(THIS_WEEK[1], dt.datetime.min.time()))
"""
hege says ALWAYS SHOW

Always show task dates (hege request)
def show_dates(status, start_date, due_date):
	'''Returns True task is in progress OR given start and/or due dates are
	no later than the week after the current one.'''
	if status in ('ip','rev','apr'):
		return True
	elif status=='fin':
		return False
	else:
		if (start_date, due_date) == (None, None):
			return False
		elif start_date is None:
			return due_date <= NEXT_WEEK[1]
		elif due_date is None:
			start_date <= NEXT_WEEK[1]
		else:
			return start_date <= NEXT_WEEK[1] or due_date <= NEXT_WEEK[1]
"""
# hege says ALWAYS SHOW
def show_dates(status, start_date, due_date):
	if status in (None, '', 'ip','rev','apr'):
		return 1
	elif status in 'fin':
		return 0
	else:
		if (start_date, due_date) == (None, None):
			return 0
		return 1

if 1:
	import qshot.configg.gui
	colorConfig = qshot.configg.gui.look['colors']['taskSummary']['gridBackground']
	PAINT_DATES = False
	PAINT_DAYS_REMAINING = True
	PAINT_EMPTY = False


import qshot.gui.datatypes.status
class TaskSummaryCell(qshot.gui.datatypes.status.StatusCell):
	# todo: Don't think anything else inherits from qshot.gui.datatypes.status.StatusCell
	"""
	Data class for the task summary cells that are shown in grids for Shot, Asset, etc.
	This provides a summary of the task, with status, user name, duration and deadline.

	Summary cells are rendered by ``TaskSummaryDelegate``.

	By default summary cells will only show deadlines if the start and/or due date
	is in the current week or the next, *or* the task is overdue.
	"""
	_setDataForSorting = False
	_cellTimeTotal = 0

	if qshot.loggers.annoying_logging['Model.sort']:
		__debug = qshot.loggers.register_logger(_LOGNAME+'.TaskSummaryCell')
	else:
		__debug = unicode

	def __init__(self, *args, **kwargs):
		super(TaskSummaryCell, self).__init__(*args, **kwargs)
		tasks = self._rowSourceData.get('tasks')
		if not tasks:
			return

		"""
		Tasks are usually loaded separately, after the main entities.
		If entity.tasks is set to 'deferred_load', that means we're still waiting
		for the task data to arrive.
		"""
		if tasks and tasks != 'deferred_load':
			step = self._columnConfig.step
			tasks_by_step = dict((t['step'], t) for t in tasks)
			task = tasks_by_step.get(step)
			self.value = task
			self.setCellData(task)


	def setCellData(self, task=None):
		tm = time.time()
		if not task: # injectColumn passes Task
			if qshot.QGRID_ENTITY: # fastgrid
				if '_tasks' not in self._rowSourceData:
					self.value = None
					return
				# fastgrid//
			else:
				if not self._rowSourceData['tasks']:
					self.value = None
					return
		self.value = task
		if CONFIG.FASTGRID:
			if 	task:
				self.__dict__['value_display'] = task['code']
			else:
				self.__dict__['value_display'] = 'no shitfuck'
				return
		elif task:
			self.value_display = task['code']
		else:
			return

		if task['projectname'] in ('solan2','hakkebakke') \
		   and task['status'] == 'wtg':
			self.pixmap = None
		elif task['status']:
			status_icon = self.getStatusIcon(task['status'])
			self.pixmap = self.PIXMAP(status_icon)
		else:
			self.pixmap = None

		self._cellTime = time.time()-tm
		self.__class__._cellTimeTotal +=  time.time()-tm

##		TIMING['setCellData_calls'] += 1
##		TIMING['setCellData'] += self._cellTime


	def set_tooltip(self, task):
		if not task:
			return ''
		import qshot.apps.schedule.task_summary as summary
		return summary.task_summary(task)


	def get_tooltip(self):
		#if 'tooltip' in self.__dict__ and self.tooltip:
		#	return self.tooltip
		return self.set_tooltip(self.value)

	#def _setFontColor(self, painter, *args):


	def get_sort_value(self, what, default=''):
		tm = time.time()
		if not self.value:
			return default

		if what=='assignees':
			what = 'usernames'
			print self._rowSourceData['code'], self.value['usernames'], '#03kd'
			if self.value['usernames']:
				return self.value['usernames']#[0]['name']
			return default

		elif what=='status':
			if self.value['status']:
				return '%02d' % config_tasks.STATUSES[self.value['status']].weight
			else:
				return '666' # show last
		else:
			raise KeyError('TaskSummaryCell.get_sort_value(%s)' % what)



class TaskSummaryDelegate(qgrid_delegates.BaseDelegate):
	__debug = qshot.loggers.register_logger(_LOGNAME+'.TaskSummaryDelegate').debug

	_colors = {
	    'grey': None,
	    'fontQColor': None
	}
	def __init__(self, *args, **kwargs):
		super(TaskSummaryDelegate, self).__init__(*args, **kwargs)
		if not self._colors['grey']:
			grey = qshot.configg.gui.look['colors']['taskSummary']['textGrey']
			self._colors['grey']          = QtGui.QColor(*grey).toRgb()
			self._colors['fontQColor']    = self._CACHED_COLORS['fontQColor'].toRgb()
			self._colors['sillyGeorg']    = QtGui.QColor(32,95,66).toRgb()
			self._colors['daysRemaining'] = QtGui.QColor(150,150,150).toRgb()

	def createEditor(self, parent, option, index):
		self.__debug('')
		return

	def paint(self, painter, option, index):
		'''Paints an icon on the left of the text'''
		r = option.rect
		tm = tm1 = time.time()
		cell = self.getData(index, True)
		if cell.isGroupingRow:
			return self.paintGroupRow(painter, option, index, cell)


		task = cell.value
		entity_type = cell._rowSourceData['entity_type']
		TIMING['paint-1b'] += time.time()-tm1
		tm1 = time.time()

		if not task:
			self.paintEmptyCell(painter, option, index, cell, r)
			return

		TIMING['paint-1c'] += time.time()-tm1
		tm1 = time.time()

		self.paintBackground(painter, option, index, cell)

		TIMING['paint-2 paintBackground'] += time.time()-tm1
		tm1 = time.time()

		if self._paint_id_on_empty_tasks(task, painter, cell, r):
			return

		due = task.get('due_date')
		status = task.get('status')

		if PAINT_DATES or entity_type=='Asset':
			if DURATION_STR:
				duration = task.get('duration_str')
			else:
				duration = task.get('duration')

			if not TASK_DISPLAY['show_time_range']:
				show_time_range = True
			else:
				show_time_range = show_dates(status, task.get('start_date'), due)

		TIMING['paint-3'] += time.time()-tm1
		tm1 = time.time()

		# BUG #37371 Task display options are broken (show_all_tasks etc)
		"""
##		if not TASK_DISPLAY['show_all_tasks']:
##			if not show_time_range and status == 'wtg':
##				if not (TASK_DISPLAY['show_assigned_waiting']\
##						and cell['value']['usernames'])\
##				   or (not TASK_DISPLAY['show_unassigned_waiting']\
##					   and not cell['value']['usernames']):
##					self.drawGrid(painter, option, index)
##					return
##			elif not show_time_range and status == 'omt':
##				if not (TASK_DISPLAY['show_assigned_omit']\
##						and cell['value']['usernames'])\
##				   or (not TASK_DISPLAY['show_unassigned_omit']\
##					   and not cell['value']['usernames']):
##					self.drawGrid(painter, option, index)
##					return
		"""

		self._paintStatusIcon(cell, r, option, painter)

		TIMING['paint-3'] += time.time()-tm1
		tm1 = time.time()

		painter.setPen(self._CACHED_COLORS['fontColor'])
		name_offset = 18
		notes_new_line = 1230
		bold = False
		scheme = 'default'

		TIMING['paint-4'] += time.time()-tm1
		tm1 = time.time()

		if r.width() > 30:
			if status in ('fin','omt'):
				painter.setPen(self._colors['grey'])
			else:
				GREY_WTG = False
				try:
					if status in ('wtg','rdy', '', None) and due != THIS_WEEK[1]:
						fontColor = self._colors['grey']
						GREY_WTG = True
				except:
					# TASK DATETIME SCHEMA
					if due and status =='wtg' \
					   and due >= dt.datetime.combine(THIS_WEEK[1], dt.datetime.min.time()):
						fontColor = self._colors['grey']
						GREY_WTG = True

				if not GREY_WTG:
					font = QtGui.QFont()
					font.setBold(True)
					painter.setFont(font)
					bold = True
					painter.setPen(self._colors['fontQColor'])


			TIMING['paint-5'] += time.time()-tm1
			tm1 = time.time()

			has_notes = True if task['note_count'] else False
			if cell['value']['step'] == 'shoot'\
			   and cell['value']['usernames']\
			   and r.height() > 30:
				splat = cell['value']['usernames'].split(', ')
				painter.drawText(r.x() + name_offset,
								 r.y() + 2,
								 r.width() - [2,30][has_notes],
								 r.y() + 20,
								 Qt.AlignLeft | Qt.AlignTop,
								 splat[0])
				if len(splat)>1:
					painter.drawText(r.x() + name_offset,
									 r.y() + 22,
									 r.width() - 2,
									 r.y() + 40,
									 Qt.AlignLeft | Qt.AlignTop,
									 splat[1])
			elif r.height() < notes_new_line and has_notes:
				painter.drawText(r.x() + name_offset,
								 r.y() + 2,
								 r.width() - 30,
								 r.height() - 2,
								 Qt.AlignLeft | Qt.AlignTop,
								 cell['value']['usernames'])
			else:
				painter.drawText(r.x() + name_offset,
								 r.y() + 2,
								 r.width() - 6,
								 r.height() - 2,
								 Qt.AlignLeft | Qt.AlignTop,
								 cell['value']['usernames'])

			TIMING['paint-6'] += time.time()-tm1
			tm1 = time.time()

		if bold: # restore none-bold font
			font = QtGui.QFont()
			painter.setFont(font)
		TIMING['paint-7'] += time.time()-tm1

		# draw the date
		#if (due or duration) and status not in ('fin','omt'):
		if (PAINT_DATES or entity_type=='Asset')\
		   and task.get('step') == 'block' \
		   and task['projectname']=='knutsen'\
		   and status not in ('wtg','omt','fin',''):
			if r.width() > 30 and show_time_range or not TASK_DISPLAY['show_time_range']:
				self._paint_dates(painter, option, index, r,
				                  task.get('step'), duration, status, due, cell)
		elif PAINT_DAYS_REMAINING:
			self._paint_days_remaining(painter, option, task, r)

		tm1 = time.time()

		#painter.restore()
		self.drawGrid(painter, option, index)
		TIMING['paint-8 grid'] += time.time()-tm1
		tm1 = time.time()
		#return True

		if task['note_count']:
			self._paint_notes_icon(task, r, notes_new_line, option, painter)
		TIMING['paint-9 notesIcon'] += time.time()-tm1

		tm1 = time.time()
		TIMING['paint_total'] += time.time()-tm

	def paintEmptyCell(self, painter, option, index, cell, r):
		super(TaskSummaryDelegate, self).paintEmptyCell(painter, option, index, cell)
		if PAINT_EMPTY and \
	       (CONFIG.IS_DEV or os.getenv('USER', os.getenv('USERNAME'))
	        in ('jo','joju','georg')):
			painter.setPen(self._colors['sillyGeorg'])
			painter.drawText(r.x() + 5,
		                     r.y() + 2,
		                     r.width() - 30,
		                     r.height() - 2,
		                     Qt.AlignLeft | Qt.AlignTop,
		                     'None')

	def _paintStatusIcon(self, cell, r, option, painter):
			if cell.get('pixmap'):
				if r.width() > 30:
					painter.drawPixmap((option.rect.left() + 2),
									   option.rect.y()+2, cell['pixmap'])
				else:
					# draw icon centered
					painter.drawPixmap((option.rect.left() + 6),
									   option.rect.y()+2, cell['pixmap'])

	def _paint_notes_icon(self, task, r, notes_new_line, option, painter):
		#count = randint(1,10)
		#fontColor = QtGui.QColor('grey')
		#painter.setPen(fontColor.toRgb())
		if task['note_count']['open']:
			if task['note_count']['open_todo']:
				note_icon = qicons.qshot.note_yellow_10.getQPixmap()
			else:
				note_icon = qicons.qshot.note_10.getQPixmap()


			if r.height() < notes_new_line:
				painter.drawPixmap((r.x()+option.rect.width() - 9),
			                       option.rect.y()+3, note_icon)

##
##				painter.drawText(r.x(),
##					             r.y() + 2,
##					             r.width() - 1,
##					             r.height() - 2,
##					             Qt.AlignRight | Qt.AlignTop,
##					             str(task['note_count']))
			else:
				painter.drawPixmap((r.x()+5),
			                       option.rect.y()+23, note_icon)
				painter.drawText(r.x()+name_offset,
			                     r.y() + 20,
			                     r.width() - 1,
			                     r.height() - 2,
			                     Qt.AlignLeft | Qt.AlignTop,
			                     '2/'+str(task['note_count'])+' notes')

	def _paint_id_on_empty_tasks(self, task, painter, cell, r):
		if CONFIG.IS_DEV:
			has_data = False
			for k in ('duration_str', 'start_date', 'due_date',
		              'usernames', 'status', 'worked'):
				if task.get(k):
					has_data = True
					break

			if not has_data:
				painter.setPen(QtGui.QColor(122,122,1).toRgb())
				painter.drawText(r.x() + 5,
			                     r.y() + 2,
			                     r.width() - 30,
			                     r.height() - 2,
			                     Qt.AlignLeft | Qt.AlignTop,
			                     str(cell['value']['id']))
				return True


	def _paint_days_remaining(self, painter, option, task, r):
		tm = time.time()
		if task['remaining'] is not None:
			value = str(task['remaining'])
			what = 'left'
		elif task['bid_days']:
			value = str(task['bid_days'])
			what = 'assigned'
		else:
			return
		if value.endswith('.0'):
			value = value[:-2]

		painter.setPen(self._colors['daysRemaining'])

		painter.drawText(r.x()+4, r.y() + 18, r.width() - 1, r.height() - 2,
	                     Qt.AlignLeft | Qt.AlignTop, '%sd %s'%(value,what))
		TIMING['paint_days_remaining'] += time.time()-tm


	def _paint_dates(self, painter, option, index, r, step, duration, status, due, data=None):
		tm = time.time()
		#text = ''
	##	if not DURATION_STR:
	##		if duration:
	##			if duration < 1:
	##				duration = '%ih' % (duration * 8.0)
	##			else:
	##				duration = str(round(duration, 1)) + 'd'
	##				if duration.endswith('.0d'):
	##					duration = str(int(duration))+'d'
	##		else:
	##			duration = ''
	##			##			if '.' in duration:
	##			##				duration = str(round(duration,

		datestr, icon = pretty_date(due, '%b %d')
		if due:
			date, date_pretty = datestr.split('\n')
		else:
			date, date_pretty = '', ''

	##	if DURATION_STR:
	##		if duration:
	##			#text = '%sd' % round(data.value['duration'], 1)
	##			if date:
	##				date = '%s - %s' % (date, duration)
	##			else:
	##				date = '%s' % duration
	##
	##	else:
	##		if duration:
	##			#text = '%sd' % round(data.value['duration'], 1)
	##			if date:
	##				date = '%s - %s' % (duration, date)
	##			else:
	##				date = '%s' % duration

		#else:
		#	text = ''

		#date = text + ' - ' + date
		line_height = 18

		date_color = None
		DUE_BEFORE = {
	        'default': (255,76,76),
	        'blue': (255,76,76),
	        'blueSelected': (255,111,111),
	    }
		DUE_NOW = {
	        'default': (249,227,107),
	        'blue': (249,227,107),
	        'blueSelected': (255,255,1)
	    }

		scheme = 'default'
		DATE_RED = (255,76,76)
		if CONFIG2.PRETTY_BLUE:
			scheme = 'blue'
			if (option.state & QtGui.QStyle.State_Selected):
				scheme = 'blueSelected'

		if due and status not in ('omt','fin','cmpt'):
			try:
				if due < THIS_WEEK[0]:
					# due before this week
					date_color = DUE_BEFORE[scheme]
				elif is_this_week(due):
					date_color = DUE_NOW[scheme]
			except:
				# TASK DATETIME SCHEMA
				if due < dt.datetime.combine(THIS_WEEK[0], dt.datetime.min.time()):
					# due before this week
					date_color = DUE_BEFORE[scheme]
				elif is_this_week(due):
					date_color = DUE_NOW[scheme]
		elif due:
			date_color

		if not date_color or step=='breakdown':
			if status in ('',None,'wtg'):
				date_color = (100,100,100)
			else:
				date_color = (160,160,160)


	##			if due < dt.date.today()\
	##			   and data.value['status'] not in ('',None,'omt','fin','cmpt','wtg'):
	##				fontColor = QtGui.QColor(255,76,76)
	##				painter.setPen(fontColor.toRgb())
	##			else:
		fontColor = QtGui.QColor(*date_color)
		painter.setPen(fontColor.toRgb())

	##			painter.drawPixmap((r.x()+5),
	##				               option.rect.y()+line_height+2, icon.getQPixmap())

		painter.drawText(r.x()+2, r.y() + line_height, r.width() - 1, r.height() - 2,
	                     Qt.AlignLeft | Qt.AlignTop, date)
		painter.drawText(r.x()+2, r.y() + (line_height*2), r.width() - 1, r.height() - 2,
	                     Qt.AlignLeft | Qt.AlignTop, date_pretty)

		TIMING['paint_dates'] += time.time()-tm
		#sourcedata = data.sourceData

##	if data.value['link_type'] == 'Sequence':
##		painter.drawText(r.x()+40, r.y() + line_height, r.width() - 1, r.height() - 2,
##			             Qt.AlignLeft | Qt.AlignTop, data.value['_metadata'])


##def paintTooltip(self, option, index, task):
##	try:
##		r = option.widget.rect
##		pos = option.widget.mapToGlobal(QtCore.QPoint(r.x(), r.y()))
##		QtGui.QToolTip.showText(pos, task, self.parent())
##	except Exception as err:
##		prinxt err

##def set_breakdown_date(rows):
##	import datetime.datetime as dt
##	self.signal_set_task_multiple_values.emit(values)



def _build_datewidget(self):
	import qshot.entities.task.page.task_menu as task_menu # avoid circular

	def on_set_date(x):
		self.close()
		self.emit_signal(None, None, x)
	submenu = QtGui.QMenu(self)
	submenu.setTitle("Dates")
	submenu.setIcon(qicons.view.calendar.getQIcon())
	self.addMenu(submenu)

	if self.data['entity_type']=='Task':
		self.form = task_menu.Ui_Form(submenu, **self.data)
	elif self.columnConfig.step=='breakdown':

		try:
			kwargs = dict((str(k), v) for k,v in self.data.items())
			self.form = task_menu.Ui_Form__SOLAN_BREAKDOWN(submenu, **kwargs)
		except:
			print 'Failed to build breakdown date widget'
	else:
		#start_date, due_date = None, None

		if len(self.selected)==1:
			step = self.columnConfig.step
			try:
				tasks = [t for t in self.data['tasks'] if t['step']==step]
			except:
				print 'fastgrid entity not dict error'
				tasks = [t for t in self.data._tasks if t['step']==step]

			if tasks:
				#	start_date, due_date = tasks[0]['start_date'], tasks[0]['due_date'],
				data = dict((str(k),v) for k, v in tasks[0].items())
				self.form = task_menu.Ui_Form(submenu, **data)
			else:
				self.form = task_menu.Ui_Form(submenu)
				submenu.setDisabled(True)
		else:
			self.form = task_menu.Ui_Form(submenu)
		# todo: assert that tasks exist, dim if not

	if self.first.sourcedata['projectname'] == 'solan2':
		self.form.startDateLabel.hide()
		self.form.f_start_date.hide()
		self.form.deadlineLabel.setText('Shoot Date')
		self.form.f_due_date.setDisplayFormat(QtGui.QApplication.translate("Form", "MMM d, yyyy", None, QtGui.QApplication.UnicodeUTF8))

	self.form.signal_set_task_multiple_values.connect(on_set_date)
	#self.form.signal_set_task_multiple_values.connect(lambda x: self.close())

	wac=QtGui.QWidgetAction(submenu)
	wac.setDefaultWidget(self.form)
	submenu.addAction(wac)
	self.parent_menu.addSeparator()


def pretty_date(date, date_format='%B %d'):
	if not date:
		return '', None
	# TASK DATETIME SCHEMA
	try:
		date_display = '%s\n%s' %\
			    (date.strftime(date_format), timedate.pretty_day(date))
		if date == dt.date.today():
			icon = qicons.icons.calendar12
		elif date < dt.date.today():
			icon = qicons.arrow.thin_left_8
		elif date:
			icon = qicons.arrow.thin_right_8
	except:
		date_display = '%s\n%s' %\
			    (date.strftime(date_format), timedate.pretty_day(date))
		if date == dt.datetime.today():
			icon = qicons.icons.calendar12
		elif date < dt.datetime.today():
			icon = qicons.arrow.thin_left_8
		elif date:
			icon = qicons.arrow.thin_right_8

	return date_display, icon



class TaskSummaryColumn(qgrid_columns.Column):
	def __init__(self, step, **kwargs):
		import task_menu
		self._defaults = {
		    'datatype': 'task',
		    'editable': False,
		    'cellClass': TaskSummaryCell,
		    'cellDelegateClass': TaskSummaryDelegate,
		    'cellContextMenu': task_menu.TaskSummaryMenu,
		    'showMenuOnDoubleClick': True
		}
		kwargs.pop('width',None)
		super(TaskSummaryColumn, self).__init__(code = 'task:'+step.code,
		                                        name = 'task:'+step.code,
		                                        nicename = step.name,
		                                        step = step.code,
		                                        hidden = kwargs.pop('hidden', step.substep),
		                                        columnGroup = ['Tasks','SubTasks'][step.substep],
		                                        width = [60,30][step.substep],
				                                **kwargs)
		stepdata = step.__dict__.copy()
		del(stepdata['code'], stepdata['name'])
		self.update(stepdata)
		self.update(kwargs)
		self.width = [60,30][step.substep]

