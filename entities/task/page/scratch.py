import datetime as dt
##import qshot.qt.icons as qicons
##
##def set_date(self):
##	reload(timedate)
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
##
##	return self.value_display
##

from random import randint
from qshot.qt import QtGui, Qt, QtCore
import qshot.qgrid.config as QGRID_CONFIG2
COLORS = QGRID_CONFIG2.colors
from qshot.entities.task.page.task_cell import pretty_date
import qshot.lib.timedate as timedate
THIS_WEEK = timedate.get_days_in_week()
NEXT_WEEK = timedate.get_days_in_week(offset=1)

DURATION_STR = True


def is_this_week(date):
	if not date:
		return False
	try:
		return date >= THIS_WEEK[0] and date <= THIS_WEEK[1]
	except:
		# TASK DATETIME SCHEMA
		return (date >= dt.datetime.combine(THIS_WEEK[0], dt.datetime.min.time())\
		       and date <= dt.datetime.combine(THIS_WEEK[1], dt.datetime.min.time()))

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




if 1:
	def paint(self, painter, option, index, task_display_options):
		data = index.internalPointer().itemData[index.column()]
		if not data.value:
			self.paintEmptyCell(painter, option, index)
			return

		if data['isGroupingRow']:
			return self.paintGroupRow(painter, option, index, data)

		self.paintBackground(painter, option, index)

		#painter.save()

		due = data.value.get('due_date')
		status = data.value.get('status')
		if DURATION_STR:
			duration = data.value.get('duration_str')
		else:
			duration = data.value.get('duration')

		if not task_display_options['show_time_range']:
			show_time_range = True
		else:
			show_time_range = show_dates(status, data.value.get('start_date'), due)


		if not show_time_range and status == 'wtg':
			if not (task_display_options['show_assigned_waiting']\
			        and data['value']['usernames'])\
			   or (not task_display_options['show_unassigned_waiting']\
			       and not data['value']['usernames']):
				self.drawGrid(painter, option, index)
				return
		elif not show_time_range and status == 'omt':
			if not (task_display_options['show_assigned_omit']\
			        and data['value']['usernames'])\
			   or (not task_display_options['show_unassigned_omit']\
			       and not data['value']['usernames']):
				self.drawGrid(painter, option, index)
				return


		if data.get('pixmap'):
			painter.drawPixmap((option.rect.left() + 2),
			                   option.rect.y()+2, data['pixmap'])

		fontColor = QtGui.QColor(*COLORS['text'][1])
		painter.setPen(fontColor.toRgb())

		r = option.rect
		name_offset = 18
		notes_new_line = 1230
		bold = False

		if r.width() > 27:
			if status in ('fin','omt'):
				fontColor = QtGui.QColor(120,120,120)
				painter.setPen(fontColor.toRgb())
			else:
				GREY_WTG = False
				try:
					if due and status =='wtg' \
					   and due >= THIS_WEEK[1]:
						fontColor = QtGui.QColor(160,160,160)
						GREY_WTG = True
				except:
					# TASK DATETIME SCHEMA
					if due and status =='wtg' \
				       and due >= dt.datetime.combine(THIS_WEEK[1], dt.datetime.min.time()):
						fontColor = QtGui.QColor(160,160,160)
						GREY_WTG = True

				if not GREY_WTG:
					font = QtGui.QFont()
					font.setBold(True)
					painter.setFont(font)
					bold = True
					fontColor = QtGui.QColor(*COLORS['text'][1])
				painter.setPen(fontColor.toRgb())

			if r.height() < notes_new_line and data.value['note_count']:
				painter.drawText(r.x() + name_offset,
				                 r.y() + 2,
				                 r.width() - 30,
				                 r.height() - 2,
				                 Qt.AlignLeft | Qt.AlignTop,
				                 data['value']['usernames'])
			else:
				painter.drawText(r.x() + name_offset,
				                 r.y() + 2,
				                 r.width() - 6,
				                 r.height() - 2,
				                 Qt.AlignLeft | Qt.AlignTop,
				                 data['value']['usernames'])

		if bold:
			font = QtGui.QFont()
			painter.setFont(font)

		# draw the date, man
		#if (due or duration) and status not in ('fin','omt'):
		if show_time_range or not task_display_options['show_time_range']:
			_paint_dates(self, painter, option, index, r, duration, status, due)

		#painter.restore()
		self.drawGrid(painter, option, index)
		#return True

		if data.value['note_count']==666:
			#count = randint(1,10)
			fontColor = QtGui.QColor('grey')
			painter.setPen(fontColor.toRgb())
			icon_white  = r'C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\gui\resources\qshot\entities\note_10.png'
			icon_yellow = r'C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\gui\resources\qshot\entities\note_yellow_10.png'
			if data.value['note_count']['open']:
				#note_icon = QtGui.QPixmap(icon_yellow)
				#else:
				note_icon = QtGui.QPixmap(icon_white)

			if r.height() < notes_new_line:
				painter.drawPixmap((r.x()+option.rect.width() - 10),
			                       option.rect.y()+3, note_icon)

##
##				painter.drawText(r.x(),
##					             r.y() + 2,
##					             r.width() - 1,
##					             r.height() - 2,
##					             Qt.AlignRight | Qt.AlignTop,
##					             str(data.value['note_count']))
			else:
				painter.drawPixmap((r.x()+5),
			                       option.rect.y()+23, note_icon)
				painter.drawText(r.x()+name_offset,
					             r.y() + 20,
					             r.width() - 1,
					             r.height() - 2,
					             Qt.AlignLeft | Qt.AlignTop,
					             '2/'+str(data.value['note_count'])+' notes')



def _paint_dates(self, painter, option, index, r, duration, status, due):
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
	if due and status not in ('',None,'omt','fin','cmpt'):
		try:
			if due < THIS_WEEK[0]:
				# due before this week
				date_color = (255,76,76) # desaturated red
			elif is_this_week(due):
				date_color = (249,227,107)
		except:
			# TASK DATETIME SCHEMA
			if due < dt.datetime.combine(THIS_WEEK[0], dt.datetime.min.time()):
				# due before this week
				date_color = (255,76,76) # desaturated red
			elif is_this_week(due):
				date_color = (249,227,107)

	if not date_color:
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

##def paintTooltip(self, option, index, task):
##	try:
##		r = option.widget.rect
##		pos = option.widget.mapToGlobal(QtCore.QPoint(r.x(), r.y()))
##		QtGui.QToolTip.showText(pos, task, self.parent())
##	except Exception as err:
##		prinxt err