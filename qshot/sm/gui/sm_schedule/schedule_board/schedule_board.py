#!/usr/bin/python
# -*- coding: utf-8-*-
import time
import datetime as dt

# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

from qshot.qt import QtGui,Qc,Qt
from qshot.qt import QtGui,QtCore
import qshot.qt.qthelpers as qth
from qshot.qt.QtGui import QWidget,QVBoxLayout,QHBoxLayout,QLabel,QSpacerItem,QColor
from qshot.qt.widgets.separator import Separator
import qshot.config._stupid_gui_config as config_gui
import qshot.config.tasks as config_tasks
import qshot.icons2 as qicons
import qshot.ui.icons_gui.gui_qrc
from qshot.sm.gui.sm_schedule.schedule_board._schedule_board_ui import Ui_MainWindow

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
	shown = Qc.Signal()
	signal_loadShot = Qc.Signal(list)    # @2qr2-2
	signal_shotUpdated = Qc.Signal(dict) # @2qr2-2

	def __init__(self, parent=None, setFixedWidth=True, projectname='hakkebakke'):
		super(ScheduleBoard, self).__init__(parent)
		self._projectname = projectname

		if projectname=='hakkebakke':
			import qshot.sm.gui.sm_schedule.schedule_weeks_hakkebakke as chedule_weeks
		elif projectname=='solan2':
			import qshot.sm.gui.sm_schedule.schedule_weeks_solan2 as chedule_weeks
		else:
			import qshot.sm.gui.sm_schedule.schedule_weeks_solan3 as chedule_weeks

		self._week_module = chedule_weeks

		self.thumbnails = False
		self._shown = False
		self.DICT = self.__dict__

		self.config = {
		    'dayLabelHeight': 30,
		    'showThumbnails': True,

		    'emptySucker': 20,
		    'shotBoxSpacing': [2,5][True],
		    'shotSpacing': [5,15][True],
		    'shotBoxWidth': 138,
		    'shotBoxHeight': [20,105][True],
		    'thumbnailHeight': 72
		}

		self.html = ['']
		self.currentWeek = None

		self.gui = Ui_MainWindow()
		self.gui.setupUi(self)
		self.gui.scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
		self.gui.scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
##		if setFixedWidth:
		self.gui.shitWidget.setFixedWidth(860)

		toolbar = self._buildToolbar()

		dayLabels = DayLabelRow(self, self.config, self._week_module)
		self.gui.verticalLayout.insertWidget(0, dayLabels)

		self.commentBox = CommentBox(self)
		self.gui.centralwidget.layout().insertWidget(0, self.commentBox)

		sep = Separator(self)
		#sep.setFrameShadow(QtGui.QFrame.Plain)
		self.gui.verticalLayout.insertWidget(1, sep)

		layout = self.gui.shitWidget.layout()
		layout.setSpacing(0)
		self.unitColumn = UnitColumn(self, self.html, self.config, self._week_module)
		layout.insertWidget(2, self.unitColumn)
		self.dayColumns = {}

		for day in self._week_module.WEEKDAYS:
			dayColumn = DayColumn(self, day, self.html, self.config, self._week_module)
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
					shotEntry.signal_move_shot.connect(self.moveShot)

		self.boxes = {}
		self.boxes_by_day = {}
		self.boxes_by_unit = {}

		self.unit_horizontal_rows = {}
		for x in self._week_module.UNITS:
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

	def _buildToolbar(self):
		self.gui.weekCombo = QtGui.QComboBox()
		for week in self._week_module.WEEKS:
			self.gui.weekCombo.addItem('Week %i'%week)
		self.gui.weekCombo.currentIndexChanged[str].connect(self.setWeek)

		self.gui.chromeButton = QtGui.QPushButton('Week Summary')
		import qshot.icons2 as qicons2
		self.gui.chromeButton.setIcon(qicons2.apps.chrome.getQIcon())
		self.gui.chromeButton.clicked.connect(self.showWeekOverview)

		self.gui.chromeShotCards = QtGui.QPushButton('Week ShotCards')
		import qshot.icons2 as qicons2
		self.gui.chromeShotCards.setIcon(qicons2.apps.chrome.getQIcon())
		self.gui.chromeShotCards.clicked.connect(self.showWeekShotCards)

		self.gui.moveShotsButton = QtGui.QPushButton(' Move Shots ')
		self.gui.moveShotsButton.setIcon(qicons.arrow.thin_right_12.QIcon)
		self.gui.moveShotsButton.hide()
		def move_shots(slef):
			import qshot.sm.gui.sm_schedule.schedule_board_scratch as scra
			scra.move_shots(slef)
		self.gui.moveShotsButton.clicked.connect(lambda *x: move_shots(self))

		self.gui.showThumbnails = QtGui.QCheckBox('Show Thumbnails')
		self.gui.showThumbnails.setChecked(True)
		self.gui.showThumbnails.clicked.connect(self.toggleThumbnails)

		self.gui.fuckFast = QtGui.QCheckBox('Faster Load beta')
		self.gui.fuckFast.setChecked(True)
		self.gui.fuckFast.clicked.connect(self.reload)
		self.gui.fuckFast.hide()

		def show_weekly_output(*x):
			import qshot.sm.gui.sm_schedule.weekly_output.weekly_output_gui as gui
			os.startfile(gui.__file__.replace('.pyc','.pyw'))

		self.gui.weeklyButton = QtGui.QPushButton(' Weekly Output ')
		self.gui.weeklyButton.hide()
		self.gui.weeklyButton.setIcon(qicons2.view.bar_chart_grey.QIcon)
		self.gui.weeklyButton.clicked.connect(show_weekly_output)

		layout = self.gui.toolBar#self.gui.toolbarWidget.layout()
		for b in [self.gui.weekCombo, self.gui.chromeButton, self.gui.chromeShotCards,
				  self.gui.moveShotsButton, self.gui.showThumbnails, self.gui.fuckFast,
				  self.gui.weeklyButton, self.gui.moveShotsButton]:
			layout.addWidget(b)
			layout.addWidget(QtGui.QLabel('  '))


	def setWeek(self, week):
		tm = time.time()
		self.setCursor(Qt.BusyCursor)
		if isinstance(week, basestring) and 'Week' in week:
			week = int(week.split(' ')[1])
		qth.setValue(self.gui.weekCombo, 'Week %s'%week, True)

		self.setWindowTitle('Schedule Board - Week %i' % week)
		self.html[0] = '<h3>%s</h3>'%week
		self.currentWeek = week
		self.commentBox.setWeek(week)

		if self._projectname=='solan2':
			shots = self._week_module.get_shots_by_week()
			shots = shots[week]
		else:
			shots = self._week_module.get_shots_by_week(week)

		self.setValues(shots)
		for row in self.unit_horizontal_rows.values():
			row.fitHeight()
		print 'LOAD', round(time.time()-tm, 3)
		self.setCursor(Qt.ArrowCursor)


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
		self.setCursor(Qt.BusyCursor)
		QtGui.QApplication.processEvents()
		shot = Shot.find_one(Shot.id==shot_id)
		date = self._week_module.days_by_week[self.currentWeek][day_name]
		shot.sched_date = date['date']
		shot.sched_unit = unit
		shot.commit()
		self.signal_shotUpdated.emit({'id': shot.id,
		                              'sched_date': shot.sched_date,
		                              'sched_unit': shot.sched_unit})
		self.reload()
		self.setCursor(Qt.ArrowCursor)

	def removeShot(self, day, unit, shot):
		print 'removeShot', day, unit, shot
		shot.sched_date = None
		shot.sched_unit = None
		shot.commit()
		self.reload()

	def moveShot(self, direction, unit_shots, shot):
		print direction, unit_shots, shot
		currentIndex = unit_shots.index(shot)
		if direction == 'up':
			unit_shots.insert(currentIndex-1, unit_shots.pop(currentIndex))
		else:
			unit_shots.insert(currentIndex+1, unit_shots.pop(currentIndex))
		for i, s in enumerate(unit_shots):
			strip_hours = dt.datetime.combine(s.sched_date.date(), dt.time())
			s.sched_date = strip_hours + dt.timedelta(hours=i)
		#print '\n'.join(['%s/%s' % (x.code, x.sched_date)
		#                 for x in unit_shots])
		shot.commit()
		self.reload()

	def showWeekOverview(self, *x):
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

	def showWeekShotCards(self, *x):
		import qshot.programs.dragon.shotcards2.weekly_overview as weekly_overview
		weekly_overview.main(self.commentBox.week, startfile=True)

	def toggleThumbnails(self, show):
		self.config.update({
		    'showThumbnails': show,
		    'shotBoxHeight': [30,105][show],
		    'shotSpacing': [2,15][show],
		    'thumbnailHeight': 72
		})
		self.reload()

	def resizeEvent(self, event):
		super(ScheduleBoard, self).resizeEvent(event)
		print self.width()

	def showEvent(self, event):
		super(ScheduleBoard, self).showEvent(event)
		if not self._shown:
			self._shown = True
			self.shown.emit()



class UnitColumn(QWidget):
	def __init__(self, parent, html, config, _week_module):
		assert parent is not None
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
		for unit in _week_module.UNITS:
			self.html.append([])
			self.labels[unit] = UnitLabel(self, unit, self.html[-1], self.config)
			layout.addWidget(self.labels[unit])
			layout.addWidget(Separator(self))
		self.html.append('</div>')
		layout.addItem(QSpacerItem(1, 1, QtGui.QSizePolicy.Fixed,
		                           QtGui.QSizePolicy.Expanding))


class UnitLabel(QWidget):
	def __init__(self, parent, unit, html, config):
		assert parent is not None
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
	def __init__(self, parent, config, _week_module):
		assert parent is not None
		super(DayLabelRow, self).__init__(parent)
		layot = QtGui.QHBoxLayout()
		self.config = config
		_setMargins(self)
		_setMargins(layot)
		self.setLayout(layot)
		self.setMaximumHeight(30)
		layot.addItem(QtGui.QSpacerItem(50, 1, QtGui.QSizePolicy.Fixed))

		for day in _week_module.WEEKDAYS:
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
	def __init__(self, parent, day, html, config, _week_module):
		assert parent is not None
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
		for unit in _week_module.UNITS:
			self.html.append([])
			box = UnitBox(self, day, unit, self.html[-1], self.config)
			layout.addWidget(box)
			layout.addWidget(Separator(self))
			self.units[unit] = box
		self.html.append('</div>')

	def setValues(self, units):
		for unit, shots in units.items():
			self.units[unit].setValues(shots)

#from qshot.qt.widgets.accordion import AccordionItem

from qshot.config._stupid_gui_config import look
COLORS = look['colors']['accordion']

class UnitHorizontalRow(object):
	def __init__(self, parent, label, config):
		assert parent is not None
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
	dragEntered = Qc.Signal()
	signal_add_shot = Qc.Signal(str, int, int)

	def __init__(self, parent, day, unit, html, config):
		assert parent is not None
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
			box.setShot(None)
			del(box.html[:])

		for i,s in enumerate(shots):
			if i >2:
				print 'not enough'
				continue

			self._boxes[i].setShot(s)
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

import qshot.qt.tank.playback_label as plb
class ShotBox(plb.ShotgunPlaybackLabel):
	signal_add_shot = Qc.Signal(str, int, dict)
	signal_remove_shot = Qc.Signal(str, int, object)
	signal_move_shot = Qc.Signal(str, list, object)
	signal_load_shot = Qc.Signal(str, int, dict)

	def __init__(self, parent, day, unit, html, config):
		assert parent is not None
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
		self._shot =  None

		self._collapsed = 1
		self._custom_icon = False
		self._showClearButton = True
		self._underMouse = False

		self._menu1 = ShotMenu1(self)
		self._menu2 = ShotMenu2(self)

	def setShot(self, shot):
		self._shot = shot
		if shot:
			assets = sorted(shot.assets, key=lambda x: (x['type'],x['code'].lower()))
			if assets:
				text = ['<table>']
				text = []
				for ass in assets:
					#'<img src=":/icons/transparent.png" width=10px>'
					text.append((u'<b>{code}</b> '
					             u'<font color=grey>({type})</font>').format(**ass.__dict__))

				#text.append('</table>')
				assets = '<br><i>Assets:</i><br>' + '<br>'.join(text)
			else:
				assets = '<i>Assets:</i> None'

			text = (u'<b>{code}</b><br>'
			        u'{frames} frames ({seconds}onds)<br>'
			        u'{assets}').format(code=shot.code, frames=shot.cut_duration,
			                           seconds=shot.seconds, assets=assets)
			self.setToolTip(text)


	def contextMenuEvent(self, event):
		if self._shot:
			self._menu1.exec_(event.globalPos())
		else:
			self._menu2.exec_(event.globalPos())

	def isCollapsed(self):
		return False

	def title(self):
		if self._shot:
			return self._shot['code']
##			return '%s-%s %s' % (int(self._shot['code'][1:4]),
##			                     int(self._shot['code'][8:11]),
##			                     str(self._shot['sched_date']))
		return ''

	def _emit_add_shot(self):
		self.signal_add_shot.emit(self.day, self.unit)

	def _emit_remove_shot(self):
		self.signal_remove_shot.emit(self.day, self.unit, self._shot)

	def _emit_move_shot(self, direction):
		self.signal_move_shot.emit(direction, self.parent().shots, self._shot)

	def isDraggable(self, event):
		if not QtGui.QApplication.mouseButtons() == Qt.LeftButton:
			return False
		if not self._shot:
			return False
		if event.button() == Qt.MiddleButton:
			return True
		return self.thumbnailRect(upperEnd=False).contains(self.mapFromGlobal(QtGui.QCursor.pos()))


	def mousePressEvent(self, event):
		if QtGui.QApplication.mouseButtons() == Qt.RightButton:
			return super(ShotBox, self).mousePressEvent(event)

		if not self._shot:
			# let's just assume user pressed an empty box
			# todo: I forgot how self._shot is set
			super(ShotBox, self).mousePressEvent(event)
			return

		if self.playRect().contains(self.mapFromGlobal(QtGui.QCursor.pos())):
			self.repaint()
			self.play()

		elif self.labelRect().contains(self.mapFromGlobal(QtGui.QCursor.pos())):
			#self.signal_load_shot.emit(self._shot)
			hahahaha_what_a_lazy_bastard = \
			    self.parent().parent().parent().parent().parent().parent().parent().parent()
			hahahaha_what_a_lazy_bastard.signal_loadShot.emit([self._shot])

		elif self.isDraggable(event):
			r = self.rect()
			pixmap = QtGui.QPixmap.grabWidget(self, Qc.QRect(r.x()+5,r.y(),r.width(),r.height()))

			# create the mimedata
			mimeData = Qc.QMimeData()
			mimeData.setText(self._shot['code'])
			mimeData.setData('entity_type', 'Shot')
			mimeData.setData('shot_id', str(self._shot['id']))

			# create the drag
			drag = QtGui.QDrag(self)
			drag.setMimeData(mimeData)
			drag.setPixmap(pixmap)
			drag.setHotSpot(event.pos())

			if not drag.exec_():
				pass#self._accordionWidget.emitItemDragFailed(self)

		super(ShotBox, self).mousePressEvent(event)

	def mouseReleaseEvent(self, event):
		if self.playRect().contains(self.mapFromGlobal(QtGui.QCursor.pos())):
			self.repaint()
		return super(ShotBox, self).mouseReleaseEvent(event)


	def mouseMoveEvent(self, event):
		localCursor = self.mapFromGlobal(QtGui.QCursor.pos())
		if self._shot:
			if self.labelRect().contains(localCursor):
				self.setCursor(Qt.PointingHandCursor)
			elif self.playRect().contains(localCursor):
				self.setCursor(Qt.PointingHandCursor)
			elif self.thumbnailRect(upperEnd=False).contains(localCursor):
				self.setCursor(Qt.OpenHandCursor)
			else:
				self.setCursor(Qt.ArrowCursor)
		else:
			self.setCursor(Qt.ArrowCursor)

	CALLED = 0
	def paintEvent( self, event ):
		if not self._shot:
			return
		self.CALLED += 1

		painter = QtGui.QPainter()
		painter.begin( self )

		RECT = self.rect()
		x, y, w, h = RECT.x(), RECT.y(), RECT.width(), RECT.height()
##		roundness = 4

		self._paintShotName(painter, x, y, w)#, height_offset, h, roundness)

		# draw border around title rect
		#if COLORS['show_border']:

		if self.config['showThumbnails']:
			thumbnail = self._shot.thumbnail
			if thumbnail and thumbnail['thumbnail_path']:
				img = thumbnail['thumbnail_path']
				if '%' in img:
					img = img % 128
				pixmap = QtGui.QPixmap(img)
				painter.drawPixmap(x + self.config['shotBoxSpacing'],
				                   y + self.config['shotBoxSpacing'],
				                   pixmap)
			else:
				self
		self._paintBorder(painter, x, y, w)

		try:
			# set up semi transparent backdrop
			painter.setRenderHint(QtGui.QPainter.Antialiasing)

			# draw image
			painter.translate((painter.device().width() / 2) - (self._play_icon.width()/2),
					          (painter.device().height() / 2) - (self._play_icon.height()/2) - 10)

			if self._hover:
				if QtGui.QApplication.mouseButtons() == Qt.LeftButton:
					painter.drawPixmap( QtCore.QPoint(0, 0), self._play_icon)
				else:
					painter.drawPixmap( QtCore.QPoint(0, 0), self._play_icon_inactive)

		finally:
			painter.end()

		super(ShotBox, self).paintEvent(event)


	def thumbnailRect(self, rect=None, upperEnd=False):
		rect = rect or self.rect()
		return Qc.QRect(rect.x() + self.config['shotBoxSpacing'],
		                rect.x() + self.config['shotBoxSpacing'],
		                128, [77,20][upperEnd])

	def playRect(self):
		rect = self.rect()
		return QtCore.QRect(rect.x() + (self.width() / 2) - (self._play_icon.width()/2),
		                    rect.y() + (self.height() / 2) - (self._play_icon.height()/2) - 10,
		                    41, 41)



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
		rect = Qc.QRect( x+1, y+1, w-1, y+cnf['shotBoxHeight']-5)
		painter.fillRect(rect, QColor(*COLORS['headerColor']))
##		#painter.fillRect(rect, QColor('red'))
##		if cnf['showThumbnails']:
##			y = y + cnf['thumbnailHeight'] + cnf['shotBoxSpacing'] * 2
##		else:
##			y += cnf['shotBoxSpacing']

		if self._shot._SHOOT_TASK:
			if 	self._shot._SHOOT_TASK.status:
				status = STATUSES.get(self._shot._SHOOT_TASK.status)
				if status:
					pixmap = status.icon.getQPixmap()
					icon_y = y+5
					if self.config['showThumbnails']:
						icon_y = y + cnf['thumbnailHeight'] + cnf['shotBoxSpacing'] * 2
					painter.drawPixmap(x + cnf['shotBoxSpacing'], icon_y, pixmap)

		pen = QtGui.QPen(QtGui.QColor(*COLORS['textColor'])) # QtGui.QPalette.Shadow
		painter.setPen(pen)

		font = QtGui.QFont()
		font.setBold(True)
		painter.setFont(font)
		#if cnf['showThumbnails']:
		labelRect = self.labelRect()
		painter.drawText(labelRect,
		                 Qt.AlignLeft | Qt.AlignTop, self.title() )

		# draw seconds
		font = QtGui.QFont()
		painter.setFont(font)
		pen = QtGui.QPen(QtGui.QColor(150,150,150)) # QtGui.QPalette.Shadow
		painter.setPen(pen)
		#if cnf['showThumbnails']:
		painter.drawText(rect.x()+rect.width()-35,
		                 labelRect.y(), 30, 30,
		                 Qt.AlignRight | Qt.AlignTop,
		                 self._shot['seconds'][:-4])

	def labelRect(self, rect=None):
		rect = rect or self.rect()
		cnf = self.config
		if cnf['showThumbnails']:
			y = rect.y() + cnf['thumbnailHeight'] + cnf['shotBoxSpacing'] * 2
		else:
			y = rect.y() + cnf['shotBoxSpacing']
		return Qc.QRect(rect.x() + cnf['shotBoxSpacing'] + 16, y,  self.width(),  16)

	def play(self):
		import qshot.gui.main_config as main_config
		import qshot.programs.rv.rv as rv
		import qshot.reader_new as read3

		self.config_global = main_config.Config(self)
		self.page_type = 'Shot'

		shotlist = [self._shot.extract().copy()]
		read3.add_master_version_to_shot(shotlist, inject=True)

		playback, playlist = rv.get_playlist_from_shotlist(self, shotlist)
		rv.Rv(playlist).play()




class ShotMenu1(QtGui.QMenu):
	def __init__(self, parent):
		assert parent is not None
		super(ShotMenu1, self).__init__(parent)
		#box = self.parent()
		#action = qth.makeAction(self, u"Add shot",
		#                        lambda *x: self.parent()._emit_add_shot())
		action = qth.makeAction(self, "Play",
		                        lambda *x: self.parent().play(),
		                        qicons.film.play_smallArrow_darktheme)
		action = qth.makeAction(self, "Move Up",
		                        lambda *x: self.parent()._emit_move_shot('up'),
		                        qicons.arrow.thin_up_8)
		action = qth.makeAction(self, "Move Down",
		                        lambda *x: self.parent()._emit_move_shot('down'),
		                        qicons.arrow.thin_down_8)
		action = qth.makeAction(self, "Remove shot",
		                        lambda *x: self.parent()._emit_remove_shot(),
		                        qicons.actions.kill)
##			qth.makeAction(self, u"Add Day",
##			               qicons.arrow.thin_right_12)
##			qth.makeAction(self, u"Remove Day",
##			               qicons.arrow.thin_left_12)

class ShotMenu2(QtGui.QMenu):
	def __init__(self, parent):
		assert parent is not None
		super(ShotMenu2, self).__init__(parent)
		action = qth.makeAction(self, u"Add shot", lambda *x: self.parent()._emit_add_shot())


	#moveShotsWidget.goBaby.

##	message = 'Do you want to move the following shot%s to today?\n' % ['','s'][len(overdue)>1]
##	message += '\n'.join(overdue_names)

##	question = QtGui.QMessageBox.question(widget, 'Move Shots', message,
##	                                      QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
##	                                      QtGui.QMessageBox.Yes )
##	if question==QtGui.QMessageBox.Yes:
##		print 'YEAH'
##

from qshot.qt.widgets.auto_resizing_text_edit import AutoResizingTextEdit
class CommentBox(QtGui.QWidget):
	def __init__(self, parent):
		assert parent is not None
		super(CommentBox, self).__init__(parent)
		self.week = None
		lay1 = QtGui.QHBoxLayout(self)
		#lay2 = QtGui.QHBoxLayout()
		lay1.setContentsMargins(0,0,0,0)
		#lay2.setContentsMargins(0,0,0,0)

		self.textEdit = AutoResizingTextEdit(self)
		self.textEdit.setStyleSheet('color:yellow')
		self.textEdit.setTabChangesFocus(True)
		self.textEdit.textChanged.connect(self.onTextChanged)

		self.saveButton = QtGui.QPushButton('Save')
		self.cancelButton = QtGui.QPushButton('Cancel')
		self.saveButton.setStyleSheet('QPushButton {\n	padding: 4px;\n	font-weight: bold;\n    background: #4479BA;\n    color:  white;\n    border: solid 1px #20538D;\n    border-radius: 4px;\n }\nQPushButton::hover {\n    background: orange;\n	color: black;\n }\nQPushButton::disabled {\n    background:  rgb(85,85,85);\n	color:  rgb(125,125,125);\n }')
		self.cancelButton.setStyleSheet('QPushButton {\n	padding: 4px;\n	font-weight: bold;\n    background: rgb(100,100,100);\n    color: #FFF;\n    border: solid 1px #20538D;\n    border-radius: 4px;\n }\nQPushButton::hover {\n    background: orange;\n	color: black;\n }\nQPushButton::checked {\n    background: red;\n	color: white;\n }\nQPushButton::disabled {\n    background:  rgb(85,85,85);\n	color:  rgb(125,125,125);\n }')
		self.saveButton.hide()
		self.cancelButton.hide()
		self.cancelButton.clicked.connect(self.cancelEditing)
		self.saveButton.clicked.connect(self.save)

		lay1.addWidget(self.textEdit)
		#lay1.addLayout(lay2)
		#lay2.addItem(QtGui.QSpacerItem(1, 2, QtGui.QSizePolicy.Expanding,
		#                           QtGui.QSizePolicy.Minimum))
		lay1.addWidget(self.saveButton)
		lay1.addWidget(self.cancelButton)

	def setWeek(self, week):
		self.week = week
		self.saveButton.hide()
		self.cancelButton.hide()
		if week:
			import qshot.api.db as db
			entry = db.execute_query(("SELECT code, text FROM Activity "
			                          "WHERE code='hakkebakke_schedule_week_%i'") % week)
			if entry:
				qth.setValue2(self.textEdit, entry[0]['text'])
				self.textEdit.updateGeometry()
				return
		qth.setValue2(self.textEdit, '')
		self.textEdit.updateGeometry()

	def onTextChanged(self, *x):
		self.saveButton.show()
		self.cancelButton.show()

	def cancelEditing(self):
		self.textEdit.setPlainText('')
		self.saveButton.hide()
		self.cancelButton.hide()

	def save(self):
		import qshot.sql.model as m
		entry = m.Activity.find(
		    m.Activity.code=='hakkebakke_schedule_week_%i' % self.week)
		if entry:
			entry = entry[0]
		else:
			entry = m.Activity(code='hakkebakke_schedule_week_%i' % self.week,
			                   project_id=958)
			entry.add_to_session()

		entry.text = self.textEdit.toPlainText()
		entry.commit()
		self.saveButton.hide()
		self.cancelButton.hide()

def main(parent=None, standalone=False, showImmediately=False,
         show=True, defaultWidth=900, defaultHeight=1000, projectname=''):
	#shot = self._week_module.get_shots_by_week()
	import qshot.icons2 as qicons2
	if standalone:
		qapp = QtGui.QApplication([])

	widget = ScheduleBoard(parent, projectname=projectname)
	widget.setWindowTitle('Schedule Board')
	widget.setWindowIcon(qicons2.view.calendar_color.getQIcon())
	if defaultWidth:
		widget.resize(defaultWidth,defaultHeight)
	if showImmediately:
		widget.show()

	from qshot.qt.darkscheme import applyScheme
	applyScheme(widget)
	if widget._week_module.CURRENT_WEEK:
		widget.setWeek('Week %i' % widget._week_module.CURRENT_WEEK)
	else:
		widget.setWeek('Week 1')
	#widget.setWindowIcon(qicons2.launcher.calendar.getQIcon())
	if show:
		widget.show()
	if standalone:
		qapp.exec_()
	return widget

if __name__=='__main__':
	main(None, True, projectname='solan3')