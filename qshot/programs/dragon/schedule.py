#!/usr/bin/python
# -*- coding: utf-8-*-
import time
import datetime as dt
from qshot.qt import QtGui,QtCore,Qt
from qshot.qt.QtGui import QWidget,QVBoxLayout,QHBoxLayout,QLabel,QSpacerItem,QColor
from qshot.qt.widgets.separator import Separator
import qshot.configg.gui as config_gui

WEEKS = [1,2,3,4,5]
UNITS = range(1,12)
DAY_LABEL_HEIGHT = 30
BOX_HEIGHT = 60
WEEKDAYS = ('Monday','Tuesday','Wednesday','Thursday','Friday','Saturday')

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
		layout = QHBoxLayout(self)
		nada(self, layout)

		faen_da = UnitColumn(self)
		faen_da.weekCombo.currentIndexChanged[str].connect(self.setWeek)
		layout.addWidget(faen_da)
		layout.addWidget(Separator())

		self._days = {}
		for day in WEEKDAYS:
			dayColumn = DayColumn(self, day)
			layout.addWidget(dayColumn)
			layout.addWidget(Separator())
			self._days[day] = dayColumn

	def setWeek(self, week):
		tm = time.time()
		if isinstance(week, basestring) and 'Week' in week:
			week = int(week.split(' ')[1])
		shots = shitabangafucker()
		self.setValues(shots[week])
		print 'LOAD', round(time.time()-tm, 3)

	def setValues(self, data):
		for day, units in data.items():
			self._days[day].setValues(units)

class UnitColumn(QWidget):
	def __init__(self, parent=None):
		super(UnitColumn, self).__init__(parent)
		layout = QVBoxLayout(self)
		nada(self, layout)
		layout.setContentsMargins(0,10,0,0)
		self.setMaximumWidth(100)
		self.weekCombo = QtGui.QComboBox()
		for week in WEEKS:
			self.weekCombo.addItem('Week %i'%week)
		layout.addWidget(self.weekCombo)

		for unit in UNITS:
			sak = UnitLabel(self, unit)
			layout.addWidget(sak)
			layout.addWidget(Separator())


class UnitLabel(QWidget):
	def __init__(self, parent, unit):
		super(UnitLabel, self).__init__(parent)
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
		self._day = day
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
		self._units = {}

		for unit in UNITS:
			box = EntryBox(self, day, unit)
			layout.addWidget(box)
			layout.addWidget(Separator())
			self._units[unit] = box

	def setValues(self, units):
		for unit, shots in units.items():
			self._units[unit].setValues(shots)

#from qshot.qt.widgets.accordion import AccordionItem

from qshot.configg.gui import look
COLORS = look['colors']['accordion']

class EntryBox(QWidget):
	def __init__(self, parent, day, unit):
		super(EntryBox, self).__init__(parent)
		layout = QVBoxLayout(self)
		nada(self, layout)
		layout.setSpacing(5)
		self._day, self._unit = day, unit

		self.setLayout(layout)
		self.setMinimumWidth(130)
		self.setMinimumHeight(BOX_HEIGHT)
		self.setMaximumHeight(BOX_HEIGHT)
		self._shots = []

		self.boxes = []
		for i in range(3):
			box = ShotBox(self, self._day, self._unit)
			self.layout().addWidget(box)#
			self.boxes.append(box)

	#def __init__(self,
	#super(Box, self).__init__(parent)
	def setValues(self, shots):
		for box in self.boxes:
			box._shot = None

		for i,s in enumerate(shots):
			self.boxes[i]._shot = {'code':s}

		for box in self.boxes:
			box.repaint()


class ShotBox(QWidget):
	def __init__(self, parent, day, unit):
		super(ShotBox, self).__init__(parent)
		self.setMinimumHeight(BOX_HEIGHT)
		self.setMaximumHeight(BOX_HEIGHT)
		self._day = day
		self._unit = unit
		self._shot =  None
		self._collapsed = 1
		self.custom_icon = False
		self._showClearButton = True


	CALLED = 0
	def paintEvent( self, event ):
		if not self._shot:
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
		ic_offset = (25, 30)[self.custom_icon]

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
		painter.drawText( x + ic_offset, y + 6, w, 16, Qt.AlignLeft | Qt.AlignTop, self.title() )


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

	def isCollapsed(self):
		return False

	def title(self):
		if self._shot:
			return self._shot['code']
		return ''

def shitabangafucker():
	from qshot.sql.model import Shot
	SHOTS = Shot.find(Shot.sched_unit!=None, Shot.sched_date!=None)
	shots = {}
	for i in range(1,7):
		shots[i] = {'Monday':{},'Tuesday':{},'Wednesday':{},'Thursday':{},
				    'Friday':{},'Saturday':{}}

##	for day in ('Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'):
##		#shots[day] = {}
##		for i in range(1,12):
##			shots[day][i] = []


	for s in SHOTS:
		if s.sched_date==dt.datetime(2014,   9, 1, 0, 0):
			week,day = 1,'Monday'
		elif s.sched_date==dt.datetime(2014, 9, 2, 0, 0):
			week,day = 1,'Tuesday'
		elif s.sched_date==dt.datetime(2014, 9, 3, 0, 0):
			week,day = 1,'Wednesday'
		elif s.sched_date==dt.datetime(2014, 9, 4, 0, 0):
			week,day = 1,'Thursday'
		elif s.sched_date==dt.datetime(2014, 9, 5, 0, 0):
			week,day = 1,'Friday'
		elif s.sched_date==dt.datetime(2014, 9, 6, 0, 0):
			week,day = 1,'Saturday'
		elif s.sched_date==dt.datetime(2014, 9, 7, 0, 0):
			week,day = 1,'Sunday'

		elif s.sched_date==dt.datetime(2014, 9,  8, 0, 0):
			week,day = 2,'Monday'
		elif s.sched_date==dt.datetime(2014, 9,  9, 0, 0):
			week,day = 2,'Tuesday'
		elif s.sched_date==dt.datetime(2014, 9, 10, 0, 0):
			week,day = 2,'Wednesday'
		elif s.sched_date==dt.datetime(2014, 9, 11, 0, 0):
			week,day = 2,'Thursday'
		elif s.sched_date==dt.datetime(2014, 9, 12, 0, 0):
			week,day = 2,'Friday'
		elif s.sched_date==dt.datetime(2014, 9, 13, 0, 0):
			week,day = 2,'Saturday'
		elif s.sched_date==dt.datetime(2014, 9, 14, 0, 0):
			week,day = 2,'Sunday'


		elif s.sched_date==dt.datetime(2014, 9, 15, 0, 0):
			week,day = 3,'Monday'
		elif s.sched_date==dt.datetime(2014, 9, 16, 0, 0):
			week,day = 3,'Tuesday'
		elif s.sched_date==dt.datetime(2014, 9, 17, 0, 0):
			week,day = 3,'Wednesday'
		elif s.sched_date==dt.datetime(2014, 9, 18, 0, 0):
			week,day = 3,'Thursday'
		elif s.sched_date==dt.datetime(2014, 9, 19, 0, 0):
			week,day = 3,'Friday'
		elif s.sched_date==dt.datetime(2014, 9, 20, 0, 0):
			week,day = 3,'Saturday'
		elif s.sched_date==dt.datetime(2014, 9, 21, 0, 0):
			week,day = 3,'Sunday'


		elif s.sched_date==dt.datetime(2014, 9, 22, 0, 0):
			week,day = 4,'Monday'
		elif s.sched_date==dt.datetime(2014, 9, 23, 0, 0):
			week,day = 4,'Tuesday'
		elif s.sched_date==dt.datetime(2014, 9, 24, 0, 0):
			week,day = 4,'Wednesday'
		elif s.sched_date==dt.datetime(2014, 9, 25, 0, 0):
			week,day = 4,'Thursday'
		elif s.sched_date==dt.datetime(2014, 9, 26, 0, 0):
			week,day = 4,'Friday'
		elif s.sched_date==dt.datetime(2014, 9, 27, 0, 0):
			week,day = 4,'Saturday'
		elif s.sched_date==dt.datetime(2014, 9, 28, 0, 0):
			week,day = 4,'Sunday'

		else:
			continue
		shots[week][day].setdefault(s.sched_unit,[])
		shots[week][day][s.sched_unit].append(s.code)

	# fill empty
	for week in WEEKS:
		for day in WEEKDAYS:
			for unit in UNITS:
				shots.setdefault(week, {})
				shots[week].setdefault(day, {})
				shots[week][day].setdefault(unit, [])
	return shots


#class ShotMenu(QtGui.QMenu):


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