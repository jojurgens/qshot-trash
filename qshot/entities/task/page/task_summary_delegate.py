from __future__ import print_function
import os, time, sys
import datetime
import datetime as dt
from random import randint

import qshot
from qshot import qgrid
from qshot import constants as c
from qshot.qt import QtGui, Qt, QtCore
import qshot.icons2 as qicons
import qshot.config as CONFIG
import qshot.qt.style as qtstyle
import qshot.lib.timedate as timedate
import qshot.qt.style.colors as qtstylecolors


from qshot import loggers

import qshot.core._timing
_TIMING = qshot.core._timing.MAIN_TIMING['tx-task_summary']

THIS_WEEK = timedate.get_days_in_week()
NEXT_WEEK = timedate.get_days_in_week(offset=1)
DONT_CREATE_IF_NO_TASK = False

TASK_DISPLAY = {
    'show_all_tasks': False,
    'paint_id_on_empty_tasks': qshot.DEBUGMODE,
    'show_assigned_waiting': False,
    'show_unassigned_waiting': False,
    'show_assigned_omit': False,
    'show_unassigned_omit': False,
    'show_all_on_final': False, # not used
    'show_time_range': True,
    'always_show_days': True
}

PAINT_DATES = False
PAINT_DAYS_REMAINING = True
PAINT_EMPTY = False
NARROW_COLUMN_SHOW_USERNAME = True
NARROW_COLUMN_MAX = 40

class TaskSummaryDelegate(qgrid.delegates.BaseDelegate):
	_log = loggers.getLogger(__name__+'.TaskSummaryDelegate')
	_stepColorTest = True
	_taskColors = {}

	def __init__(self, *args, **kwargs):
		super(TaskSummaryDelegate, self).__init__(*args, **kwargs)

		self._grey66 = QtGui.QColor(66,66,66)
		self._grey100 = QtGui.QColor(100,100,100)
		self._grey160 = QtGui.QColor(160,160,160)
		self._emptyCellGreen = QtGui.QColor(122,122,1)

		color = lambda x: qshot.qt.color.Color2(x).QColor
		cl = qtstylecolors.taskSummary
		self.textColors = {
		    'sillyGeorg': QtGui.QColor(32,95,66).toRgb(),
			'grey':               color(cl.grey),
			'greyPen':            QtGui.QPen(color(cl.grey)),
			'text':               color(cl.text),
			'textPen':            QtGui.QPen(color(cl.text)),
			#'overdueTextColor':   QtGui.QColor(250,70,70),
			'bidDaysPen':         QtGui.QPen(color(cl.bidDays)),
			'errorPen':           QtGui.QPen(color(cl.error)),
			'overduePen':         QtGui.QPen(color(cl.overdue)),
			'overdueFinalPen':    QtGui.QPen(color(cl.overdueFinal)),
			'darkGreenPen':       QtGui.QPen(color(cl.darkGreen))

		}

	def paint(self, painter, option, index):
		'''Paints an icon on the left of the text'''
		r = option.rect
		tm_total = tm1 = time.time()

		item, colConfig, rowSourceData, cellDataX = self.getCellDataX(index)
		task = cellDataX['value']

		TEXTCOLORS = self.textColors

		if item.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		if not task:
			self.paintEmptyCell(painter, option, index, colConfig, r)
			return

		self.paintBackground(painter, option, index, colConfig)
		if self._paint_id_on_empty_tasks(task, painter, r, TEXTCOLORS):
			return

		self._paintStatusIcon(cellDataX['pixmap'], r, option, painter)

		painter.setPen(TEXTCOLORS['text'])
		name_offset = 18
		notes_new_line = 1230
		bold = False

		# ---------------------------------------------------------------------
		# PAINT USERNAME
		##if r.width() > NARROW_COLUMN_MAX:
		#	# Only paint icon - not name - in very narrow columns (less than 30 pixels)
		bold = self._paintUserName(
			task.get('status'), painter,
			None, task, r, name_offset, notes_new_line
		)
		if bold: # restore none-bold font
			font = QtGui.QFont()
			painter.setFont(font)

		# PAINT DAYS (bid, adjust, etc)
		if (TASK_DISPLAY['always_show_days']
		    or status not in ('wtg', 'omt', '', None)):
			self._paintDays(painter, option, task, r, TEXTCOLORS)

		self.drawGrid(painter, option, index, colConfig)

		if task.get('note_count'):
			self._paint_notes_icon(task, r, notes_new_line, option, painter, name_offset)

	def paintEmptyCell(self, painter, option, index, columnConfig, r):
		fontColor, backgroundColor = self.getColors2019(painter, option, index, columnConfig)
		painter.fillRect(option.rect, backgroundColor)

		if PAINT_EMPTY and qshot.DEBUGMODE:
			painter.setPen(self.textColors['sillyGeorg'])
			painter.drawText(r.x() + 5,
		                     r.y() + 2,
		                     r.width() - 30,
		                     r.height() - 2,
		                     Qt.AlignLeft|Qt.AlignTop, 'No Task')
		self.drawGrid(painter, option, index, columnConfig)

	def _paintStatusIcon(self, pixmap, r, option, painter):
		if pixmap:
			##if r.width() > 30:
			painter.drawPixmap(
				option.rect.left() + 2,
				option.rect.y() + 2,
				pixmap
			)
			##else:
			##	# draw icon centered
			##	painter.drawPixmap((option.rect.left() + 6),
			##					   option.rect.y()+2, pixmap)

	def _paint_notes_icon(self, task, r, notes_new_line, option, painter, name_offset):
		if task['note_count']['open']:
			if task['note_count']['open_todo']:
				note_icon = qicons.qshot.note_yellow_10.getQPixmap()
			else:
				note_icon = qicons.qshot.note_10.getQPixmap()

			if r.height() < notes_new_line:
				painter.drawPixmap((r.x()+option.rect.width() - 9),
								   option.rect.y()+3, note_icon)
			else:
				painter.drawPixmap((r.x()+5),
								   option.rect.y()+23, note_icon)
				painter.drawText(r.x()+name_offset,
								 r.y() + 20,
								 r.width() - 1,
								 r.height() - 2,
								 Qt.AlignLeft|Qt.AlignTop,
								 '2/'+str(task['note_count'])+' notes')

	def _paint_id_on_empty_tasks(self, task, painter, r, TEXTCOLORS):
		if TASK_DISPLAY['paint_id_on_empty_tasks']:
			has_data = False
			for k in ('start_date', 'due_date',
					  'usernames', 'status', c.TASK_OLDWORKED, c.TASK_WORKED):
				if task.get(k):
					has_data = True
					break

			if not has_data:
				painter.setPen(TEXTCOLORS['darkGreenPen'])
				painter.drawText(r.x()+5, r.y()+2, r.width()-30, r.height()-2,
								 Qt.AlignLeft|Qt.AlignTop, str(task['id']))

	def _paintUserName(self, status, painter, due, task, r, name_offset, notes_new_line):
		bold = False
		w, h = r.width(), r.height()

		if status in ('fin','omt') or w < 30:
			painter.setPen(self.textColors['greyPen'])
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

			if not GREY_WTG and w > 30:
				font = QtGui.QFont()
				font.setBold(True)
				painter.setFont(font)
				bold = True
				painter.setPen(self.textColors['textPen'])

		has_notes = True if task.get('note_count') else False

		if task['step'] == 'shoot' and task['usernames'] and h > 30:
			# on Shoot tasks, draw animator and dop on separate lines
			splat = task['usernames'].split(', ')
			painter.drawText(r.x() + name_offset,
		                     r.y() + 2,
		                     r.width() - [2,30][has_notes],
		                     r.y() + 20,
		                     Qt.AlignLeft|Qt.AlignTop, splat[0])
			if len(splat)>1:
				painter.drawText(r.x() + name_offset,
			                     r.y() + 22,
			                     r.width() - 2,
			                     r.y() + 40,
			                     Qt.AlignLeft|Qt.AlignTop, splat[1])
		elif w <= NARROW_COLUMN_MAX:
			if not NARROW_COLUMN_SHOW_USERNAME:
				return
			_x = r.x() + 2
			_y = r.y() + 18
			_w = r.width() - 2
			_h = h - 2
			#if h < notes_new_line and has_notes:
			#	_w = r.width() - 30
			if task['usernames']:
				whatever = {
					'Johan b.': 'jb',
					'Joachim B.': 'jch',
					'Johannes': 'jgu',
					'Jo': 'jju',
					'Emil.n': 'emln',
					'Emilie.h': 'emih',
					'Kristian.k': 'kari',
					'Kristina.k': 'kama',
				}
				if task['usernames'] in whatever:
					name = whatever[task['usernames']]
				else:
					if task['usernames'].endswith('.'):
						name = task['usernames'][:-1]
					else:
						name = task['usernames']

					if '.' in name:
						name = name.split('.')
					else:
						name = name.split(' ')
					name = [x for x in name if x]

					if len(name)>1:
						name = (name[0][0] + name[1][0]).lower()
					else:
						name = name[0].lower()


				painter.drawText(
					_x, _y, _w, _h,
					Qt.AlignLeft|Qt.AlignTop, name
				)

		else:
			_x = r.x() + name_offset
			_y = r.y() + 2
			_w = r.width() - name_offset - 4
			_h = h - 2
			if h < notes_new_line and has_notes:
				_w = r.width() - 30
			painter.drawText(_x, _y, _w, _h,
		                     Qt.AlignLeft|Qt.AlignTop, task['usernames'])
		return bold

	def _paintDays(self, painter, option, task, r, TEXTCOLORS):
		"""
		This code is a bucket of evil, due to the change from Tripletex to Qore
		for logging hours in 2021. We need to display data from Tripletex on
		older projects, from Triplete AND Qore on Kardemommeby, and then from
		Qore only on newer projects.
		"""
		if r.width() <= NARROW_COLUMN_MAX:
			return
		pen = TEXTCOLORS['bidDaysPen']
		for k in ('bid_days','days_adjust',
				  c.TASK_OLDWORKED, c.TASK_OLDREMAIN,
				  c.TASK_WORKED, c.TASK_REMAIN):

			# BUG: When creating new tasks, TaskEntity is returned rather than
			# just a dict. And certain virtual hour logging related columns are
			# only included on tasks when fetcing with readers. doesn't really
			# matter though - the task won't have any hours logged since it's new!
			if task.get(k) is None:
				task[k] = 0

		BID, ADJUST, WORKED, REMAIN = (task['bid_days'],
									   task['days_adjust'],
									   task[c.TASK_OLDWORKED],
									   task[c.TASK_OLDREMAIN])

		WORKED = task[c.TASK_WORKED]
		REMAIN = task[c.TASK_REMAIN]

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

		REMAIN_ERROR = False
		if BID and WORKED:
			# check for some very old bug, probably gone by now
			# No, it's NOT - Tasks with days_adjust show correctly in Task Summary but not in Task grid
			result = BID + ADJUST - WORKED # oops
			##stupid_decimals = round(result, 2) - round(REMAIN, 2)
			##if qshot.DEV2022 and 0 and stupid_decimals > 0.1 or stupid_decimals < -0.1:
			##	REMAIN_ERROR = True
			##	taskname = task['code'],task['id']
			##	print("remain mismatch: bid:{BID:.1f} + adj:{ADJUST:.1f} - wor:{WORKED:.1f} = {result} (db: {REMAIN}) on {taskname}".format(**locals()))
			##	bid_text = 'ERROR: %s/%s' % (round(result, 1), round(REMAIN, 1))
			##else:
			if result > 0:
				bid_text += '\nResult: +{0:.1f}'.format(REMAIN)
			else:
				bid_text += '\nResult: {0:.1f}'.format(REMAIN)

		if REMAIN_ERROR:
			pen =  TEXTCOLORS['errorPen']
		elif REMAIN < 0:
			if task['status'] in ('apr','wish','fin'):
				pen = TEXTCOLORS['overdueFinalPen']
			else:
				pen = TEXTCOLORS['overduePen']

		painter.setPen(pen)

		offset_y = 0
		painter.drawText(r.x()+4,
	                     r.y() + 18,
	                     r.width() - 6,
	                     r.height() - 18,
	                     Qt.AlignLeft|Qt.AlignTop, bid_text)

	# Deprecated method for painting start and end dates on tasks - 3d6c90f520ff3f1e9e836409f51d8689c545ac93

	def createEditor(self, parent, option, index):
		pass
