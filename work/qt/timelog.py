from __future__ import division
from __future__ import print_function

import time
import os
import datetime as dt
import sys
import sip
sip.setapi(u'QDate', 2)
sip.setapi(u'QDateTime', 2)
sip.setapi(u'QString', 2)
sip.setapi(u'QTextStream', 2)
sip.setapi(u'QTime', 2)
sip.setapi(u'QUrl', 2)
sip.setapi(u'QVariant', 2)

from PyQt4 import QtGui,QtCore,Qt, uic

class CONSTANTS:
	idle        = 'idle'
	running     = 'running'
	paused      = 'paused'
	stopped     = 'stopped'
	stateColors = None
	titleLabelWidth = 66
	timeFieldWidth = 66
	timeFieldFontSize = 10

	def stateColor(self, what):
		if not self.stateColors:
			self.__class__.stateColors = {
			    self.idle:    QtGui.QBrush(QtGui.QColor('grey')),
			    self.paused:  QtGui.QBrush(QtGui.QColor('orange')),
			    self.running: QtGui.QBrush(QtGui.QColor('green')),
			    self.stopped: QtGui.QBrush(QtGui.QColor('red'))}
		return self.stateColors[what]


class TimerRow(QtGui.QWidget):
	def __init__(self, parent, step, today='Mon'):
		super(TimerRow, self).__init__(parent)
		lay = QtGui.QHBoxLayout(self)
		self.setLayout(lay)

		self.stepLabel = QtGui.QLabel(step, self)
		self.stepLabel.setFixedWidth(CONSTANTS.titleLabelWidth)

		self.startButton = StartButton(self)

		self.stepRowLayout = QtGui.QHBoxLayout()
		self.stepRowLayout.setSpacing(10)

		self.timeFields = {}
		for day in ('Mon','Tue','Wed','Thu','Fri','Sat','Sun'):
			self.timeFields[day] = TimeField(self)
			self.stepRowLayout.addWidget(self.timeFields[day])


		self.debugLabel = QtGui.QLabel(self)
		self.debugLabel.setStyleSheet('color:grey')

		lay.addWidget(self.stepLabel)
		lay.addWidget(self.startButton)
		lay.addItem(QtGui.QSpacerItem(10, 1, QtGui.QSizePolicy.Fixed,
		                              QtGui.QSizePolicy.Minimum))
		lay.addLayout(self.stepRowLayout)
		lay.addWidget(self.debugLabel)
		lay.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum))

##		self.startButton.clcked.connect(self.toggle)
##
##	def toggle(self)

class StartButton(QtGui.QPushButton):
	def __init__(self, parent):
		super(StartButton, self).__init__(parent)
		self.setCheckable(True)
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(r"C:\qvisten_pipeline\qshot-dev\scripts\timelog\stopwatch.png"))
		self.setIcon(icon)

class TimeField(QtGui.QDoubleSpinBox):
	def __init__(self, parent):
		super(TimeField, self).__init__(parent)
		self.setButtonSymbols(QtGui.QAbstractSpinBox.NoButtons)


class TimeLogWindow(QtGui.QMainWindow):
	def __init__(self, parent=None, lazy=False):
		super(TimeLogWindow, self).__init__()
		if not lazy:
			self.build()

		self.timer = TimerThread(self, 'work')
		self.timer.message.connect(self.refresh)
		self.timer.start()
		##self.gui.startButton.clcked.connect(self.toggle)
		##self.gui.pauseButton.clcked.connect(self.pause)

	def build(self):
		self._mainWidget = QtGui.QWidget(self)
		self._mainLayout = QtGui.QVBoxLayout(self._mainWidget)
		self.setCentralWidget(self._mainWidget)

		self.shotLabel = QtGui.QLabel('q001.0_s001.0')
		self.shotLabel.setStyleSheet('font-size:20px;color:grey;font-weight:bold')
		self._mainLayout.addWidget(self.shotLabel)

		line = QtGui.QFrame(self)
		line.setFrameShape(QtGui.QFrame.HLine)
		line.setFrameShadow(QtGui.QFrame.Sunken)
		self._mainLayout.addWidget(line)
		line.setFixedHeight(1)

		self.dayRowLayout = QtGui.QHBoxLayout()
		self._mainLayout.addLayout(self.dayRowLayout)
		self.dayRowLayout.setSpacing(10)
		self.dayRowLayout.addItem(QtGui.QSpacerItem(140, 1, QtGui.QSizePolicy.Fixed,
		                                            QtGui.QSizePolicy.Minimum))
		self.dayLabels = {}

		today = dt.datetime.now().strftime('%a')
		for day in ('Mon','Tue','Wed','Thu','Fri','Sat','Sun'):
			lb = self.dayLabels[day] = QtGui.QLabel(day, self)
			lb.setFixedWidth(47)
			self.dayRowLayout.addWidget(lb)
			if day==today:
				lb.setStyleSheet('color:yellow')


		self.rows = {}
		for step in ('Setup','Anim','Plates'):
			self.rows[step] = TimerRow(self, step)# uic.loadUi(r"c:\qvisten_pipeline\qshot-dev\qshot\apps\timelog\ui\timelog_test.ui", self)
			self._mainLayout.addWidget(self.rows[step])

		self.logWidget = QtGui.QListWidget(self)
		self._mainLayout.addWidget(self.logWidget)
##		with open('ui/qdarkstyle.qss','r') as f:
##			styleshit = f.read()
##			self.setStyleSheet(styleshit)

	def toggle(self):
		if self.gui.startButton.isChecked():
			self.timer.setState('running')
			self.gui.timeWidget.setReadOnly(True)
			self.gui.timeWidget.setStyleSheet('background-color:lightgreen')
		else:
			self.pause()

	def pause(self):
		self.timer.setState('paused')
		self.gui.timeWidget.setReadOnly(False)
		self.gui.timeWidget.setStyleSheet('')
		if self.gui.startButton.isChecked():
			self.gui.startButton.setChecked(False)

	def refresh(self, name, state, seconds):
		datestr = dt.datetime.now()
		minutes = seconds/60
		hours = minutes / 60

		#if not self.gui.timeWidget.hasFocus():
		if state==CONSTANTS.running:
			self.gui.timeWidget.setValue(hours)

		text = ('%s - %s %s: %i seconds' %  (dt.datetime.now().strftime('%H.%M.%S'),
		                                     name, state, seconds))
		item = QtGui.QListWidgetItem(text)
		#item.setForeground(self.stateColors[state])
		self.logWidget.insertItem(0, item)

##		self.debugLabel.setText('%i seconds, %s minutes, %s hours' \
##		                   % (seconds, round(minutes, 1), round(hours, 2)))


class TimeControl(object):
	def __init__(self):
		self.seconds = 0
		self.minutes = 0
		self.hours = 0


class TimerThread(QtCore.QThread):
	message = QtCore.pyqtSignal(str, str, int)

	def __init__(self, parent, name, print_=True):
		super(TimerThread, self).__init__()
		self.seconds = 0
		self.iterations = 0
		self.state = 'idle'
		self.print_ = print_
		self.name = name
		self.changes = []

	def setState(self, what):
		self.state = what.strip().lower()
		if self.state=='stop':
			self.terminate()

	def run(self):
		while 1:
			if self.state=='running':
				self.seconds += 1

			if self.state=='paused':
				pass

			self.iterations += 1
			self.message.emit(self.name, self.state, self.seconds)
			time.sleep(1)


STYLESHEET = """
QDoubleSpinBox {
    border: 1px solid grey;
    padding: 2px; /* Give a bit of margin so the lineedit and label can be aligned */
    margin: 0px;
    background: #525252;
    font-style: normal;
    /*font-weight: bold;*/
    font-size: 12px;
}
/*
But highlight it is editable ( if it is ) on mouse hover
*/
QDoubleSpinBox:hover:!read-only:!focus {
    background-image: url(:/tk_multi_importcut/pencil_24.png);
    background-repeat: no-repeat;
    background-position: center right;
    background-origin: content;
    background-color: rgba(44, 147, 226, 25%);
}
/*
Highlight non editable fields by showing the crossed pencil
icon
*/
QDoubleSpinBox:hover:read-only:!focus {
    background-image: url(:/tk_multi_importcut/no_pencil_24.png);
    background-repeat: no-repeat;
    background-position: center right;
    background-origin: content;
}
/*
In edit mode, show it is a QLineEdit if it is not read only
*/
QDoubleSpinBox:focus:!read-only {
    border: 2px solid #2C93E2;
    border-radius: 2px;
    background: none;
    font-style: normal;
    font-weight: normal;
    padding: 0px; /* suppress alignment padding */
}
"""

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	window = TimeLogWindow()
	#from qshot.qt.darkscheme import applyScheme
	#applyScheme(window)
	window.show()
	qapp.exec_()



class Stopwatch_hackyTest(object):

	def __init__(self, print_=0):
		self.time = 0
		self.iterations = 0
		self.state = 'idle'
		self.print_ = print_
		self.changes = []
		self.control_file = r"C:\qvisten_pipeline\qshot-dev\qshot\apps\timelog\timelog1_control.txt"

	def start(self):
		while 1:
			with open(self.control_file, 'r') as f:
				text = f.read().strip()
				if text.startswith('RUN'):
					self.time += 1
					self.state = 'running'

				elif text.startswith('PAUSE'):
					self.state = 'paused'

				elif text.startswith('CHANGE'):
					change = int(text.split(' ')[1].strip())
					print('CHANGE %i + %i = %i' % (self.time, change, self.time+change))
					self.changes.append(change)
					self.time += change
					with open(self.control_file, 'w') as f:
						f.write('RUN')

				elif text.startswith('STOP'):
					self.stop()
					return

			self.iterations += 1
			time.sleep(1)

			if self.print_ and self.iterations % self.print_ == 0:
				self._print()

	def stop(self):
		self.state = 'stopped'
		self._print()

	def sleep(self, seconds): # separate method, so that we can mock it
		time.sleep(seconds)

	def _print(self):
		if self.print_:
			print('%s - %i seconds (%i iterations)' % (self.state.capitalize(),
				                                       self.time, self.iterations))


##	def state(self):
####		with open(self.control_file, 'r') as f:
####			text = f.read().strip()
####			if text.startswith('RUN'):
####				return 'running'
####			if text.startswith('RUN'):
####				return 'running'
##
##
##
####if __name__=='__main__':
####	watch = Stopwatch()
####	watch.start()
####	watch
##
##import thread
##
##def worker():
##	watch = Stopwatch(10)
##	watch.start()
##	print 'RUN to start the timer'
##
##if __name__=='__main__':
##	thread.start_new_thread(worker, ())
##	while True:
##		raw_input('gaga')


