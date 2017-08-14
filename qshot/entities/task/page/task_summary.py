# Pretty decent refactor:

"""
+-------------------------+--------+-------+-----+
|                     col |   time | calls | avg |
+-------------------------+--------+-------+-----+
|             paint_total | 12.515 |       |     |
|                 paint-5 |  5.061 |       |     |
|                 paint-4 |  3.802 |       |     |
|    paint_days_remaining |  1.772 |       |     |
|                 paint-7 |  0.925 |       |     |
|                paint-1a |    0.5 |       |     |
|                 paint-6 |  0.181 |       |     |
| paint-2 paintBackground |  0.115 |       |     |
+-------------------------+--------+-------+-----+

+-------------------------+-------+-------+-----+
|                     col |  time | calls | avg |
+-------------------------+-------+-------+-----+
|             paint_total | 1.516 |       |     |
|                paint-1a | 0.525 |       |     |
|                 paint-6 | 0.294 |       |     |
|    paint_days_remaining | 0.215 |       |     |
| paint-2 paintBackground | 0.192 |       |     |
|                 paint-5 | 0.033 |       |     |
|                 paint-7 | 0.018 |       |     |
|                 paint-4 | 0.017 |       |     |
+-------------------------+-------+-------+-----+
"""


import datetime as dt
import os, time
from random import randint
import qshot
import pprint
from qshot.qt import QtGui, Qt, QtCore
import qshot.icons2 as qicons
import qshot.config as CONFIG
import qshot.configg.gui as CONFIG2
from qshot.qt.color import Color2
import qshot.config2.color as colorconf

import qshot.config_tasks as config_tasks
import qshot.lib.timedate as timedate
if qshot.QGRID1:
	import qshot.qgrid.config as QGRID_CONFIG2
	import qshot.qgrid.columns as qgrid_columns
	import qshot.qgrid.delegates as qgrid_delegates
	import qshot.qgrid.data as qgrid_data
else:
	import qshot.qgrid2.config as QGRID_CONFIG2
	import qshot.qgrid2.columns as qgrid_columns
	import qshot.qgrid2.delegates as qgrid_delegates
	import qshot.qgrid2.data as qgrid_data
	from qshot.qgrid2.delegates_base import TIMING

import qshot.entities.prettydate as prdate

import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)
import qshot._timing
if qshot._timing.OPTIONS['task_summary']:
	_TIMING = qshot._timing.TIMING_DELEGATES['task_summary']
else:
	_TIMING = False

THIS_WEEK = timedate.get_days_in_week()
NEXT_WEEK = timedate.get_days_in_week(offset=1)
DONT_CREATE_IF_NO_TASK = False

TASK_DISPLAY = {
    'show_all_tasks': False,
    'paint_id_on_empty_tasks': True,
    'show_assigned_waiting': False,
    'show_unassigned_waiting': False,
    'show_assigned_omit': False,
    'show_unassigned_omit': False,
    'show_all_on_final': False, # not used
    'show_time_range': True}


import qshot.configg.gui
colorConfig = qshot.configg.gui.look['colors']['taskSummary']['gridBackground']
PAINT_DATES = True
PAINT_DAYS_REMAINING = True
PAINT_EMPTY = False


##import qshot.icons2 as qicons
##
##def set_date(self):
##	reloax(timedate)
##	data = self._rowSourceData.get(self._columnConfig.code)
##	self.cockValue = data and data or ''
##	self.value_sort = self.cockValue
##	if self.cockValue:
##		self.cockValue_display = '%s\n%s' %\
##		    (self.cockValue.strftime('%B %d'), timedate.pretty_day(self.cockValue))
##		if self.cockValue == dt.date.today():
##			self.pixmap = qicons.icons.calendar12.getQPixmap()
##		elif self.cockValue < dt.date.today():
##			self.pixmap = qicons.arrow.thin_left_8.getQPixmap()
##		else:
##			self.pixmap = qicons.arrow.thin_right_8.getQPixmap()
##
##	else:
##		self.cockValue_display = ''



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


##class __TaskSummaryCell(object):
##	def setCellData(self):
##		if _TIMING:
##			tm = time.time()
##		if '_tasks' not in self._rowSourceData\
##		   or not self._rowSourceData['_tasks']:
##			for k in ('value_display', 'value_edit', 'value_sort'):
##				if k in self.__dict__:
##					print Exception('TaskSummary.setCellData, you cock')
##			return
##		else:
##			tasks = dict((x['step'],x) for x in self._rowSourceData['_tasks'])
##			task = tasks.get(self._columnConfig.step)
##
##		if not task:
##			self.cockValue = None
##			self.cockValue_display = ''
##			self.value_sort = 'zzzzzz'
##			if _TIMING:
##				self._cellTime = time.time()-tm
##				self.__class__._cellTimeTotal +=  time.time()-tm
##			return
##
##		self.cockValue = task
##		self.cockValue_display = task['code']
##
##		if task['status'] == 'wtg': # dbconfig
##			# This is so stupid and should be configgable
##			if task.get('link_type') == 'Sequence':
##				status_icon = self.getStatusIcon(task['status'])
##				self.pixmap = self.PIXMAP(status_icon)
##			else:
##				self.pixmap = None
##		elif task['status']:
##			status_icon = self.getStatusIcon(task['status'])
##			self.pixmap = self.PIXMAP(status_icon)
##		else:
##			self.pixmap = None
##
##		if _TIMING:
##			tm = time.time()-tm
##			self._cellTime = tm
##			self.__class__._cellTimeTotal +=  tm
##		return self.cockValue
##
##
##	def set_tooltip(self, task):
##		if not task:
##			return ''
##		if _TIMING:
##			import qshot.apps.schedule.task_summary as summary
##			tip = summary.task_summary(task)
##			tip += '<pre>%s</pre>' % pprint.pformat(_TIMING)
##			return tip
##
##
##	def get_tooltip(self):
##		#if 'tooltip' in self.__dict__ and self.tooltip:
##		#	return self.tooltip
##		return self.set_tooltip(self.cockValue)
##
##
##	def get_sort_value(self, what, default=''):
####		if _TIMING:
####			tm = time.time()
##		_DEBUG = {'ID': self._rowSourceData.get('ID'),
##				  'colName': self.colName,
##				  'value': self.value,
##				  'value_display': self.__dict__.get('value_display', '<NOT SET>')}
##		if not self.cockValue:
##			return default
##
##		if what=='assignees':
##			what = 'usernames'
##			print self._rowSourceData['code'], self.cockValue['usernames'], '#03kd'
##			if self.cockValue['usernames']:
##				return self.cockValue['usernames']#[0]['name']
##			return default
##
##		elif what=='status':
##			# 2.6.4
##			status = self.value['status']
##			if status in ('',None,'wtg'):
##				return default
##			else:
##				return '%02d' % config_tasks.STATUSES[status].weight
##			# 3.0
##			#if self.cockValue['status']:
##			#	return '%02d' % config_tasks.STATUSES[self.cockValue['status']].weight
##	#
##			#else:
##			#	return '666' # show last
##		else:
##			raise KeyError('TaskSummaryCell.get_sort_value(%s)' % what)
##
##
####if REFACTOR2019:
####	STATUS_ICONS = config_tasks.STATUSES._icons
####	#PIXMAPS = {}
####
####	def __getCellData2019(index):
####		if _TIMING:
####			tm = time.time()
####
####		item = index.internalPointer()
####		rowObject = item.rowObject
####		rowData = rowObject._rowSourceData
####		colConfig = rowObject.LAZY[index.column()]['columnConfig']
####		#if '_delegate_task_data' not in rowData:
####		#	rowData.__dict__['_delegate_task_data']
####
####		if '_tasks' not in rowData\
####		   or not rowData['_tasks']:
####			return item, colConfig, rowData, None, None
####		#	for k in ('value_display', 'value_edit', 'value_sort'):
####		#		if k in self.__dict__:
####		#			print Exception('TaskSummary.setCellData, you cock')
####		#	return
####		#else:
####		##if '_delegate_task_data' not in rowData:
####		##	rowData.__dict__['_delegate_task_data']
####		tasks = dict((x['step'],x) for x in rowData['_tasks'])
####		task = tasks.get(colConfig.step)
####
####		if not task:
####			#if _TIMING:
####			#	self._cellTime = time.time()-tm
####			#	self.__class__._cellTimeTotal +=  time.time()-tm
####			return item, colConfig, rowData, None, None
####
####		if '_ICON_PIXMAP' not in task:
####			if task['status'] == 'wtg': # dbconfig
####				task['_ICON_PIXMAP'] = None
####			elif task['status']:
####				status_icon = STATUS_ICONS.get(task['status']).QIcon
####				task['_ICON_PIXMAP'] = status_icon
####			else:
####				task['_ICON_PIXMAP'] = None
####
####		##if _TIMING:
####		##	tm = time.time()-tm
####		##	self._cellTime = tm
####		##	self.__class__._cellTimeTotal +=  tm
####		###return self.cockValue
####		return item, colConfig, rowData, task, None

if 1:
	def __init__(self, *args, **kwargs):
		self._html = TaskHtmlSummary()
		super(TaskSummaryCell, self).__init__(*args, **kwargs)
		
	def getTooltip2019(self, task):
		tip = self._html.task_summary(task)
		if _TIMING:
			tip += '<pre>%s</pre>' % pprint.pformat(_TIMING)
		return tip


	def getSortValue2019(self, what, default=''):
##		if _TIMING:
##			tm = time.time()
		_DEBUG = {'ID': self._rowSourceData.get('ID'),
				  'colName': self.colName,
				  'value': self.value,
				  'value_display': self.__dict__.get('value_display', '<NOT SET>')}
		if not self.cockValue:
			return default

		if what=='assignees':
			what = 'usernames'
			print self._rowSourceData['code'], self.cockValue['usernames'], '#03kd'
			if self.cockValue['usernames']:
				return self.cockValue['usernames']#[0]['name']
			return default

		elif what=='status':
			# 2.6.4
			status = self.value['status']
			if status in ('',None,'wtg'):
				return default
			else:
				return '%02d' % config_tasks.STATUSES[status].weight
			# 3.0
			#if self.cockValue['status']:
			#	return '%02d' % config_tasks.STATUSES[self.cockValue['status']].weight
	#
			#else:
			#	return '666' # show last
		else:
			raise KeyError('TaskSummaryCell.get_sort_value(%s)' % what)

class TaskDetailsCell(qgrid_data.Cell):
	def set_data(self, task=None):
		step, attr = self.colName.split(':')[1].split('.')
		if not task:
			if self._rowSourceData.get('tasks') in [None,'','deferred_load']:
				self.value = None
				self.value_sort = 'zzzzzz'
				self.value_display = ''
				return
		task = [x for x in self._rowSourceData['tasks'] if x['step']==step]
		if task:
			self.value = task
			self.value_sort = task[0].get(attr, 'zzzzzz')
			self.value_display = task[0].get(attr) or ''
			if attr == 'status_changed' and self.value_display:
				self.value_grouping = self.value_display.strftime('%Y-%m-%d')
				self.value_display = self.value_display.strftime('%Y-%m-%d\n%H:%M')
			elif attr=='status_changed_by':
				self.value_display = self.value_display.capitalize()
		else:
			self.value_sort = 'zzzzzz'
			self.value_display = ''
		return self.value_display


class TaskSummaryDelegate(qgrid_delegates.BaseDelegate):
	__debug = qshot.loggers.register_logger(_LOGNAME+'.TaskSummaryDelegate').debug
	_stepColorTest = True
	_taskColors = {}

	def __init_267__(self, *args, **kwargs):
		super(TaskSummaryDelegate, self).__init__(*args, **kwargs)
		self._grey = QtGui.QColor(175,175,175)
		self._textColor = QtGui.QColor(175,175,175)
		self._textColor = QtGui.QColor(*COLORS['text'][1]) # (220, 220, 220)

		self._remainingTextColor = QtGui.QColor(150,150,150)
		self._overdueTextColor = QtGui.QColor(250,70,70)

		self._greyPen = QtGui.QPen(self._grey)
		self._textPen = QtGui.QPen(self._textColor)
		self._daysRemainingPen = QtGui.QPen(QtGui.QColor(150,150,150))
		self._overduePen = QtGui.QPen(QtGui.QColor(250,70,70))

	def __init__(self, *args, **kwargs):
		self._colors = colorconf.ColorConfig
		self._colors.stepColors()
		super(TaskSummaryDelegate, self).__init__(*args, **kwargs)
##		self._grey = self.cachedColors('grey')
##		self._textColor = self.cachedColors('font_QColor')
##		self._remainingTextColor = QtGui.QColor(150,150,150)
##		self._overdueTextColor = QtGui.QColor(250,70,70)
##
##		self._daysRemainingPen = QtGui.QPen(QtGui.QColor(150,150,150))
##		self._overduePen = QtGui.QPen(QtGui.QColor(150,150,150))
##		self._darkGreenPen = QtGui.QPen(QtGui.QColor('darkgreen'))

		self._grey = QtGui.QColor(180,180,180)
		self._textColor = self.cachedColors('font_QColor')
		self._remainingTextColor = QtGui.QColor(180,180,180)
		self._overdueTextColor = QtGui.QColor(250,70,70)

		self._daysRemainingPen = QtGui.QPen(QtGui.QColor(180,180,180))
		self._overduePen = QtGui.QPen(QtGui.QColor(180,180,180))
		self._darkGreenPen = QtGui.QPen(QtGui.QColor('darkgreen'))

		#if guiconfig3.Colors._stepStyle=='muted'
		if colorconf.SCHEME=='light':
			self._grey = QtGui.QColor(80,80,80)
			self._textColor = QtGui.QColor(20,20,20)
			self._remainingTextColor = QtGui.QColor(80,80,80)
			self._overdueTextColor = QtGui.QColor(250,70,70)

			self._daysRemainingPen = QtGui.QPen(QtGui.QColor(80,80,80))
			self._overduePen = QtGui.QPen(QtGui.QColor(80,80,80))
			self._darkGreenPen = QtGui.QPen(QtGui.QColor('darkgreen'))


##		if self._stepColorTest:
##			self._textColor = QtGui.QColor(22,22,22)
##			self._remainingTextColor = QtGui.QColor(80,80,80)
##			self._overdueTextColor = QtGui.QColor(250,70,70)


	def paint(self, painter, option, index):
		'''Paints an icon on the left of the text'''

		r = option.rect
		if _TIMING:
			tm_total = tm1 = time.time()

		item, colConfig, rowSourceData, cellDataX = self.getCellDataX(index)
		task = cellDataX['value']

		if item.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		if 'tasks' in CONFIG.DONT_PAINT_WHILE_MOUSE_DOWN\
		   and QtGui.QApplication.instance().mouseButtons() == Qt.LeftButton:
			self.paintEmptyCell(painter, option, index, colConfig, r)
			return

		if _TIMING:
			_TIMING['paint-1a getCellData'] += time.time()-tm1
			tm1 = time.time()

		if not task:
			self.paintEmptyCell(painter, option, index, colConfig, r)
			return

		entity_type = rowSourceData['entity_type']
		if _TIMING:
			_TIMING['paint-1b setCellData'] += time.time()-tm1
			tm1 = time.time()

			_TIMING['paint-1c'] += time.time()-tm1
			tm1 = time.time()

		self.paintBackground(painter, option, index, colConfig)

		if _TIMING:
			_TIMING['paint-2 paintBackground'] += time.time()-tm1
			tm1 = time.time()

		if self._paint_id_on_empty_tasks(task, painter, r):
			return

		due = task.get('due_date')
		status = task.get('status')

		if PAINT_DATES or entity_type=='Asset':
			if not TASK_DISPLAY['show_time_range']:
				show_time_range = True
			else:
				show_time_range = show_dates(status, task.get('start_date'), due)

		if _TIMING:
			_TIMING['paint-3 dates'] += time.time()-tm1
			tm1 = time.time()

		# BUG #37371 Task display options are broken (show_all_tasks etc)
		"""
##		if not TASK_DISPLAY['show_all_tasks']:
##			if not show_time_range and status == 'wtg':
##				if not (TASK_DISPLAY['show_assigned_waiting']\
##						and cell['cockValue']['usernames'])\
##				   or (not TASK_DISPLAY['show_unassigned_waiting']\
##					   and not cell['cockValue']['usernames']):
##					self.drawGrid(painter, option, index)
##					return
##			elif not show_time_range and status == 'omt':
##				if not (TASK_DISPLAY['show_assigned_omit']\
##						and cell['cockValue']['usernames'])\
##				   or (not TASK_DISPLAY['show_unassigned_omit']\
##					   and not cell['cockValue']['usernames']):
##					self.drawGrid(painter, option, index)
##					return
		"""

		self._paintStatusIcon(cellDataX['pixmap'], r, option, painter)

		if _TIMING:
			_TIMING['paint-3b statusIcon'] += time.time()-tm1
			tm1 = time.time()

		painter.setPen(self._textColor)
		name_offset = 18
		notes_new_line = 1230
		bold = False
		scheme = 'default'

		if _TIMING:
			_TIMING['paint-4'] += time.time()-tm1
			tm1 = time.time()

		if r.width() > 30:
			if status in ('fin','omt'):
				painter.setPen(self._grey)
			else:
				GREY_WTG = False
				try:
					if status in ('wtg','rdy', '', None) and due != THIS_WEEK[1]:
						GREY_WTG = True
				except:
					# TASK DATETIME SCHEMA
					if due and status =='wtg' \
					   and due >= dt.datetime.combine(THIS_WEEK[1], dt.datetime.min.time()):
						GREY_WTG = True

				if not GREY_WTG:
					font = QtGui.QFont()
					font.setBold(True)
					painter.setFont(font)
					bold = True
					painter.setPen(self._textColor)

			if _TIMING:
				_TIMING['paint-5'] += time.time()-tm1
				tm1 = time.time()

			has_notes = True if task['note_count'] else False
			h = r.height()
			if task['step'] == 'shoot'\
			   and task['usernames']\
			   and h > 30:
				# on Shoot tasks, draw animator and dop on separate lines
				splat = task['usernames'].split(', ')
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
			else:
				_x = r.x() + name_offset
				_y = r.y() + 2
				_w = r.width() - name_offset - 4
				_h = h - 2
				if h < notes_new_line and has_notes:
					_w = r.width() - 30
				painter.drawText(_x, _y, _w, _h,
								 Qt.AlignLeft | Qt.AlignTop,
								 task['usernames'])

			if _TIMING:
				_TIMING['paint-6 username'] += time.time()-tm1
				tm1 = time.time()

		if bold: # restore none-bold font
			font = QtGui.QFont()
			painter.setFont(font)
		if _TIMING:
			_TIMING['paint-7'] += time.time()-tm1

		# draw the date
		if (PAINT_DATES or entity_type=='Asset')\
		   and task.get('step') == 'block' \
		   and task['projectname']=='knutsen'\
		   and status not in ('wtg','omt','fin',''):
			if r.width() > 30 and show_time_range or not TASK_DISPLAY['show_time_range']:
				self._paint_dates(painter, option, index, r,
								  task.get('step'), status, due, cell)
		elif PAINT_DAYS_REMAINING\
			 and (status not in ('wtg','omt','',None) \
				  or task['projectname']=='olsenbanden_2016'):
			# DRAW DAYS REMAINING
			self._paint_days_remaining(painter, option, task, r)

		if _TIMING:
			tm1 = time.time()

		self.drawGrid(painter, option, index, colConfig)

		if _TIMING:
			_TIMING['paint-8 grid'] += time.time()-tm1
			tm1 = time.time()
		#return True

		if task['note_count']:
			self._paint_notes_icon(task, r, notes_new_line, option, painter)
		if _TIMING:
			_TIMING['paint-9 notesIcon'] += time.time()-tm1

		tm1 = time.time()
		if _TIMING:
			_TIMING['paint_total'] += time.time()-tm_total


	def paintEmptyCell(self, painter, option, index, columnConfig, r):
		fontColor, backgroundColor = self.getColors2019(painter, option, index, columnConfig)
		painter.fillRect(option.rect, backgroundColor)

		if PAINT_EMPTY and \
	       (CONFIG.IS_DEV or qshot.USERNAME in ('jo','joju','georg')):
			painter.setPen(self.cachedColors('sillyGeorg'))
			painter.drawText(r.x() + 5,
		                     r.y() + 2,
		                     r.width() - 30,
		                     r.height() - 2,
		                     Qt.AlignLeft | Qt.AlignTop,
		                     'None')
		self.drawGrid(painter, option, index, columnConfig)


	def _paintStatusIcon(self, pixmap, r, option, painter):
		if pixmap:
			if r.width() > 30:
				painter.drawPixmap((option.rect.left() + 2),
								   option.rect.y()+2, pixmap)
			else:
				# draw icon centered
				painter.drawPixmap((option.rect.left() + 6),
								   option.rect.y()+2, pixmap)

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

	def _paint_id_on_empty_tasks(self, task, painter, r):
		if CONFIG.IS_DEV:
			has_data = False
			for k in ('start_date', 'due_date',
					  'usernames', 'status', 'worked'):
				if task.get(k):
					has_data = True
					break

			if not has_data:
				if TASK_DISPLAY['paint_id_on_empty_tasks']:
					painter.setPen(self._darkGreenPen)
					painter.drawText(r.x() + 5,
				                     r.y() + 2,
				                     r.width() - 30,
				                     r.height() - 2,
				                     Qt.AlignLeft | Qt.AlignTop,
				                     str(task['id']))


	def _paint_days_remaining(self, painter, option, task, r):
		if _TIMING:
			tm = time.time()
		#fontColor = QtGui.QColor(150,150,150)
		pen = self._daysRemainingPen

		for k in ('bid_days','days_adjust','worked','remaining'):
			if task[k] is None:
				task[k] = 0

		BID, ADJUST, WORKED = task['bid_days'], task['days_adjust'], task['worked']
		REMAIN = task['remaining']
		#if BID + ADJUST != REMAIN:
		#	print task['code'], 'remain', REMAIN, BID + ADJUST

		#NEW_TASK_STYLE = qshot.USERNAME in ('arnfinn','jonas.ny','jo','joju')\
		#    or qshot.HOSTNAME in ('stasjon68','qbrick')
		NEW_TASK_STYLE = True
		more_text = ''
		text2 = ''
		def number(value, suffix='', prefix=''):
			if ('{0:.1f}'.format(value)).endswith('.0'):
				text = str(int(value))
			else:
				text = '{0:.1f}'.format(value)
				if value < 10:
					text = '{0:.1f}'.format(value)
				else:
					text = str(int(value))
			return text + suffix


		if not NEW_TASK_STYLE:
			value = ''
			text2 = ''
			if task['status'] == 'fin':
				if WORKED:
					value = number(WORKED, '')
					text2 = number(WORKED, '')

					if BID+ADJUST:
						value += '\nof %s' % number(BID+ADJUST, ' days')
						text2 += ' of %s\nworked' % number(BID+ADJUST, ' d')
					else:
						value += 'days worked'
				else:
					return

				if task['remaining'] < 0:
					pen = self._overduePen

			elif WORKED>0 and task['remaining']:
				if round(BID + ADJUST - WORKED, 2) != round(REMAIN,2):
					value = 'BUG, PLEASE TELL JO! %s/%s' % (round(BID + ADJUST - WORKED, 2), round(REMAIN,2))
					print value
				else:
					value = '%s left' % number(task['remaining'], ' d')
					text2 = '%s' % number(WORKED)

					if task['remaining'] < 0:
						#fontColor = QtGui.QColor(250,70,70)
						pen = self._overduePen
					if BID or ADJUST:
						text2 += ' of %s\nworked' % number(BID+ADJUST, ' d')

					if WORKED==0:
						text2 = ''

			elif BID+ADJUST:
				value = '{0:.1f}d assigned'.format(BID+ADJUST)
			else:
				return

		if NEW_TASK_STYLE:
			bid_text = ''
			if BID:
				bid_text += 'Bid: {0:.1f}'.format(BID)
			else:
				BID = 0
			if ADJUST:
				bid_text += '\nAdjust: {0:.1f}'.format(ADJUST)
			else:
				ADJUST = 0
			if WORKED:
				bid_text += '\nWork: {0:.1f}'.format(WORKED)
			else:
				WORKED = 0
			if BID and WORKED:
				result = BID-ADJUST-WORKED
				if result > 0:
					bid_text += '\nResult: +{0:.1f}'.format(result)
				else:
					bid_text += '\nResult: {0:.1f}'.format(result)

			if task['remaining'] < 0 and task['status'] not in ('apr','wish','fin'):
				pen = self._overduePen


		painter.setPen(pen)

		offset_y = 0
		if NEW_TASK_STYLE:
			painter.drawText(r.x()+4,
			                 r.y() + 18,
			                 r.width() - 6,
			                 r.height() - 18,
			                 Qt.AlignLeft | Qt.AlignTop, bid_text)
		else:
			#if task['status'] != 'fin':
			painter.drawText(r.x()+4,
		                     r.y() + 18,
		                     r.width() - 3,
		                     r.height() - 18,
		                     Qt.AlignLeft | Qt.AlignTop, text2)
			offset_y = 20

##		fontColor = QtGui.QColor(1,250,1)
##		painter.setPen(fontColor.toRgb())
##
##		painter.drawText(r.x()+4,
##		                 r.y() + offset_y + 18,
##		                 r.width() - 1,
##		                 r.height() - offset_y - 18,
##		                 Qt.AlignLeft | Qt.AlignTop, text2)
##
##		#painter.drawText(r.x()+4, r.y() + 18, r.width() - 1, r.height() - 2,
##		#                 Qt.AlignLeft | Qt.AlignTop, more_text)
		if _TIMING:
			_TIMING['paint_days_remaining'] += time.time()-tm


	def _paint_dates(self, painter, option, index, r, step, status, due, data=None):
		if _TIMING:
			tm = time.time()

		if due:
			datestr = prdate.dataSetter(due)
		else:
			datestr = ''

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

		if not date_color:
			if status in ('',None,'wtg'):
				date_color = (100,100,100)
			else:
				date_color = (160,160,160)


		##if due < dt.date.today()\
		##   and data.cockValue['status'] not in ('',None,'omt','fin','cmpt','wtg'):
		##	fontColor = QtGui.QColor(255,76,76)
		##	painter.setPen(fontColor.toRgb())
		##else:
		fontColor = QtGui.QColor(*date_color)
		painter.setPen(fontColor.toRgb())

		##painter.drawPixmap((r.x()+5),
		##	               option.rect.y()+line_height+2, icon.getQPixmap())

		painter.drawText(r.x()+2, r.y() + line_height, r.width() - 1, r.height() - 2,
				         Qt.AlignLeft | Qt.AlignTop, datestr)

		if _TIMING:
			_TIMING['paint_dates'] += time.time()-tm

		##if data.cockValue['link_type'] == 'Sequence':
		##	painter.drawText(r.x()+40, r.y() + line_height, r.width() - 1, r.height() - 2,
		##		             Qt.AlignLeft | Qt.AlignTop, data.cockValue['_metadata'])



	def createEditor(self, parent, option, index):
		pass


	def getColors2019(self, painter, option, index, columnConfig,
	                  itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
		if TIMING:
			tm_total = time.time()
		#if self.gridColors2016['colors_updated_by_gui']:
		#	self.cachedColors()
		if not self._cachedColors:
			# the contents of this is lost when running qshot.lib.refresh
			self.cachedColors()

		#COLORS = self._colors.stepColors(refresh=True)
		COLORS = self._colors._stepColors
		if not COLORS:
			# The _stepColors dict on the Colors class may have been emptied,
			# for example by code reload
			COLORS = self._colors.stepColors(refresh=True)

		if columnConfig.step in COLORS and self._stepColorTest:
			COLORS = COLORS[columnConfig.step]
		else:
			COLORS = COLORS['default']

		if TIMING:
			tm1 = time.time()
		HOVER = self.delegateConfig['hoverRows']\
	        and (option.state & QtGui.QStyle.State_MouseOver)
		SELECTED = option.state & QtGui.QStyle.State_Selected
		if TIMING:
			TIMING['getColors']['option.state'][1] += time.time()-tm1
			TIMING['getColors']['option.state'][0] += 1
			tm1 = time.time()

		if SELECTED:
			if index.row() % 2==0:
				backgroundColor = COLORS['qbrushSelectedDark']
				if HOVER:
					backgroundColor = COLORS['qbrushSelectedHoverDark']
			else:
				backgroundColor = COLORS['qbrushSelected']
				if HOVER:
					backgroundColor = COLORS['qbrushSelectedHover']

			self.__colorWhere = 2
			if TIMING:
				TIMING['getColors']['highlightSelectedRow'][0] += 1
				TIMING['getColors']['highlightSelectedRow'][1] += time.time()-tm1


		elif HOVER:
			#if index.row() % 2==0:
			backgroundColor = COLORS['qbrushHover']
			#else:
			#	backgroundColor = COLORS['qbrushHoverDark']
			self.__colorWhere = 8
			if TIMING:
				TIMING['getColors']['hover'][1] += time.time()-tm1
				TIMING['getColors']['hover'][0] += 1
		else:
			# default colors
			if self.delegateConfig['alternatingRowColors']\
		       and self.__class__.__name__ != 'HtmlBoxDelegate':
				# alternating light/self.dark rows
				if index.row()%2==0:
					# dark/light are wrong!
					backgroundColor = COLORS['qbrushDarker']
					self.__colorWhere = 9
				else:
					# no alternating colors in boxView
					backgroundColor = COLORS['qbrush']
					self.__colorWhere = 10
				if TIMING:
					TIMING['getColors']['default backgroundColor'][1] += time.time()-tm1
					TIMING['getColors']['default backgroundColor'][0] += 1
			else:
				backgroundColor = COLORS['qbrush']
				self.__colorWhere = 11

		if TIMING:
			TIMING['BaseDelegate.getColors'][0] += 1
			TIMING['BaseDelegate.getColors'][1] += time.time()-tm1
			TIMING['BaseDelegate.getColors-total'][1] += time.time()-tm_total
			TIMING['BaseDelegate.getColors-total'][0] += 1

		return self._cachedColors['fontColor'], backgroundColor


	def cachedColors(self, color=''):
		colors = super(TaskSummaryDelegate, self).cachedColors()
		#self._taskColors = {}
		if not self._taskColors:
			grey = qshot.configg.gui.look['colors']['taskSummary']['textGrey']
			self._taskColors['grey']          = QtGui.QColor(*grey).toRgb()
			self._taskColors['font_QColor']   = QtGui.QColor(222,222,222).toRgb()
			self._taskColors['sillyGeorg']    = QtGui.QColor(32,95,66).toRgb()
			self._taskColors['daysRemaining'] = QtGui.QColor(150,150,150).toRgb()
		self._cachedColors.update(self._taskColors)
		if color:
			return colors[color]
		return colors



class TaskSummaryColumn(qgrid_columns.Column):
	def __init__(self, step, **kwargs):
		import task_menu
		self._defaults = {
			'datatype': 'task',
			'editable': False,
			#'cellClass': TaskSummaryCell,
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

		self.STATUS_ICONS = config_tasks.STATUSES._icons

	def dataSetter(self, item, rowObjectX, colConfigX, rowDataX): # compat  - 3.0 only
		if '_tasks' not in rowDataX\
		   or not rowDataX['_tasks']:
			return self._emptyPlaceholder

		tasks = dict((x['step'],x) for x in rowDataX['_tasks'])
		task = tasks.get(colConfigX.step)

		if not task:
			##print 'No Task', rowDataX['code'], colConfigX.step
			return self._emptyPlaceholder

		if '_ICON_PIXMAP' not in task \
		   or task['_ICON_STATUS'] != task['status']:
			task['_ICON_STATUS'] = task['status']
			if task['status'] == 'wtg': # dbconfig
				task['_ICON_PIXMAP'] = None
			elif task['status']:
				status_icon = self.STATUS_ICONS.get(task['status']).QPixmap
				task['_ICON_PIXMAP'] = status_icon
			else:
				task['_ICON_PIXMAP'] = None

		entry = {
			'value': task,
			'display': str(task),
			'group': 'none',
			#'sort': 'zzzzz',
			'pixmap': task['_ICON_PIXMAP'],
		    'hello':   'afawg3qw35t'}

		return entry

	# NEW SORT
	def sortSetter(self, sortConfig, cellData): # compat  - 3.0 only
		tm = time.time()
		#_DEBUG = {'ID': self._rowSourceData.get('ID'),
		#          'colName': self.colName,
		#          'value': self.value,
		#          'value_display': self.__dict__.get('value_display', '<NOT SET>')}
		if not cellData['value']:
			return 'zzzZZZzzz'
		what = sortConfig.get('taskSort', 'assignees')
		if what=='assignees':
			#what = 'usernames'
			#print self._rowSourceData['code'], cellData['value']['usernames'], '#03kd'
			if cellData['value']['usernames']:
				return cellData['value']['usernames']#[0]['name']
			return 'zzzZZZzzz'

		elif what=='status':
			status = cellData['value']['status']
			if status in ('',None,'wtg'):
				return 'zzzZZZzzz'
			else:
				return '%02d' % config_tasks.STATUSES[status].weight
		else:
			raise KeyError('TaskSummaryCell.get_sort_value(%s)' % what)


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



from qshot import Path
import qshot.ui.icons.qrc
import qshot.qgrid.delegates_scratch as delegates_scratch
import qshot.configg.step_status_config as stepstatconf
import qshot.reader2 as read
	# Must put html in separate file, due to bug in WingIde's that makes the app extremely slow at times
import qshot.entities.task.page.ui.task_summary_html as crap

class TaskHtmlSummary(object):
	def task_summary(self, task, webpage=False):
		if '_metadata' not in task:
			task.update(read._fetch_more_taskdata(task['id']))
		if 'metadata' not in task:
			if task['_metadata']:
				try:
					task['metadata'] = eval(task['_metadata']) # security risk, woohoo
				except:
					print 'EVAL METADATA FAIL'
					print task['_metadata']
					task['metadata'] = None
			else:
				task['metadata'] = None

		data = task.copy()

		if data['start_date']:
			datestr, icon = prdate.task_cell_pretty_date1(data['start_date'], '%b %d')
			datestr = datestr.replace('\n', '`br^')
			data['start_date_pretty'] = datestr
		else:
			data['start_date_pretty'] = ''

		if data['due_date']:
			datestr, icon = prdate.task_cell_pretty_date1(data['due_date'], '%b %d')
			datestr = datestr.replace('\n', '`br^')
			data['due_date_pretty'] = datestr
		else:
			data['due_date_pretty'] = ''

		if data['status_changed']:
			#statchanged = prdate.task_cell_pretty_date1(data['status_changed'], '%b %d')[0].replace('\n','<br>')
			data['status_changed_str'] = data['status_changed'].strftime('%b %d, %Y')
			if data['status_changed_by']:
				data['status_changed_str'] += '<br>by %s' % data['status_changed_by']
		elif data['status_changed_by']:
			data['status_changed_str'] += data['status_changed_by']
		else:
			data['status_changed_str'] = ''

		# 48471 deprecate Task.duration/duration_str
		data['duration_str'] = data.get('duration_str') or ''
		data.update(delegates_scratch.TAGS)

		data['status_icon'] = qicons.getStatusIcon(data['status'], webpage)
		data['status_name'] = config_tasks.STATUSES.get(data['status']).name
		#data['updated_by_str'] = data['updated_by_str'].capitalize()

		html = ''

		if data['projectname'] in ('knutsen', 'solan2', 'elias'): # dbconfig for this
			html = self._create_entry(task, data, delegates_scratch, webpage)
		else:
			# standard tooltip
			if not any([data[x] for x in ('_metadata','duration','bid_days','start_date','due_date')]):
				html = crap.TASK_SUMMARY_BASIC
				if 'qshot-dev' in __file__:
					html += '`font color=grey^#agg66`/font^'
			else:
				html = crap.TASK_SUMMARY
				if 'qshot-dev' in __file__:
					html += '`font color=grey^#agg41`/font^'

	##	<tr>{tdr}{f}Last Update: {/f}</td><td> {updated_by_str} / {updated_at}</td></tr>
	##	from qshot.lib.helpers import str_plural
	##	if CONFIG.IS_DEV:
	##		html = html.split('</table>')
	##		html = html[0] + ('<tr>{tdr}{f}Id: {/f}</td><td> {id}</td></tr></table>'
	##		                  '<tr>{tdr}{f}Code: {/f}</td><td> {code}</td></tr></table>')

		status_rows = []
		if not webpage:
			#html = html.replace('Status', data['code'])#.replace('Due Date', 'First Due Date')
	##		if isinstance(data['_metadata'], basestring): data['_metadata'] = task['_metadata'] = eval(task['_metadata'])

			# I *think* this gives us rows per status of finished shots and percentage - believe this is only for sequence page
			if isinstance(data['_metadata'], list)\
			   and len(data['_metadata'])>1:
				for status, shot_count, frames, percent in data['_metadata']:
					status_name = config_tasks.STATUSES.get(status).name
					status_icon = qicons.getStatusIcon(status, webpage)
					shotsss = 'shot' + ('s' if shot_count>1 else '')
					percent = int(percent)

					status_rows.append(crap.TASK_STATUS_ROW.format(**locals()))

		if status_rows:
			statuses = '`table^'+' '.join(status_rows)+'`/table^'
	##		try:
	##			html += statuses + '<table border="0">' + html.split('-->')[1]
	##		except:
	##			#print 'Splitting tooltip html on Solan sequence error'
			html += '`hr>' + statuses

		tooltip = html.format(**data)
		tooltip = tooltip.replace('`','<').replace('^','>')
		if 'qshot-dev' in __file__:
			import cgi
			tooltip =  '%s<pre>%s</pre>' % (tooltip, cgi.escape(tooltip))
		return tooltip

	def _create_entry(self, task, data, delegates_scratch, webpage=False):
		html = """
			`table border="0"^`!-- e3d2r1 --^
			        %s `b^%s`/b^
			        `tr^`td style="width: 66px" align=right^{f}Artist: {/f}`/td^`td^ {usernames}`/td^`/tr^
			        `tr^`td style="width: 66px" align=right^{f}Status: {/f}`/td^`td^ {status_icon} {status_name} `/td^`/tr^
		""" % (stepstatconf.get_step_icon(task['step']), task['code'])
		if task.get('asset_id') and data['projectname'] in ('knutsen', 'solan2',): # dbconfig
			# no fancy Tripletex summary stuff on assets
			return html

		entry = data['metadata']
		if entry is None:
			import qshot.sql.helpers as sqh
			data2 = sqh.execute('SELECT _metadata FROM Task WHERE id=%i' % task['id'])
			if data2[0]['_metadata']:
				entry = data['_metadata'] = eval(data2[0]['_metadata'])
			else:
				entry = data['_metadata'] = -1

		if entry is not None:
			if isinstance(entry, int):
				# ADD ROLLBAR WARNING
				return ''
			if not isinstance(entry, list) and entry not in (None,-1):
				if not entry.get('summary'):
					return ''
				# additional scheduling data - only on some shits
				entry = entry.copy()

				entry['worked']         = task['worked']
				entry['status_changed_str'] = self.prettydate(task['status_changed'])
				if task['status_changed_by']:
					entry['status_changed_str'] += '<br>by %s' % task['status_changed_by']

				if 'days' in entry: # maybe not on assets?
					entry['actual_days'] = len(entry['days'])
					entry['start']       = self.prettydate(entry['days'][0]['date'])
					entry['end']         = self.prettydate(entry['days'][-1]['date'])
				else:
					entry['actual_days'] = entry['start'] = entry['end'] = ''
				entry.update(delegates_scratch.TAGS)

				html += crap.TASK_OINKA_BOINKA.format(**entry)

				if len(entry['summary'])>1:
					html += '`tr^{tdr}{f}All Artists:{/f}`/td^`td^'
					for summ in entry['summary']:
						html += '{user} ({days} days)`br^'.format(**summ)
		if 'qshot-dev' in __file__:
			html += '`font color=grey^#eff2t`/font^'
		html += '`/table^'
		return html


	def prettydate(self, text):
		if isinstance(text, dt.date):
			# Python is stupid: date ha no `to datetime` method
			text = dt.datetime.combine(text, dt.datetime.min.time())
			return text.strftime('%b %d, %Y')
		if isinstance(text, dt.datetime):
			return text.strftime('%b %d, %Y')
		elif text:
			date = dt.datetime.strptime(text, '%Y-%m-%d')
			return date.strftime('%b %d, %Y')
		return ''

	def write_html(self, projectname, steps):
		from qshot.sql.model import Task
		all_tasks = Task.find(Task.sequence_id!=None,
				              Task.projectname==projectname)
		all_tasks = [t.extract() for t in all_tasks]
		tasks = {}
		for t in all_tasks:
			if 'cache_anim' in t['code']:
				seq,step = t['code'].split('_')[0], 'cache_anim'
			else:
				try:
					seq,step = t['code'].split('_')
				except:
					seq,step = t['code'].split('_')[0], '???'


			tasks.setdefault(seq, {})
			tasks[seq][step] = t

		HTML = [crap.TASK_HOOOOOBA]

		for seq in sorted(tasks.keys()):
			HTML.append('<tr>')
			for step in steps:
				task = tasks[seq].get(step)
				HTML.append('<td valign=top style="border: 1px solid rgb(188,188,188); padding:2px">')
				if task:
					HTML.append(task_summary(task, True))
				HTML.append('</td>')
			HTML.append('</tr>')
		HTML.append('</table>')

		HTML = '\n'.join(HTML)
		HTML = HTML.replace('`','<').replace('^','>')
		Path(r'c:\qvisten_pipeline\task_summary_%s.html'%projectname).write(HTML)

##if __name__=='__main__':
##	write_html('elias', ('layout','block','anim','sim','light','comp'))
##	#write_html('solan2',  ('shoot','cleanup','vfx','comp'))