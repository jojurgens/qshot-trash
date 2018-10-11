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


import datetime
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
import qshot.qgrid2 as qgrid
import qshot.qgrid2.config as QGRID_CONFIG2
import qshot.qgrid2.columns as qgrid_columns
import qshot.qgrid2.delegates as qgrid_delegates
import qshot.qgrid2.data as qgrid_data
from qshot.qgrid2.delegates.delegates_base import TIMING


import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)
import qshot._timing


if qshot._timing.OPTIONS['tx-task_summary']:
	_TIMING = qshot._timing.MAIN_TIMING['tx-task_summary']
else:
	_TIMING = False

if qshot._timing.OPTIONS['tx_delegates-getColor']:
	TIMING_COLOR = qshot._timing.MAIN_TIMING['tx-tasksummary-getColor']
else:
	TIMING_COLOR = False

##if qshot._timing.OPTIONS['tx_delegates']:
##	TIMING_DELEGATES = qshot._timing.MAIN_TIMING['tx_delegates']
##else:
##	TIMING_DELEGATES = False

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


class TaskSummaryDelegate(qgrid_delegates.BaseDelegate):
	_log = qshot.loggers.register_logger(_LOGNAME+'.TaskSummaryDelegate')
	_stepColorTest = True
	_taskColors = {}

	def __init__(self, *args, **kwargs):
		super(TaskSummaryDelegate, self).__init__(*args, **kwargs)

		self._grey66 = QtGui.QColor(66,66,66)
		self._grey100 = QtGui.QColor(100,100,100)
		self._grey160 = QtGui.QColor(160,160,160)
		self._emptyCellGreen = QtGui.QColor(122,122,1)

		self.textColors = {
		    'sillyGeorg': QtGui.QColor(32,95,66).toRgb(),
		    'lightbg': {
		        'grey':               QtGui.QColor(255,70,70),
		        'text':               QtGui.QColor(20,20,20),
		        #'overdueTextColor':   QtGui.QColor(250,70,70),
		        'daysRemainingPen':   QtGui.QPen(QtGui.QColor(50,50,50)),
		        'errorPen':           QtGui.QPen(QtGui.QColor('red')),
		        'overduePen':         QtGui.QPen(QtGui.QColor(255,80,80)),
				'overdueFinalPen':    QtGui.QPen(QtGui.QColor(220,50,50)),
		        'darkGreenPen':       QtGui.QPen(QtGui.QColor('darkgreen')),
		    },
		    'darkbg': {
		        'grey':               QtGui.QColor(180,180,180),
		        'text':               QtGui.QColor(220,220,220),
		        'overdueTextColor':   QtGui.QColor(250,70,70),
		        'daysRemainingPen':   QtGui.QPen(QtGui.QColor(180,180,180)),
		        'errorPen':           QtGui.QPen(QtGui.QColor('yellow')),
		        'overduePen':         QtGui.QPen(QtGui.QColor(250,70,70)),
				'overdueFinalPen':    QtGui.QPen(QtGui.QColor(200,100,100)),
		        'darkGreenPen':       QtGui.QPen(QtGui.QColor('darkgreen'))
		    }
		}

	def paint(self, painter, option, index):
		'''Paints an icon on the left of the text'''
		r = option.rect
		if _TIMING:
			tm_total = tm1 = time.time()

		item, colConfig, rowSourceData, cellDataX = self.getCellDataX(index)
		task = cellDataX['value']

		STEPCOLOR = self.colorConfig(colConfig, rowSourceData)
		TEXTCOLORS = self.textColors[STEPCOLOR.textColorScheme]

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

		if self._paint_id_on_empty_tasks(task, painter, r, TEXTCOLORS):
			return

		due = task.get('due_date')
		status = task.get('status')

		if PAINT_DATES or entity_type=='Asset':
			if not TASK_DISPLAY['show_time_range']:
				show_time_range = True
			else:
				show_time_range = _showDates(status, task.get('start_date'), due)

		if _TIMING:
			_TIMING['paint-3 dates'] += time.time()-tm1
			tm1 = time.time()

		self._paintStatusIcon(cellDataX['pixmap'], r, option, painter)

		if _TIMING:
			_TIMING['paint-3b statusIcon'] += time.time()-tm1
			tm1 = time.time()

		painter.setPen(TEXTCOLORS['text'])
		name_offset = 18
		notes_new_line = 1230
		bold = False
		scheme = 'default'

		if _TIMING:
			_TIMING['paint-4'] += time.time()-tm1
			tm1 = time.time()

		# ---------------------------------------------------------------------
		# PAINT USERNAME
		if r.width() > 30:
			# Only paint icon - not name - in very narrow columns (less than 30 pixels)
			bold = self._paintUserName(status, TEXTCOLORS, painter, due, task, r, name_offset, notes_new_line)
			if bold: # restore none-bold font
				font = QtGui.QFont()
				painter.setFont(font)
			if _TIMING:
				_TIMING['paint-7'] += time.time()-tm1

		# draw the date
		##if (PAINT_DATES or entity_type=='Asset')\
		##   and task.get('step') == 'block' \
		##   and task['projectname']=='knutsen'\
		##   and status not in ('wtg','omt','fin',''):
		##	if r.width() > 30 and show_time_range or not TASK_DISPLAY['show_time_range']:
		##		self._paintDates(painter, option, index, r,
		##						  task.get('step'), status, due, cell)
		##elif PAINT_DAYS_REMAINING\
		if (status not in ('wtg','omt','',None) \
		    or task['projectname']=='olsenbanden_2016'):
			# DRAW DAYS REMAINING
			self._paintDays(painter, option, task, r, TEXTCOLORS)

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

		showNone = any([qshot.USERNAME.startswith(x)
		                for x in ['jo','martin','fredrik','georg','sylvia']])
		if PAINT_EMPTY and showNone:
			painter.setPen(self.textColors['sillyGeorg'])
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
			else:
				painter.drawPixmap((r.x()+5),
								   option.rect.y()+23, note_icon)
				painter.drawText(r.x()+name_offset,
								 r.y() + 20,
								 r.width() - 1,
								 r.height() - 2,
								 Qt.AlignLeft | Qt.AlignTop,
								 '2/'+str(task['note_count'])+' notes')

	def _paint_id_on_empty_tasks(self, task, painter, r, TEXTCOLORS):
		if CONFIG.IS_DEV:
			has_data = False
			for k in ('start_date', 'due_date',
					  'usernames', 'status', 'worked'):
				if task.get(k):
					has_data = True
					break

			if not has_data:
				if TASK_DISPLAY['paint_id_on_empty_tasks']:
					painter.setPen(TEXTCOLORS['darkGreenPen'])
					painter.drawText(r.x() + 5,
				                     r.y() + 2,
				                     r.width() - 30,
				                     r.height() - 2,
				                     Qt.AlignLeft | Qt.AlignTop,
				                     str(task['id']))

	def _paintUserName(self, status, TEXTCOLORS, painter, due, task, r, name_offset, notes_new_line):
		bold = False
		if status in ('fin','omt'):
			painter.setPen(TEXTCOLORS['grey'])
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
				painter.setPen(TEXTCOLORS['text'])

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
		                     Qt.AlignLeft | Qt.AlignTop, task['usernames'])

		if _TIMING:
			_TIMING['paint-6 username'] += time.time()-tm1
			tm1 = time.time()
		return bold

	def _paintDays(self, painter, option, task, r, TEXTCOLORS):
		if _TIMING:
			tm = time.time()
		#fontColor = QtGui.QColor(150,150,150)
		pen = TEXTCOLORS['daysRemainingPen']
		keys = ('bid_days','days_adjust','worked','remaining')
		if qshot._SYLVIAS_HACK:
			keys.append('bid2')
		for k in keys:
			if task[k] is None:
				task[k] = 0

		WHERE = 0 # debug
		if not qshot._SYLVIAS_HACK:
			BID, ADJUST, WORKED = task['bid_days'], task['days_adjust'], task['worked']
			REMAIN = task['remaining']
			WHERE = 1
		else:
			if qshot._REAL_BID:
				BID, ADJUST, WORKED = task['bid_days'], task['days_adjust'], task['worked']
				REMAIN = task['remaining']
				WHERE = 2
			else:
				BID, ADJUST, WORKED = (task['bid2'] or task['bid_days'],
					                   task['days_adjust'] or 0,
					                   task['worked'] or 0)
				REMAIN = BID + ADJUST - WORKED
				WHERE = 3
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

		if 1:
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
				result = BID + ADJUST - WORKED # oops
				if round(result, 3) != round(REMAIN, 3):
					REMAIN_ERROR = True
					taskname = task['code'],task['id']
					print("remain mismatch: bid:{BID:.1f} + adj:{ADJUST:.1f} - wor:{WORKED:.1f} = {result} (db: {REMAIN}) on {taskname}".format(**locals()))
					bid_text = 'ERROR: %s/%s' % (round(result, 3), round(REMAIN, 3))
				else:
					if result > 0:
						bid_text += '\nResult: +{0:.1f}'.format(result)
					else:
						bid_text += '\nResult: {0:.1f}'.format(result)

			# 2.7 merge
			"""
			if REMAIN < 0:
				if task['status'] not in ('apr','wish','fin'):
					pen = self._overduePen
				else:
					self._overdueFinalPen = QtGui.QPen(QtGui.QColor(200,100,100))
					pen = self._overdueFinalPen
			"""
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
	                     Qt.AlignLeft | Qt.AlignTop, bid_text)
		if _TIMING:
			_TIMING['paint_days_remaining'] += time.time()-tm

	def _paintDates(self, painter, option, index, r, step, status, due, data=None):
		if _TIMING:
			tm = time.time()

		if due:
			datestr = qgrid.formatters.date_dataSetter(due)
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
				fontColor = self._grey100
			else:
				fontColor = self._grey160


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

	def colorConfig(self, colConfigX, rowDataX):
####		#COLORS = self._colors.stepColors(refresh=True)
####		COLORS = self._colors._stepColors
####		if not COLORS:
####			# The _stepColors dict on the Colors class may have been emptied,
####			# for example by code reload
####			COLORS = self._colors.stepColors(refresh=True)
##		try:
##			# Refactoring how colors work, so disable caching for now
		COLORS = colorconf.COLORCONFIG_STEP
		if not hasattr(COLORS, '_currentSchemeFucker'):
			COLORS.loadPROJECTSPECIFIC(rowDataX['project'])

		scheme = COLORS._currentSchemeFucker
		if colConfigX.step in scheme and self._stepColorTest:
			STEPCOLOR = scheme[colConfigX.step]
		else:
			STEPCOLOR = scheme['default']
		return STEPCOLOR
##		except Exception as err:
##			self._log.exception(err)

	def getColors2019_FUCK_NO(self, painter, option, index, columnConfig,
	                          itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
		if TIMING_COLOR:
			tm_total = time.time()

##		#if self.gridColors2016['colors_updated_by_gui']:
##		#	self.cachedColors()
##		if not self._cachedColors:
##			# the contents of this is lost when running qshot.lib.refresh
##			self.cachedColors()


		HOVER = self.delegateConfig['hoverRows']\
	        and (option.state & QtGui.QStyle.State_MouseOver)
		SELECTED = option.state & QtGui.QStyle.State_Selected
		if TIMING_COLOR:
			TIMING_COLOR['option.state'][1] += time.time()-tm_total
			TIMING_COLOR['option.state'][0] += 1
			tm1 = time.time()

		STEPCOLOR = self.colorConfig(columnConfig)

		if SELECTED:
			if index.row() % 2==0:
				backgroundColor = STEPCOLOR['qbrushSelectedDark']
				if HOVER:
					backgroundColor = STEPCOLOR['qbrushSelectedHoverDark']
			else:
				backgroundColor = STEPCOLOR['qbrushSelected']
				if HOVER:
					backgroundColor = STEPCOLOR['qbrushSelectedHover']

			self.__colorWhere = 2
			if TIMING_COLOR:
				TIMING_COLOR['highlightSelectedRow'][0] += 1
				TIMING_COLOR['highlightSelectedRow'][1] += time.time()-tm1

		elif HOVER:
			#if index.row() % 2==0:
			backgroundColor = STEPCOLOR['qbrushHover']
			#else:
			#	backgroundColor = STEPCOLOR['qbrushHoverDark']
			self.__colorWhere = 8
			if TIMING_COLOR:
				TIMING_COLOR['hover'][1] += time.time()-tm1
				TIMING_COLOR['hover'][0] += 1
		else:
			# default colors
			if self.delegateConfig['alternatingRowColors']\
		       and self.__class__.__name__ != 'HtmlBoxDelegate':
				# alternating light/self.dark rows
				if index.row()%2==0:
					# dark/light are wrong!
					backgroundColor = STEPCOLOR['qbrushDarker']
					self.__colorWhere = 9
				else:
					# no alternating colors in boxView
					backgroundColor = STEPCOLOR['qbrush']
					self.__colorWhere = 10
				if TIMING_COLOR:
					TIMING_COLOR['default backgroundColor'][1] += time.time()-tm1
					TIMING_COLOR['default backgroundColor'][0] += 1
			else:
				backgroundColor = STEPCOLOR['qbrush']
				self.__colorWhere = 11

# Do all TaskSummary timing separate from the rest of delegate timing,
# since Im not certain all values are tracked the same way as in BaseDelegate.getColors2019()
##		if TIMING_DELEGATES:
##			TIMING_DELEGATES['BaseDelegate.getColors'][0] += 1
##			TIMING_DELEGATES['BaseDelegate.getColors'][1] += time.time()-tm1
##			TIMING_DELEGATES['BaseDelegate.getColors-total'][1] += time.time()-tm_total
##			TIMING_DELEGATES['BaseDelegate.getColors-total'][0] += 1

		return STEPCOLOR['textColor'], backgroundColor




"""
Always show task dates (hege request)
def _showDates(status, start_date, due_date):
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
def _showDates(status, start_date, due_date):
	if status in (None, '', 'ip','rev','apr'):
		return 1
	elif status in 'fin':
		return 0
	else:
		if (start_date, due_date) == (None, None):
			return 0
		return 1