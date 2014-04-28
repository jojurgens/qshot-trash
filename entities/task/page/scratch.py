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
from qshot.qt import QtGui, Qt
import qshot.qgrid.config as QGRID_CONFIG2
COLORS = QGRID_CONFIG2.colors
from qshot.entities.task.page.task_cell import pretty_date
import qshot.lib.timedate as timedate
WEEK = timedate.get_days_in_week()

def is_this_week(date):
	if not date:
		return False
	return date >= WEEK[0] and date <= WEEK[1]

if 1:
	def paint(self, painter, option, index):
		data = index.internalPointer().itemData[index.column()]
		if not data.value:
			self.paintEmptyCell(painter, option, index)
			return

		painter.save()

		if data['isGroupingRow']:
			return self.paintGroupRow(painter, option, index, data)

		self.paintBackground(painter, option, index)

		if data.get('pixmap'):
			painter.drawPixmap((option.rect.left() + 2),
			                   option.rect.y()+2, data['pixmap'])

		fontColor = QtGui.QColor(*COLORS['text'][1])
		painter.setPen(fontColor.toRgb())

		r = option.rect
		name_offset = 18
		notes_new_line = 1230
		bold = False

		due = data.value.get('due_date')
		duration = data.value.get('duration')

		if r.width() > 27:
			if data.value['status'] in ('fin','omt'):
				fontColor = QtGui.QColor(120,120,120)
				painter.setPen(fontColor.toRgb())
			else:
				GREY_WTG = False
				if due and data.value['status'] =='wtg' \
				   and due >= WEEK[1]:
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
		if (due or duration) and data.value['status'] not in ('fin','omt'):
			#text = ''
			if duration:
				if duration < 1:
					duration_str = '%ih' % (duration * 8.0)
				else:
					duration_str = str(round(duration, 1)) + 'd'
					if duration_str.endswith('.0d'):
						duration_str = str(int(duration))+'d'
			else:
				duration_str = ''
##			if '.' in duration_str:
##				duration_str = str(round(duration,

			datestr, icon = pretty_date(due, '%b %d')
			if due:
				date, date_pretty = datestr.split('\n')
			else:
				date, date_pretty = '', ''

			if duration:
				#text = '%sd' % round(data.value['duration'], 1)
				if date:
					date = '%s - %s' % (duration_str, date)
				else:
					date = '%s' % duration_str

			#else:
			#	text = ''

			#date = text + ' - ' + date
			line_height = 18

			date_color = None
			if due and data.value['status'] not in ('',None,'omt','fin','cmpt'):
				if due < WEEK[0]:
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

		painter.restore()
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