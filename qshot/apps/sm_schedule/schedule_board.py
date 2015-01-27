#!/usr/bin/python
# -*- coding: utf-8-*-
import time
import datetime as dt

# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

from qshot.qt import QtGui,QtCore,Qt
import qshot.qt.qthelpers as qth
from qshot.qt.QtGui import QWidget,QVBoxLayout,QHBoxLayout,QLabel,QSpacerItem,QColor
from qshot.qt.widgets.separator import Separator
import qshot.configg.gui as config_gui
import qshot.config_tasks as config_tasks

import qshot.apps.sm_schedule.schedule_weeks as chedule_weeks
STATUSES = config_tasks.STATUSES




HTML_DAY = """
<div id="day"
    style="background-color: darkGreen;
           padding:0px;
           margin:0px;
           color:white;
           font-size:14px;
           font-family: Arial, Geneva, sans-serif;
           float: left">%s"""

HTML_UNIT = """
<div id="unit/day" '
    style="background-color:white;
           padding:5px;
           margin:1px;
           font-size:13px;
           color:black;
           line-height:20px;
           font-family: Arial, Geneva, sans-serif;
           width:85;
           height:60">"""
HTML_SHOT = ' %s'

def _setMargins(*things):
	for thing in things:
		thing.setContentsMargins(0,0,0,0)
		try:
			thing.setSpacing(0)
		except:
			pass

from qshot.ui.scrolly_ui import Ui_MainWindow

SIZE = 2
DAY_LABEL_HEIGHT = 30
BOX = {
    'spacing': 5,
    'shotSpacing': 15,
    'width': 138,
    'height': [65,105,105][SIZE]
}
THUMBNAIL = {
    'height': 72
}

class ScheduleBoard(QtGui.QMainWindow):
	def __init__(self, parent=None):
		super(ScheduleBoard, self).__init__(parent)
		self.thumbnails = False
		self.DICT = self.__dict__

		self.config = {
		    'dayLabelHeight': 30,
		    'showThumbnails': True,

		    'emptySucker': [20,40][True],
		    'shotBoxSpacing': 5,
		    'shotSpacing': [5,15][True],
		    'shotBoxWidth': 138,
		    'shotBoxHeight': [20,105][True],
		    'thumbnailHeight': 72
		}

		self.html = ['']
		self.currentWeek = None

		self.gui = Ui_MainWindow()
		self.gui.setupUi(self)
		self.setFixedWidth(880)
		toolbar = self._buildToolbar()

		dayLabels = DayLabelRow(self, self.config)
		self.gui.verticalLayout.insertWidget(0, dayLabels)
		sep = Separator()
		#sep.setFrameShadow(QtGui.QFrame.Plain)
		self.gui.verticalLayout.insertWidget(1, sep)

		layout = self.gui.shitWidget.layout()
		layout.setSpacing(0)
		self.unitColumn = UnitColumn(self, self.html, self.config)
		layout.insertWidget(2, self.unitColumn)
		self.dayColumns = {}

		for day in chedule_weeks.WEEKDAYS:
			dayColumn = DayColumn(self, day, self.html, self.config)
			layout.addWidget(dayColumn)
			layout.addWidget(Separator(dark=False))
			self.dayColumns[day] = dayColumn

		def unitBox_onDragEntered():
			for dayColumn in self.dayColumns.values():
				for unitBox in dayColumn.units.values():
					unitBox.setStyleSheet('')

		for dayColumn in self.dayColumns.values():
			for unitBox in dayColumn.units.values():
				unitBox.dragEntered.connect(unitBox_onDragEntered)
				unitBox.signal_add_shot.connect(self.addShot)
				for shotEntry in unitBox._boxes:
					shotEntry.signal_add_shot.connect(self.addShot)
					shotEntry.signal_remove_shot.connect(self.removeShot)

		self.boxes = {}
		self.boxes_by_day = {}
		self.boxes_by_unit = {}

		self.unit_horizontal_rows = {}
		for x in chedule_weeks.UNITS:
			self.unit_horizontal_rows[x] = \
			    UnitHorizontalRow(self, self.unitColumn.labels[x], self.config)

		for day, dayColumn in self.dayColumns.items():
			for unit, unitBox in dayColumn.units.items():
				day, unit = unitBox.day, unitBox.unit
##				self.boxes_by_day.setdefault(day,[])
##				self.boxes_by_unit.setdefault(unit,[])
##				self.boxes_by_day[day].append(unitBox)
##				self.boxes_by_unit[unit].append(unitBox)
				self.unit_horizontal_rows[unit].days.append(unitBox)

				unitBox.boxes_by_day = self.boxes_by_day
				unitBox.boxes_by_unit = self.boxes_by_unit
		DICT = self.__dict__
		chedule_weeks

	def _buildToolbar(self):
		self.gui.weekCombo = QtGui.QComboBox()
		for week in chedule_weeks.WEEKS:
			self.gui.weekCombo.addItem('Week %i'%week)
		self.gui.weekCombo.currentIndexChanged[str].connect(self.setWeek)

		self.gui.chromeButton = QtGui.QPushButton()
		import qshot.icons2 as qicons2
		self.gui.chromeButton.setIcon(qicons2.apps.chrome.getQIcon())
		self.gui.chromeButton.clicked.connect(self.showWebpage)

		self.gui.moveShotsButton = QtGui.QPushButton('Move Shots')
		self.gui.moveShotsButton.clicked.connect(lambda *x: move_shots(self))

		self.gui.showThumbnails = QtGui.QCheckBox('Show Thumbnails')
		self.gui.showThumbnails.setChecked(True)
		self.gui.showThumbnails.clicked.connect(self.toggleThumbnails)

		def show_weekly_output(*x):
			import qshot.apps.sm_schedule.weekly_output.weekly_output_gui as gui
			os.startfile(gui.__file__.replace('.pyc','.pyw'))

		self.weeklyButton = QtGui.QPushButton('Weekly Output...')
		self.weeklyButton.clicked.connect(show_weekly_output)

		for b in [self.gui.chromeButton, self.gui.moveShotsButton, self.weeklyButton]:
			b.setMinimumHeight(25)

		#toolbar = self.gui()
		layout = self.gui.toolBar#self.gui.toolbarWidget.layout()
		layout.addWidget(self.gui.weekCombo)
		layout.addWidget(QtGui.QLabel('  '))
		layout.addWidget(self.gui.moveShotsButton)
		layout.addWidget(QtGui.QLabel('  '))
		layout.addWidget(self.gui.chromeButton)
		layout.addWidget(QtGui.QLabel('  '))
		layout.addWidget(self.weeklyButton)
		layout.addWidget(QtGui.QLabel('  '))
		layout.addWidget(self.gui.showThumbnails)
##		layout.addItem(QtGui.QSpacerItem(1, 2, QtGui.QSizePolicy.Expanding,
##			                                  QtGui.QSizePolicy.Minimum))
		return 1


	def setWeek(self, week):
		tm = time.time()
		qth.setValue(self.gui.weekCombo, week, True)
		self.html[0] = '<h3>%s</h3>'%week
		if isinstance(week, basestring) and 'Week' in week:
			week = int(week.split(' ')[1])
		self.currentWeek = week
		shots = chedule_weeks.get_shots_by_week()
		self.setValues(shots[week])
		for row in self.unit_horizontal_rows.values():
			row.fitHeight()
		print 'LOAD', round(time.time()-tm, 3)


	def setValues(self, data):
		for date, units in data.items():
			if date.strftime('%A') in ('Saturday','Sunday'):
				continue
			self.dayColumns[date.strftime('%A')].setValues(units)


	def reload(self):
		self.setWeek(self.currentWeek)


	def addShot(self, day_name, unit, shot_id):
		#print 'addShot', day, unit, shot
		from qshot.sql.model import Shot
		shot = Shot.find_one(Shot.id==shot_id)
		date = chedule_weeks.days_by_week[self.currentWeek][day_name]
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

	def showWebpage(self, *x):
		text = []
		for line1 in self.html:
			if isinstance(line1, basestring):
				text.append(line1)
			else:
				for line2 in line1:
					if isinstance(line2, basestring):
						text.append(line2)
					else:
						for line3 in line2:
							text.append(line3)

		from qshot import Path
		htm = Path().tempfile(suffix='.html').write('\n'.join(text))
		htm.startfile()

	def resizeEvent(self, event):
		super(ScheduleBoard, self).resizeEvent(event)
		print self.width()

	def toggleThumbnails(self, show):
		self.config.update({
		    'showThumbnails': show,
		    'shotBoxHeight': [30,105][show],
		    'shotSpacing': [5,15][show],
		    'thumbnailHeight': 72
		})
		self.reload()



class UnitColumn(QWidget):
	def __init__(self, parent, html, config):
		super(UnitColumn, self).__init__(parent)
		self.DICT = self.__dict__
		self.html = html
		self.config = config

		layout = QVBoxLayout(self)
		_setMargins(self, layout)
		layout.setContentsMargins(0,0,0,0) # ltrb
		self.setMaximumWidth(50)
		self.setMinimumWidth(50)
		self.labels = {}

		self.html.append(HTML_DAY % 'Units')
		for unit in chedule_weeks.UNITS:
			self.html.append([])
			self.labels[unit] = UnitLabel(self, unit, self.html[-1], self.config)
			layout.addWidget(self.labels[unit])
			layout.addWidget(Separator())
		self.html.append('</div>')
		layout.addItem(QSpacerItem(1, 1, QtGui.QSizePolicy.Fixed,
		                           QtGui.QSizePolicy.Expanding))


class UnitLabel(QWidget):
	def __init__(self, parent, unit, html, config):
		super(UnitLabel, self).__init__(parent)
		self.DICT = self.__dict__
		self.config = config
##		self.setStyleSheet('background-color:orange')

		layout = QVBoxLayout(self)
		_setMargins(self, layout)
		self.setLayout(layout)

		self.label = QLabel(self)
		self.label.setText('Unit %i' % unit)

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setWeight(75)
		font.setBold(True)
		self.label.setFont(font)

		layout.addWidget(self.label)
		spacerItem = QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
				                       QtGui.QSizePolicy.Expanding)
		layout.addItem(spacerItem)
		html.append("""
<div id="unit_label" '
	style="background-color:white;
		   padding:5px;
		   margin:1px;
		   font-size:16px;
		   font-weight:bold;
		   color:black;
		   text-align:center;
		   line-height:20px;
		   font-family: Arial, Geneva, sans-serif;
		   width:40;
		   height:60">%s</div>"""%unit)
		self.setHeight(0)

	def setHeight(self, numShots):
		cnf = self.config
		if numShots==0:
			self.setMinimumHeight(cnf['emptySucker'])
			self.setMaximumHeight(cnf['emptySucker'])
		else:
			w,sp = cnf['shotBoxHeight'], cnf['shotSpacing']
			extraHeight = [10,0][cnf['showThumbnails']]
			self.setMinimumHeight((w+sp+extraHeight)*numShots)
			self.setMaximumHeight((w+sp+extraHeight)*numShots)
##		self.label.setText(str(self.height()))


""" WRONG>
|      UnitLabel   |
|------------------|
|   UnitColumn     |
|                  |
|  |-----------|   |
|  |  UnitBox  |   |
|  |           |   |
|  |  |------| |   |
|  |  | Shot | |   |
|  |  | Box  | |   |

"""

class DayLabelRow(QtGui.QFrame):
	def __init__(self, parent, config):
		super(DayLabelRow, self).__init__(parent)
		layot = QtGui.QHBoxLayout()
		self.config = config
		_setMargins(self)
		_setMargins(layot)
		self.setLayout(layot)
		self.setMaximumHeight(30)
		layot.addItem(QtGui.QSpacerItem(50, 1, QtGui.QSizePolicy.Fixed))

		for day in chedule_weeks.WEEKDAYS:
			label = QLabel('  '+day)
			font = QtGui.QFont()
			font.setBold(True)
			label.setFont(font)
			label.setMinimumHeight(DAY_LABEL_HEIGHT)
			label.setMaximumHeight(DAY_LABEL_HEIGHT)
			label.setMinimumWidth(self.config['shotBoxWidth'])
			label.setMaximumWidth(self.config['shotBoxWidth'])
			layot.addWidget(label)

class DayColumn(QtGui.QWidget):
	def __init__(self, parent, day, html, config):
		super(DayColumn, self).__init__(parent)
		self.DICT = self.__dict__
		self.html = html
		self.config = config

##		self.setFrameShape(QtGui.QFrame.HLine)
##		self.setFrameShadow(QtGui.QFrame.Sunken)

		self.day = day
		layout = QVBoxLayout(self)
		_setMargins(self, layout)
		self.setLayout(layout)
		self.setMinimumWidth(self.config['shotBoxWidth'])
		#self.setMaximumWidth(100)
##		label = QLabel('  '+day)
##
##		font = QtGui.QFont()
##		font.setBold(True)
##		label.setFont(font)
##		label.setMinimumHeight(DAY_LABEL_HEIGHT)
##		label.setMaximumHeight(DAY_LABEL_HEIGHT)
##
##		layout.addWidget(label)
		self.units = {}

		self.html.append(HTML_DAY % day)
		for unit in chedule_weeks.UNITS:
			self.html.append([])
			box = UnitBox(self, day, unit, self.html[-1], self.config)
			layout.addWidget(box)
			layout.addWidget(Separator())
			self.units[unit] = box
		self.html.append('</div>')

	def setValues(self, units):
		for unit, shots in units.items():
			self.units[unit].setValues(shots)

#from qshot.qt.widgets.accordion import AccordionItem

from qshot.configg.gui import look
COLORS = look['colors']['accordion']

class UnitHorizontalRow(object):
	def __init__(self, parent, label, config):
		self.parent = parent
		self.label = label
		self.config = config
		self.days = []

	def fitHeight(self):
		maxShots = self.maximumShots()
		for d in self.days:
			d.setHeight(maxShots)
		self.label.setHeight(maxShots)

	def maximumShots(self):
		return max([len(x.shots) for x in self.days])


class UnitBox(QtGui.QFrame):
	dragEntered = QtCore.Signal()
	signal_add_shot = QtCore.Signal(str, int, int)

	def __init__(self, parent, day, unit, html, config):
		super(UnitBox, self).__init__(parent)
		#self.setStyleSheet('background-color:blue')
		self.DICT = self.__dict__
		self.config = config
		self.setAcceptDrops(True)
		self._isDragging = False
		self.html = html
##		self.defaultColor = ('rgb(50,50,50)','rgb(55,55,55')[day in ('Tuesday', 'Thursday')]
##		self.setStyleSheet('background-color:%s'%self.defaultColor)

		layout = QVBoxLayout(self)
		#_setMargins(self, layout)
		layout.setSpacing(15)
		self.setContentsMargins(2,2,2,2)
		self.day, self.unit = day, unit

		self.setLayout(layout)
		self.setMinimumWidth(self.config['shotBoxWidth']+10)
		self.shots = []

		self._boxes = []
		self.html.append(HTML_UNIT)
		for i in range(3):
			self.html.append(['x'])
			box = ShotBox(self, self.day, self.unit, self.html[-1], self.config)
			self.layout().addWidget(box)#
			self._boxes.append(box)
		self.html.append('</div>')
		self.setHeight(0)

	def setValues(self, shots):
		self.shots = []
		for box in self._boxes:
			box.shot = None
			del(box.html[:])

		for i,s in enumerate(shots):
			if i >2:
				print 'not enough'
				continue

			self._boxes[i].shot = s
			self._boxes[i].html.append(HTML_SHOT% s.code)
			self.shots.append(s)

		for box in self._boxes:
			box.repaint()

	def setHeight(self, numShots):
		cnf = self.config
		if numShots==0:
			self.setMinimumHeight(cnf['emptySucker'])
			self.setMaximumHeight(cnf['emptySucker'])
		else:
			extraHeight = [10,0][cnf['showThumbnails']]
			self.setMinimumHeight((cnf['shotBoxHeight']+cnf['shotSpacing']+extraHeight)*numShots)
			self.setMaximumHeight((cnf['shotBoxHeight']+cnf['shotSpacing']+extraHeight)*numShots)
		self._boxes[0].setVisible(numShots>0)
		self._boxes[1].setVisible(numShots>1)
		self._boxes[2].setVisible(numShots>2)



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

	def __init__(self, parent, day, unit, html, config):
		super(ShotBox, self).__init__(parent)
		self.DICT = self.__dict__
		self.html = html
		self.config = config

		self.setMouseTracking(True)
		self.setMinimumWidth(self.config['shotBoxWidth'])
		self.setMaximumWidth(self.config['shotBoxWidth'])
		self.setMinimumHeight(self.config['shotBoxHeight'])
		self.setMaximumHeight(self.config['shotBoxHeight'])
		#self.setStyleSheet('background-color:red')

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
			pixmap = QtGui.QPixmap.grabWidget(self, QtCore.QRect(r.x()+5,r.y(),r.width(),r.height()))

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
		super(ShotBox, self).mousePressEvent(event)

	def mouseMoveEvent(self, event):
		if self.shot:
			if self.labelRect().contains(self.mapFromGlobal(QtGui.QCursor.pos())):
				self.setCursor(Qt.PointingHandCursor)
			elif self.thumbnailRect().contains(self.mapFromGlobal(QtGui.QCursor.pos())):
				self.setCursor(Qt.OpenHandCursor)
			else:
				self.setCursor(Qt.ArrowCursor)
		else:
			self.setCursor(Qt.ArrowCursor)

	CALLED = 0
	def paintEvent( self, event ):
		if not self.shot:
			return
		self.CALLED += 1
		#if self.CALLED % 10 == 0:
		#prinxt 'paintEvent', self.CALLED

		painter = QtGui.QPainter()
		painter.begin( self )
##		painter.setRenderHint( painter.Antialiasing )

		RECT = self.rect()
		#RECT = QtCore.QRect(RECT.x()+5, RECT.y(), RECT.width()-1, RECT.height())
		x, y, w, h = RECT.x(), RECT.y(), RECT.width(), RECT.height()
##		roundness = 4
##		height_offset = [4, 0][self._collapsed]

		self._paintShotName(painter, x, y, w)#, height_offset, h, roundness)

		# draw border around title rect
		#if COLORS['show_border']:

		if self.config['showThumbnails']:
			thumbnail = self.shot.thumbnail
			if thumbnail:
				img = thumbnail['thumbnail_path'] % 128
				pixmap = QtGui.QPixmap(img)
				painter.drawPixmap(x + self.config['shotBoxSpacing'],
					               y + self.config['shotBoxSpacing'],
					               pixmap)
		self._paintBorder(painter, x, y, w)
		painter.end()

	def thumbnailRect(self, rect=None):
		rect = rect or self.rect()
		return QtCore.QRect(rect.x() + self.config['shotBoxSpacing'],
		                    rect.x() + self.config['shotBoxSpacing'],
		                    128, 77)

	def _paintBorder(self, painter, x, y, w):
		pen = QtGui.QPen(QColor(QtGui.QColor(40,40,40)),1)
		painter.setPen(pen)
		yb = y+self.config['shotBoxHeight'] - 4
		r = w-1
		painter.drawLine(x,  y, r,  y) # top
		painter.drawLine(x, yb, r, yb) # bottom
		painter.drawLine(x, y, x, yb) # left
		painter.drawLine(r, y, r, yb) # right


	def _paintShotName(self, painter, x, y, w):
		cnf = self.config
		rect = QtCore.QRect( x+1, y+1, w-1, y+cnf['shotBoxHeight']-5)
		painter.fillRect(rect, QColor(*COLORS['headerColor']))
##		#painter.fillRect(rect, QColor('red'))
##		if cnf['showThumbnails']:
##			y = y + cnf['thumbnailHeight'] + cnf['shotBoxSpacing'] * 2
##		else:
##			y += cnf['shotBoxSpacing']

		if self.shot._SHOOT_TASK:
			status = STATUSES[self.shot._SHOOT_TASK.status]
			pixmap = status.icon.getQPixmap()
			painter.drawPixmap(x + cnf['shotBoxSpacing'], y, pixmap)

		pen = QtGui.QPen(QtGui.QColor(*COLORS['textColor'])) # QtGui.QPalette.Shadow
		painter.setPen(pen)

		font = QtGui.QFont()
		font.setBold(True)
		painter.setFont(font)
		#if cnf['showThumbnails']:
		painter.drawText(self.labelRect(),
	                     Qt.AlignLeft | Qt.AlignTop, self.title() )

	def labelRect(self, rect=None):
		rect = rect or self.rect()
		cnf = self.config
		if cnf['showThumbnails']:
			y = rect.y() + cnf['thumbnailHeight'] + cnf['shotBoxSpacing'] * 2
		else:
			y = rect.y() + cnf['shotBoxSpacing']
		return QtCore.QRect(rect.x() + cnf['shotBoxSpacing'] + 16, y,  self.width(),  y+1)




class ShotMenu1(QtGui.QMenu):
	def __init__(self, parent):
		super(ShotMenu1, self).__init__(parent)
		import qshot.icons2 as qicons
		#box = self.parent()
		#action = qth.makeAction(self, u"Add shot",
		#                        lambda *x: self.parent()._emit_add_shot())
		action = qth.makeAction(self, u"Remove shot",
		                        lambda *x: self.parent()._emit_remove_shot(),
		                        qicons.actions.kill)
		if 'qshot-dev' in __file__:
			qth.makeAction(self, u"Add Day",
			               lambda *x: self.parent()._emit_remove_shot(),
			               qicons.arrow.thin_right_12)
			qth.makeAction(self, u"Remove Day",
			               lambda *x: self.parent()._emit_remove_shot(),
			               qicons.arrow.thin_left_12)

class ShotMenu2(QtGui.QMenu):
	def __init__(self, parent):
		super(ShotMenu2, self).__init__(parent)
		action = qth.makeAction(self, u"Add shot", lambda *x: self.parent()._emit_add_shot())




def move_shots(widget):
	import datetime as dt
	today = dt.datetime.combine(dt.date.today(), dt.datetime.min.time())
	#qshot.LoggedInUser.set_user('qshot-sm_set_animator-'+qshot.__version__)

	import qshot.api.find as api_find
	LINKED = {'Task': {'conditions': [{'conditions': [
		                                     ['status', 'is', ['apr', 'ip', 'rdy']],
		                                     ['step', 'is', 'shoot'],
		                                     ['projectname', 'is', u'solan2'],
		                                     ['link_type', 'is', 'Shot']],
		                      'operator': 'and'}],
		      'operator': 'all'}}
	# ff: [[tasks.status, is, ['apr', 'fin']],
	#      [tasks.step, is, 'shoot'],

	shots = api_find.find('Shot', linked=LINKED, joinedload=['takes','tasks'])

	changes = [] # shots['codes'] =
	overdue = sorted( [s for s in shots['records'] if s.sched_date and s.sched_date < today])
	overdue_names = []
	for s in overdue:
		overdue_names.append('%s - scheduled %s' % (s.code, s.sched_date.strftime('%A, %b %d')))

	message = 'Do you want to move the following shot%s to today?\n' % ['','s'][len(overdue)>1]
	message += '\n'.join(overdue_names)

	question = QtGui.QMessageBox.question(widget, 'Move Shots', message,
	                                      QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
	                                      QtGui.QMessageBox.Yes )
	if question==QtGui.QMessageBox.Yes:
		print 'YEAH'

		for shot in overdue:
			shot.sched_date = today
		overdue[0].commit()
		widget.setWeek('Week %i' % CURRENT_WEEK)


def main():
	#shot = chedule_weeks.get_shots_by_week()
	import qshot.icons2 as qicons2
	app = QtGui.QApplication([])

	widget = ScheduleBoard()
	from qshot.qt.darkscheme import applyScheme
	applyScheme(widget)
	widget.setWeek('Week %i' % chedule_weeks.CURRENT_WEEK)
	widget.setWindowTitle('Schedule Board')
	#widget.setWindowIcon(qicons2.launcher.calendar.getQIcon())
	widget.setWindowIcon(qicons2.view.calendar_color.getQIcon())
	widget.resize(800,1000)
	widget.show()
	app.exec_()

if __name__=='__main__':
	main()