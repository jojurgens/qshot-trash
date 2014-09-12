#!/usr/bin/python
# -*- coding: utf-8-*-
import time
import datetime as dt

# ------------------------------------------------------------------------------
# set sys.path
import imp, os,sys
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

from qshot.qt import QtGui,QtCore,Qt
from qshot.qt.QtGui import QWidget,QVBoxLayout,QHBoxLayout,QLabel,QSpacerItem,QColor
from qshot.qt.widgets.separator import Separator
import qshot.configg.gui as config_gui
import qshot.icons2 as qicons2

WEEKS = range(1,45)
UNITS = range(1,12)
DAY_LABEL_HEIGHT = 30
BOX_HEIGHT = 65
WEEKDAYS = ('Monday','Tuesday','Wednesday','Thursday','Friday','Saturday')


DAYS = {}
monday = dt.datetime(2014, 9, 1, 0, 0)
for i in range(44):
	weeknum = monday.isocalendar()[1]
	days_in_week = [monday + dt.timedelta(days=i) for i in range(7)]

	for d in days_in_week:
		DAYS[d] = {'week_real': weeknum,
	               'week_schedule': weeknum-35,
		           'days_in_week': days_in_week,
		           'name': d.strftime('%A'),
	               'date': d}
	monday = days_in_week[-1] + dt.timedelta(days=1)

days_by_week = {}
for d in DAYS.values():
	days_by_week.setdefault(d['week_schedule'],{})
	days_by_week[d['week_schedule']][d['name']] = d

def nada(*things):
	for thing in things:
		thing.setContentsMargins(0,0,0,0)
		try:
			thing.setSpacing(0)
		except:
			pass


class ScheduleBoard(QWidget):
	def __init__(self, parent=None):
		super(ScheduleBoard, self).__init__(parent)
		self.DICT = self.__dict__
		self.currentWeek = None
		self.setWindowTitle('TinyBoard')
		self.setWindowIcon(qicons2.view.calendar_color.getQIcon())

		layout = QHBoxLayout(self)
		nada(self, layout)

		self.unitColumn = UnitColumn(self)
		self.unitColumn.weekCombo.currentIndexChanged[str].connect(self.setWeek)
		layout.addWidget(self.unitColumn)
		layout.addWidget(Separator())

		self.days = {}

		for day in WEEKDAYS:
			dayColumn = DayColumn(self, day)
			layout.addWidget(dayColumn)
			layout.addWidget(Separator())
			self.days[day] = dayColumn

		def dragEntered():
			for dayColumn in self.days.values():
				for unitBox in dayColumn.units.values():
					unitBox.setStyleSheet('')

		for dayColumn in self.days.values():
			for unitBox in dayColumn.units.values():
				unitBox.dragEntered.connect(dragEntered)
				unitBox.signal_add_shot.connect(self.addShot)
				for shotEntry in unitBox._boxes:
					shotEntry.signal_add_shot.connect(self.addShot)
					shotEntry.signal_remove_shot.connect(self.removeShot)


	def setWeek(self, week):
		tm = time.time()
		if isinstance(week, basestring) and 'Week' in week:
			week = int(week.split(' ')[1])
		self.currentWeek = week
		shots = shitabangafucker()
		self.setValues(shots[week])
		print 'LOAD', round(time.time()-tm, 3)


	def setValues(self, data):
		for date, units in data.items():
			if date.strftime('%A')=='Sunday':
				continue
			self.days[date.strftime('%A')].setValues(units)


	def reload(self):
		self.setWeek(self.currentWeek)


	def addShot(self, day_name, unit, shot_id):
		#print 'addShot', day, unit, shot
		from qshot.sql.model import Shot
		shot = Shot.find_one(Shot.id==shot_id)
		date = days_by_week[self.currentWeek][day_name]
		shot.sched_date = date['date']
		shot.sched_unit = unit
		shot.commit()
		self.reload()

	def removeShot(self, day, unit, shot):
		print 'removeShot', day, unit, shot
		shot.sched_date = None
		shot.sched_unit = None
		shot.commit()
		self.reload()




class UnitColumn(QWidget):
	def __init__(self, parent=None):
		super(UnitColumn, self).__init__(parent)
		self.DICT = self.__dict__

		layout = QVBoxLayout(self)
		nada(self, layout)
		layout.setContentsMargins(0,10,0,0)
		self.setMaximumWidth(100)
		self.weekCombo = QtGui.QComboBox()
		for week in WEEKS:
			self.weekCombo.addItem('Week %i'%week)
		#self.weekCombo.setCurrentIndex(1)
		layout.addWidget(self.weekCombo)

		for unit in UNITS:
			sak = UnitLabel(self, unit)
			layout.addWidget(sak)
			layout.addWidget(Separator())


class UnitLabel(QWidget):
	def __init__(self, parent, unit):
		super(UnitLabel, self).__init__(parent)
		self.DICT = self.__dict__

		layout = QVBoxLayout(self)
		nada(self, layout)
		self.setLayout(layout)
		self.setMinimumHeight(BOX_HEIGHT)
		self.setMaximumHeight(BOX_HEIGHT)

		label = QLabel('Unit %i' % unit)
		label.setText('Unit %i' % unit)
		label.setMinimumHeight(DAY_LABEL_HEIGHT)
		label.setMaximumHeight(DAY_LABEL_HEIGHT)

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setWeight(75)
		font.setBold(True)
		label.setFont(font)

		layout.addWidget(label)
		spacerItem = QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
				                       QtGui.QSizePolicy.Expanding)
		layout.addItem(spacerItem)


class DayColumn(QWidget):
	def __init__(self, parent, day):
		super(DayColumn, self).__init__(parent)
		self.DICT = self.__dict__

		self.day = day
		layout = QVBoxLayout(self)
		nada(self, layout)
		self.setLayout(layout)
		self.setMinimumWidth(130)
		#self.setMaximumWidth(100)
		label = QLabel('  '+day)

		font = QtGui.QFont()
		font.setBold(True)
		label.setFont(font)
		label.setMinimumHeight(DAY_LABEL_HEIGHT)
		label.setMaximumHeight(DAY_LABEL_HEIGHT)

		layout.addWidget(label)
		self.units = {}

		for unit in UNITS:
			box = UnitBox(self, day, unit)
			layout.addWidget(box)
			layout.addWidget(Separator())
			self.units[unit] = box

	def setValues(self, units):
		for unit, shots in units.items():
			self.units[unit].setValues(shots)

#from qshot.qt.widgets.accordion import AccordionItem

from qshot.configg.gui import look
COLORS = look['colors']['accordion']

class UnitBox(QtGui.QFrame):
	dragEntered = QtCore.Signal()
	signal_add_shot = QtCore.Signal(str, int, int)

	def __init__(self, parent, day, unit):
		super(UnitBox, self).__init__(parent)
		self.DICT = self.__dict__
		self.setAcceptDrops(True)
		self._isDragging = False

		layout = QVBoxLayout(self)
		nada(self, layout)
		layout.setSpacing(5)
		self.setContentsMargins(2,2,2,2)
		self.day, self.unit = day, unit

		self.setLayout(layout)
		self.setMinimumWidth(130)
		self.setMinimumHeight(BOX_HEIGHT)
		self.setMaximumHeight(BOX_HEIGHT)
		self.shots = []

		self._boxes = []
		for i in range(3):
			box = ShotBox(self, self.day, self.unit)
			self.layout().addWidget(box)#
			self._boxes.append(box)

	#def __init__(self,
	#super(Box, self).__init__(parent)
	def setValues(self, shots):
		for box in self._boxes:
			box.shot = None

		for i,s in enumerate(shots):
			if i >2:
				print 'not enough'
				continue
			self._boxes[i].shot = s

		for box in self._boxes:
			box.repaint()


	def dragEnterEvent(self, event):
		if str(event.mimeData().data('entity_type'))=='Shot':
			event.acceptProposedAction()
			self.dragEntered.emit()
			self.setStyleSheet('background-color: rgb(76,76,76)')
			self.repaint()
			QtGui.QApplication.processEvents()
		else:
			event.ignore()


	def dropEvent( self, event ):
		self.setStyleSheet('')
		if str(event.mimeData().data('entity_type'))=='Shot':
			shot_id = int(event.mimeData().data('shot_id'))
			self.signal_add_shot.emit(self.day, self.unit, shot_id)

##	def paintEvent(self, event):
##		super(UnitBox, self).paintEvent(event)
##		painter = QtGui.QPainter()
##		painter.begin( self )
##		RECT = self.rect()
##		pen = QtGui.QPen(QtGui.QColor(*COLORS['textColor'])) # QtGui.QPalette.Shadow
##		painter.setPen(pen)
##		painter.drawText(RECT.x(), RECT.y(), RECT.width(), 20, Qt.AlignCenter | Qt.AlignTop,
##		                 '%s - %s' % (self.unit, self.day))


class ShotBox(QWidget):
	signal_add_shot = QtCore.Signal(str, int, dict)
	signal_remove_shot = QtCore.Signal(str, int, object)

	def __init__(self, parent, day, unit):
		super(ShotBox, self).__init__(parent)
		self.DICT = self.__dict__

		self.setMouseTracking(True)
		self.setMinimumHeight(BOX_HEIGHT)
		self.setMaximumHeight(BOX_HEIGHT)

		self.day = day
		self.unit = unit
		self.shot =  None

		self._collapsed = 1
		self._custom_icon = False
		self._showClearButton = True
		self._underMouse = False

		self._menu1 = ShotMenu1(self)
		self._menu2 = ShotMenu2(self)


	def contextMenuEvent(self, event):
		if self.shot:
			self._menu1.exec_(event.globalPos())
		else:
			self._menu2.exec_(event.globalPos())

	def isCollapsed(self):
		return False

	def title(self):
		if self.shot:
			return self.shot['code']
		return ''

	def _emit_add_shot(self):
		self.signal_add_shot.emit(self.day, self.unit)

	def _emit_remove_shot(self):
		self.signal_remove_shot.emit(self.day, self.unit, self.shot)

	def mousePressEvent(self, event):
		if event.button() == Qt.MiddleButton and self.shot:
			r = self.rect()
			pixmap = QtGui.QPixmap.grabWidget(self, QtCore.QRect(r.x()+5,r.y(),r.width(),24))

			# create the mimedata
			mimeData = QtCore.QMimeData()
			mimeData.setText(self.shot['code'])
			mimeData.setData('entity_type', 'Shot')
			mimeData.setData('shot_id', str(self.shot['id']))

			# create the drag
			drag = QtGui.QDrag(self)
			drag.setMimeData(mimeData)
			drag.setPixmap(pixmap)
			drag.setHotSpot(event.pos())

			if not drag.exec_():
				pass#self._accordionWidget.emitItemDragFailed(self)

		event.accept()

	CALLED = 0
	def paintEvent( self, event ):
		if not self.shot:
			return
		self.CALLED += 1
		#if self.CALLED % 10 == 0:
		#prinxt 'paintEvent', self.CALLED

		painter = QtGui.QPainter()
		painter.begin( self )
		painter.setRenderHint( painter.Antialiasing )

		RECT = self.rect()
		RECT = QtCore.QRect(RECT.x()+5, RECT.y(), RECT.width()-10, RECT.height())
		x, y, w, h = RECT.x(), RECT.y(), RECT.width(), RECT.height()
		roundness = 4
		height_offset = [4, 0][self._collapsed]

		SG_ICON = False
		DRAW_MOVE_THINGY = True

		# paint header, with collapse triangle icon and label
		self._paintHeader(y, w, x, painter, height_offset, h, roundness)

		# draw border around title rect
		if COLORS['show_border']:
			self._paintBorder(painter, w, y, x)

##		if self._showClearButton:
##			self._paintClearButton(painter, w, y)

		painter.end()

	def _paintHeader(self, y, w, x, painter, height_offset, h, roundness):
		ic_offset = (25, 30)[self._custom_icon]

		# eithr paint header blue or just blue text
		color_whole_header = False

		# titlebar body
		if COLORS['fill_header']:
			rect = QtCore.QRect( x+1, y+1, w-1, y+25) # how to fill rounded?
			# paint the header blue when clear button is showing
			if self._showClearButton and color_whole_header:
				painter.fillRect(rect, QColor(*COLORS['highlightColor']))
			else:
				painter.fillRect(rect, QColor(*COLORS['headerColor']))


		# titlebar border
		COLORS['show_border']  = True
		if not self._collapsed:
			pen = QtGui.QPen(QtGui.QColor(*COLORS['border_color'])) # QtGui.QPalette.Shadow

			if config_gui.SCHEME=='motif':
				pen.setWidthF(0.8)
				painter.setPen(pen)
				painter.drawRect( x+1, y+1, w-1, h-height_offset)
			else:
				pen.setWidthF(0.4)
				painter.setPen(pen)
				painter.drawRoundedRect( x+1, y+1, w-1, h-height_offset, roundness, roundness)

##		# draw the title
##		if self.isEnabled() and not color_whole_header:
##			#color =[ COLORS['textColor'], (255,255,255) ][self._showClearButton]
##			#color =[ COLORS['textColor'], (68, 121, 186) ][self._showClearButton]
##			color =[ COLORS['textColor'], COLORS['highlightColor'] ][self._showClearButton]
##			pen = QtGui.QPen(QtGui.QColor(*color)) # QtGui.QPalette.Shadow
##		else:
##			pen = QtGui.QPen(QtGui.QColor(*COLORS['textColor_disabled']))
		pen = QtGui.QPen(QtGui.QColor(*COLORS['textColor'])) # QtGui.QPalette.Shadow
		painter.setPen(pen)

		font = QtGui.QFont()
		font.setBold(True)
		painter.setFont(font)
		ic_offset = 6
		painter.drawText(x + ic_offset,  y + 6, w,  16,
		                 Qt.AlignLeft | Qt.AlignTop, self.title() )


	def _paintBorder(self, painter, w, y, x):
		pen = QtGui.QPen(QColor(*COLORS['borderColor']))
		painter.setPen(pen)
		if COLORS['show_border']:
			painter.drawLine(x+1, y+25, w-1, y+25)
		elif not self._collapsed or self._collapsed:
			painter.drawLine(x+1, y, w-1, y) # top
			painter.drawLine(x+1, y+25, w-1, y+25) # bottom

			painter.drawLine(x+1, y, x+1, y+25) # left
			painter.drawLine(w-1, y, w-1, y+25) # right



def shitabangafucker():
	from qshot.sql.model import Shot
	SHOTS = Shot.find(Shot.sched_unit!=None, Shot.sched_date!=None)
	shots = {}
##	for i in range(1,7):
##		shots[i] = {'Monday':{},'Tuesday':{},'Wednesday':{},'Thursday':{},
##				    'Friday':{},'Saturday':{}}

	for entry in DAYS.values():
		week, date = entry['week_schedule'],  entry['date']
		for unit in UNITS:
			shots.setdefault(week, {})
			shots[week].setdefault(date, {})
			shots[week][date].setdefault(unit, [])

	for s in SHOTS:
		if not s.sched_date:
			continue
		x = DAYS[s.sched_date]
		week,day = x['week_schedule'], x['date']
		shots.setdefault(week, {})
		shots[week].setdefault(day, {})
		shots[week][day].setdefault(s.sched_unit,[])
		shots[week][day][s.sched_unit].append(s)

	return shots

import qshot.qt.qthelpers as qth
class ShotMenu1(QtGui.QMenu):
	def __init__(self, parent):
		super(ShotMenu1, self).__init__(parent)
		#box = self.parent()
		action = qth.makeAction(self, u"Add shot",
		                        lambda *x: self.parent()._emit_add_shot())
		action = qth.makeAction(self, u"Remove shot",
		                        lambda *x: self.parent()._emit_remove_shot())

class ShotMenu2(QtGui.QMenu):
	def __init__(self, parent):
		super(ShotMenu2, self).__init__(parent)
		action = qth.makeAction(self, u"Add shot", lambda *x: self.parent()._emit_add_shot())

if __name__=='__main__':
	shot = shitabangafucker()
	app = QtGui.QApplication([])
	widget = ScheduleBoard()
	from qshot.qt.darkscheme import applyScheme
	applyScheme(widget)
	#widget.setValues(shots)
	widget.setWeek(1)
	widget.show()
	app.exec_()