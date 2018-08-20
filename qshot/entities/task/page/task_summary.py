# 2.7
import os, time
import datetime as dt
import datetime
import qshot.icons2 as qicons

from random import randint
import qshot
from qshot.qt import QtGui, Qt, QtCore
import qshot.config as CONFIG
import qshot.configg.gui as CONFIG2
import qshot.qgrid.config as QGRID_CONFIG2
import qshot.config_tasks as config_tasks
import qshot.icons2 as qicons
import qshot.lib.timedate as timedate
import qshot.gui.datatypes
import qshot.entities.task.page.task_menu as task_menu
import qshot.entities.task.page._base_classes as _base_classes
import qshot.qgrid.delegates
import qshot.entities.prettydate as prdate
from qshot.entities.task.page.task_summary_delegate import TaskSummaryDelegate

import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)
_TIMING = qshot.loggers.TIMING_DELEGATES['task_summary']

COLORS = QGRID_CONFIG2.colors
DURATION_STR = True # 48471 deprecate Task.duration/duration_str
DONT_CREATE_IF_NO_TASK = False
THIS_WEEK = timedate.get_days_in_week()
NEXT_WEEK = timedate.get_days_in_week(offset=1)

TASK_DISPLAY = {
    'show_all_tasks': True,
    'paint_id_on_empty_tasks': True,
    'show_assigned_waiting': False,
    'show_unassigned_waiting': False,
    'show_assigned_omit': False,
    'show_unassigned_omit': False,
    'show_all_on_final': False,
    'show_time_range': True}
HIDE_WTG_ON_EMPTY_TASKS = False

import qshot.configg.gui
colorConfig = qshot.configg.gui.look['colors']['taskSummary']['gridBackground']
PAINT_DATES = False
PAINT_DAYS_REMAINING = True
PAINT_EMPTY = True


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

class TaskSummaryCell(_base_classes._base_TaskSummaryCell):
	"""
	Data class for the task summary cells that are shown in grids for Shot, Asset, etc.
	This provides a summary of the task, with status, user name, duration and deadline.

	Summary cells are rendered by ``TaskSummaryDelegate``.

	By default summary cells will only show deadlines if the start and/or due date
	is in the current week or the next, *or* the task is overdue.
	"""
	_lazy = False
	pixmaps = {}

	if qshot.loggers.annoying_logging['Model.sort']:
		_debug = qshot.loggers.register_logger(_LOGNAME+'.TaskSummaryCell')
	else:
		_debug = unicode

	def __init__(self, *args, **kwargs):
		self._html = TaskHtmlSummary()
		super(TaskSummaryCell, self).__init__(*args, **kwargs)

	def set_data(self, task=None):
		if not task:
			if not self._rowSourceData.get('tasks'):
				self.value = None
				return
		self.value = task
		self.value_sort = 'zzzzzz'
		if not task:
			return

		if task['status'] == 'wtg': # dbconfig
			# This is so stupid and should be configgable
			if task.get('link_type') == 'Sequence':
				status_icon = self.get_icon('wtg', iconOnly_ohButWhy__bugfix_blahhrgg=True)
				self.PIXMAP(status_icon)
			else:
				# paint wtg icon if we have an artist assigned, or it'll look ugly
				if task['usernames'] or HIDE_WTG_ON_EMPTY_TASKS is False:
					self.get_icon('wtg', iconOnly_ohButWhy__bugfix_blahhrgg=True)
				else:
					self.pixmap = None
		elif task['status']:
			status_icon = self.get_icon(task['status'],
						                iconOnly_ohButWhy__bugfix_blahhrgg=True)
			self.PIXMAP(status_icon)
		else:
			self.pixmap = None
		self.value_sort

		#self.set_tooltip(task) # no, lazy

	def set_tooltip(self, task):
		if not task:
			return ''
		return self._html.task_summary(task)


	def get_tooltip(self):
		#if 'tooltip' in self.__dict__ and self.tooltip:
		#	return self.tooltip
		#self.tooltip = self.set_tooltip(self.value)
		return self.set_tooltip(self.value)


	def get_sort_value(self, what, default=None):
		tm = time.time()
		_DEBUG = {'ID': self._rowSourceData.get('ID'),
				  'colName': self.colName,
				  'value': self.value,
				  'value_display': self.__dict__.get('value_display', '<NOT SET>')}
		if not self.value:
			return default
		if what=='assignees':
			what = 'usernames'
			#print self._rowSourceData['code'], self.value['usernames'], '#03kd'
			if self.value['usernames']:
				return self.value['usernames']#[0]['name']
			return default

		elif what=='status':
			status = self.value['status']
			if status in ('',None,'wtg'):
				return default
			else:
				return '%02d' % config_tasks.STATUSES[status].weight
		else:
			raise KeyError('TaskSummaryCell.get_sort_value(%s)' % what)


class TaskDetailsCell(_base_classes._base_TaskSummaryCell):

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



# ---***---///---8//22-3/3--2-3-3-*23-*3-*2/2-3/-3*-2*-1-3e/r-e/r-q34-6236-/-*/*//*/----/*-

class TaskSummaryDelegateOLD(_base_classes._base_TaskSummaryDelegate):
	_debug = qshot.loggers.register_logger(_LOGNAME+'.TaskSummaryDelegate').debug
	_cellTimeTotal = 0

	def __init__(self, *args, **kwargs):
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
		self._overdueFinalPen = QtGui.QPen(QtGui.QColor(220,50,50))
		self._darkGreenPen = QtGui.QPen(QtGui.QColor('darkgreen'))
		self._grey66 = QtGui.QColor(66,66,66)
		self._grey100 = QtGui.QColor(100,100,100)
		self._grey160 = QtGui.QColor(160,160,160)
		self._emptyCellGreen = QtGui.QColor(122,122,1)


		        #'overdueTextColor':   QtGui.QColor(250,70,70),

	def createEditor(self, parent, option, index):
		pass

	def paint(self, painter, option, index):
		'''Paints an icon on the left of the text'''

		cell = index.internalPointer().itemData[index.column()]
		r = option.rect
		tm = tm1 = time.time()
		task = cell.value
		entity_type = cell._rowSourceData['entity_type']
		_TIMING['paint-1b'] += time.time()-tm1
		tm1 = time.time()

		if not task:
			self.paintEmptyCell(painter, option, index)
			return

		_TIMING['paint-1c'] += time.time()-tm1
		tm1 = time.time()
		if cell['isGroupingRow']:
			return self.paintGroupRow(painter, option, index, cell)
		self.paintBackground(painter, option, index, cell)

		_TIMING['paint-2 paintBackground'] += time.time()-tm1
		tm1 = time.time()

		if self._paint_id_on_empty_tasks(task, painter, cell, r):
			return

		due = task.get('due_date')
		status = task.get('status')
		show_time_range = None

		if PAINT_DATES or entity_type=='Asset':
			# 48471 deprecate Task.duration/duration_str
			if DURATION_STR:
				duration = task.get('duration_str')
			else:
				duration = task.get('duration')

			if not TASK_DISPLAY['show_time_range']:
				show_time_range = True
			else:
				show_time_range = show_dates(status, task.get('start_date'), due)

		_TIMING['paint-3'] += time.time()-tm1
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

		_TIMING['paint-3'] += time.time()-tm1
		tm1 = time.time()

		#fontColor = QtGui.QColor(*COLORS['text'][1])
		#painter.setPen(fontColor.toRgb())

		name_offset = 18
		notes_new_line = 1230
		bold = False

##		grey = QtGui.QColor(120,120,120)


##		GREY = {
##			'default': (166,166,166),
##			'blue': (99,99,99),
##			'blueSelected':  (155,155,155),
##		}
##
##		if cell._rowSourceData['projectname'] == 'solan2':
##			GREY = {
##				'default': (188,188,188),
##				'blue': (200,200,200),
##				'blueSelected': (200,200,200)
##			}
		GREY = qshot.configg.gui.look['colors']['taskSummary']['textGrey']
		scheme = 'default'
		_TIMING['paint-4'] += time.time()-tm1
		tm1 = time.time()

##		if CONFIG2.PRETTY_BLUE:
##			scheme = 'blue'
##			if (option.state & QtGui.QStyle.State_Selected):
##				scheme = 'blueSelected'

		if cell.highlighted:
			grey = self._grey66

		# ---------------------------------------------------------------------
		if r.width() > 30:
			if status in ('fin','omt'):
				painter.setPen(self._greyPen)
			else:
				GREY_WTG = False
				#try:
				if status in ('wtg','rdy', '', None) and due != THIS_WEEK[1]:
					#fontColor = QtGui.QColor(*GREY)
					GREY_WTG = True
					painter.setPen(self._greyPen)
				else:
					painter.setPen(self._textPen)
##				except:
##					# TASK DATETIME SCHEMA
##					if due and status =='wtg' \
##					   and due >= dt.datetime.combine(THIS_WEEK[1], dt.datetime.min.time()):
##						#fontColor = QtGui.QColor(*GREY)
##						GREY_WTG = True
##						painter.setPen(self._greyPen)

				if not GREY_WTG:
					font = QtGui.QFont()
					font.setBold(True)
					painter.setFont(font)
					bold = True
					#fontColor = QtGui.QColor(*COLORS['text'][1])
					#painter.setPen(fontColor.toRgb())

			_TIMING['paint-5'] += time.time()-tm1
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

			_TIMING['paint-6'] += time.time()-tm1
			tm1 = time.time()
		# ---------------------------------------------------------------------

		if bold: # restore none-bold font
			font = QtGui.QFont()
			painter.setFont(font)
		_TIMING['paint-7'] += time.time()-tm1

		# draw the date
		#if (due or duration) and status not in ('fin','omt'):
		if (PAINT_DATES or entity_type=='Asset')\
		   and task.get('step') == 'block' \
		   and task['projectname']=='knutsen'\
		   and status not in ('wtg','omt',''):
			if r.width() > 30 and show_time_range or not TASK_DISPLAY['show_time_range']:
				self._paint_dates(painter, option, index, r,
								  task.get('step'), duration, status, due, cell)
		elif PAINT_DAYS_REMAINING\
			 and (status not in (None,'omt','') \
				  or task['projectname']=='olsenbanden_2016'):
			# DRAW DAYS REMAINING
			self._paint_days_remaining(painter, option, task, r)

		#painter.restore()
		self.drawGrid(painter, option, index)
		_TIMING['paint-8 grid'] += time.time()-tm1
		tm1 = time.time()
		#return True

		if task['note_count']:
			self._paintNotesIcon(task, r, notes_new_line, option, painter)
		_TIMING['paint-9 notesIcon'] += time.time()-tm1


	def paintEmptyCell(self, painter, option, index):
		self._super_paintEmptyCell(painter, option, index)
		if PAINT_EMPTY and \
		   (CONFIG.IS_DEV or os.getenv('USER', os.getenv('USERNAME'))
			in ('jo','joju','georg')):
			r = option.rect
			painter.setPen(self._emptyCellGreen)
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

	def _paintNotesIcon(self, task, r, notes_new_line, option, painter):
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
								 str(task['note_count'])+' notes')


	def _paint_id_on_empty_tasks(self, task, painter, cell, r):
		has_data = False
		# 48471 deprecate Task.duration/duration_str
		for k in ('duration_str', 'start_date', 'due_date',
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
								 str(cell.value['id']))
			return


	def _paint_days_remaining(self, painter, option, task, r):
		if _TIMING:
			tm = time.time()
		#fontColor = QtGui.QColor(150,150,150)
		pen = self._daysRemainingPen

		for k in ('bid_days','days_adjust','worked','remaining'):
			if task[k] is None:
				task[k] = 0

		if not qshot._SYLVIAS_HACK:
			BID, ADJUST, WORKED = task['bid_days'], task['days_adjust'], task['worked']
			REMAIN = task['remaining']
		else:
			if qshot._REAL_BID:
				BID, ADJUST, WORKED = task['bid_days'], task['days_adjust'], task['worked']
				REMAIN = task['remaining']
			else:
				BID, ADJUST, WORKED = (task['bid2'] or task['bid_days'],
					                   task['days_adjust'] or 0,
					                   task['worked'] or 0)
				REMAIN = BID + ADJUST - WORKED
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


##		if not NEW_TASK_STYLE:
##			value = ''
##			text2 = ''
##			if task['status'] == 'fin':
##				if WORKED:
##					value = number(WORKED, '')
##					text2 = number(WORKED, '')
##
##					if BID+ADJUST:
##						value += '\nof %s' % number(BID+ADJUST, ' days')
##						text2 += ' of %s\nworked' % number(BID+ADJUST, ' d')
##					else:
##						value += 'days worked'
##				else:
##					return
##
##				if task['remaining'] < 0:
##					pen = self._overduePen
##
##			elif WORKED>0 and task['remaining']:
##				if round(BID + ADJUST - WORKED, 2) != round(REMAIN,2):
##					value = 'BUG, PLEASE TELL JO! %s/%s' % (round(BID + ADJUST - WORKED, 2), round(REMAIN,2))
##					print value
##				else:
##					value = '%s left' % number(task['remaining'], ' d')
##					text2 = '%s' % number(WORKED)
##
##					if task['remaining'] < 0:
##						#fontColor = QtGui.QColor(250,70,70)
##						pen = self._overduePen
##					if BID or ADJUST:
##						text2 += ' of %s\nworked' % number(BID+ADJUST, ' d')
##
##					if WORKED==0:
##						text2 = ''
##
##			elif BID+ADJUST:
##				value = '{0:.1f}d assigned'.format(BID+ADJUST)
##			else:
##				return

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

			if task['remaining'] < 0:
				if task['status'] not in ('apr','wish','fin'):
					pen = self._overduePen
				else:
					self._overdueFinalPen = QtGui.QPen(QtGui.QColor(200,100,100))
					pen = self._overdueFinalPen

		painter.setPen(pen)

		offset_y = 0
		if NEW_TASK_STYLE:
			painter.drawText(r.x()+4, r.y() + 18, r.width() - 1, r.height() - 2,
						     Qt.AlignLeft | Qt.AlignTop, bid_text)
		else:
			#if task['status'] != 'fin':
			painter.drawText(r.x()+4,
						     r.y() + 18,
						     r.width() - 1,
						     30,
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



	def _paint_dates(self, painter, option, index, r, step, duration, status, due, data=None):
		if _TIMING:
			tm = time.time()
		#text = ''
		# 48471 deprecate Task.duration/duration_str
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

		datestr, icon = prdate.task_summary_pretty_date(due, '%b %d')
		if due:
			date, date_pretty = datestr.split('\n')
		else:
			date, date_pretty = '', ''

		# 48471 deprecate Task.duration/duration_str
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

		if not date_color:
			if status in ('',None,'wtg'):
				fontColor = self._grey100
			else:
				fontColor = self._grey160

	##			if due < dt.date.today()\
	##			   and data.value['status'] not in ('',None,'omt','fin','cmpt','wtg'):
	##				fontColor = QtGui.QColor(255,76,76)
	##				painter.setPen(fontColor.toRgb())
	##			else:
		painter.setPen(fontColor.toRgb())

	##			painter.drawPixmap((r.x()+5),
	##				               option.rect.y()+line_height+2, icon.getQPixmap())

		painter.drawText(r.x()+2, r.y() + line_height, r.width() - 1, r.height() - 2,
				         Qt.AlignLeft | Qt.AlignTop, date)
		painter.drawText(r.x()+2, r.y() + (line_height*2), r.width() - 1, r.height() - 2,
				         Qt.AlignLeft | Qt.AlignTop, date_pretty)

		if _TIMING:
			_TIMING['paint_dates'] += time.time()-tm
		#sourcedata = data.sourceData

	##	if data.value['link_type'] == 'Sequence':
	##		painter.drawText(r.x()+40, r.y() + line_height, r.width() - 1, r.height() - 2,
	##			             Qt.AlignLeft | Qt.AlignTop, data.value['_metadata'])

	def helpEvent(self, event):
		event



class TaskSummaryColumn(qshot.qgrid.columns.Column):
	_defaults = {
		'datatype': 'task',
		'name': 'task',
		'editable': False,
		'nicename': 'task',
		'cellClass': TaskSummaryCell,
		'cellDelegateClass': TaskSummaryDelegate,
		'cellContextMenu': task_menu.TaskSummaryMenu,
		'showMenuOnDoubleClick': True
	}


	def dataSetter(self, item, rowObjectX, colConfigX, rowDataX): # compat  - 3.0 only
		if '_tasks' not in rowDataX\
		   or not rowDataX['_tasks']:
			return self.empty

		tasks = dict((x['step'],x) for x in rowDataX['_tasks'])
		task = tasks.get(colConfigX.step)

		if not task:
			return self.empty

		if '_ICON_PIXMAP' not in task:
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
			'pixmap': task['_ICON_PIXMAP']}

		return entry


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