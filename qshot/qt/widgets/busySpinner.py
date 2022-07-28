'''
https://github.com/markreidvfx/project_browser

Copyright (C) 2011 Mark Reid <mindmark@gmail.com>
'''

#This file is part of Project Browser.

#Project Browser is free software: you can redistribute it and/or modify
#it under the terms of the GNU General Public License as published by
#the Free Software Foundation, either version 3 of the License, or
#(at your option) any later version.

#Project Browser is distributed in the hope that it will be useful,
#but WITHOUT ANY WARRANTY; without even the implied warranty of
#MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#GNU General Public License for more details.

#You should have received a copy of the GNU General Public License
#along with Project Browser.  If not, see <http://www.gnu.org/licenses/>.


from __future__ import division
import sys
import os
from qshot.qt.QtGui import *
from qshot.qt.QtCore import *
#from qshot.qt.Qt import *

#import utilities


def get_indicator_pixmaps(width=64,height=64,color=None):

    if not color:
        color = QColor(102, 205, 170)

    pixmaps = []


    for angle in xrange(0,360,30):
        #prinxt angle

        image = QPixmap(width,height)
        image.fill(Qt.transparent)

        painter = QPainter()
        painter.begin(image)

        painter.setRenderHint(QPainter.Antialiasing)

        width = min([image.width(),image.height()])

        outerRadius = (width-1)*0.5
        innerRadius = (width-1)*0.5*0.38

        capsuleHeight = outerRadius - innerRadius
        if width > 32:
            capsuleWidth  =  capsuleHeight *.23
        else:
            capsuleWidth = capsuleHeight *.35

        capsuleRadius = capsuleWidth//2.0


        for i in xrange(12):
            color.setAlphaF(1.0 - (i//12.0))

            painter.setPen(Qt.NoPen)

            painter.setBrush(color)
            painter.save()

            painter.translate(image.rect().center())
            painter.rotate(angle - i*30.0)

            painter.drawRoundedRect(-capsuleWidth*0.5,
                                    -(innerRadius+capsuleHeight),
                                     capsuleWidth, capsuleHeight,
                                     capsuleRadius, capsuleRadius)
            painter.restore()


        painter.end()


        pixmaps.append(image)


    return pixmaps


class Busy_QEdit(QLineEdit):

    def __init__(self,parent=None, gradient=True, startAnimation=False):
        super(Busy_QEdit,self).__init__(parent)

        self.angle = 0
        #self.color = QColor(102, 205, 170)
        self.color = QColor(125,161,200)
        self.delay = 100

        self.timer_id = None
        self.gradient = gradient

        if startAnimation:
            self.startAnimation()



    def startAnimation(self):

        if not self.timer_id:
            #prinxt 'starting timer'
            self.angle = 0
            self.timer_id = self.startTimer(self.delay)


    def stopAnimation(self):

        if self.timer_id:
            self.killTimer(self.timer_id)
            self.timer_id = None
            self.update()


    def timerEvent(self,event):

        self.angle = (self.angle + 30) % 360

        self.update()

        QLineEdit.timerEvent(self,event)

    def contextMenuEvent(self,event):


        #QMenu.actions

        menu = self.createStandardContextMenu()

        actions = menu.actions()

        #reveal_action = QAction("Show in %s" % utilities.filebrowser_name().capitalize(),self)
        reveal_action = QAction("Show in Explorer",self)


        self.connect(reveal_action, SIGNAL('triggered()'),self.reveal_path)
        action = menu.insertAction(actions[0],reveal_action)
        menu.insertSeparator(actions[0])
        #menu.addAction("Go to Location")
        menu.exec_(event.globalPos())

    def reveal_path(self):
        path = str(self.text())

        if os.path.exists(path):
            os.startfile(path)

            #utilities.show_file_in_folder(path)

    def paintEvent(self,event):

        QLineEdit.paintEvent(self,event)
        if self.timer_id:
            self.paintBusy()

    def paintBusy(self):

        painter = QPainter()
        painter.begin(self)

        painter.setRenderHint(QPainter.Antialiasing)

        width = self.height()
        outerRadius = (width-1)*0.5
        innerRadius = (width-1)*0.5*0.38

        capsuleHeight = outerRadius - innerRadius
        if width > 32:
            capsuleWidth  =  capsuleHeight *.23
        else:
            capsuleWidth = capsuleHeight *.35

        capsuleRadius = capsuleWidth//2.0


        rect = QRectF(self.rect())
        center = rect.center()
        y = center.y()
        x = rect.right() - outerRadius


        rect.moveLeft(rect.width() * .5)

        if self.gradient:
            linearGradient = QLinearGradient(rect.bottomLeft(), rect.bottomRight())
            linearGradient.setColorAt(0.0, QColor(255,255,255,0))
            linearGradient.setColorAt(0.5, QColor(176,226,255,225))
            linearGradient.setColorAt(1.0, QColor(0,0,0,0))

        painter.setPen(Qt.NoPen)

        if self.gradient:
            painter.setBrush(linearGradient)

        painter.drawRoundedRect(rect,10,10)

        for i in xrange(12):
            color = self.color

            color.setAlphaF(1.0 - (i//12.0))

            painter.setPen(Qt.NoPen)

            painter.setBrush(color)
            painter.save()

            painter.translate(x,y)
            painter.rotate(self.angle - i*30.0)

            painter.drawRoundedRect(-capsuleWidth*0.5,
                                    -(innerRadius+capsuleHeight),
                                     capsuleWidth, capsuleHeight,
                                     capsuleRadius, capsuleRadius)
            painter.restore()

        painter.end()



class Busy_Indicator_Widget(QWidget):

    def __init__(self,parent=None, startAnimation=False):
        super(Busy_Indicator_Widget,self).__init__(parent)

        self.angle = 0
        self.color = QColor(102, 205, 170)
        self.delay = 100

        self.timer_id = None

        if startAnimation:
            self.startAnimation()
        #self.isRunning = False

        #self.setM

        #self.startTimer(self.delay)
        #self.timer = QTimer()
        #self.connect(self.timer, SIGNAL(' timeout ()'),self.timerEvent)
        #self.timer.start(300)

    def startAnimation(self):
        if not self.timer_id:
            #prinxt 'starting timer'
            self.angle = 0
            self.timer_id = self.startTimer(self.delay)


    def stopAnimation(self):
        if self.timer_id:
            self.killTimer(self.timer_id)
            self.timer_id = None
            self.update()
# qload: Stupid spinner wont show when hidden by default
##    def show(self):
##        super(Busy_Indicator_Widget, self).setVisible(True)
##        if self.timer_id:
##            self.killTimer(self.timer_id)
##            self.timer_id = None
##        self.startAnimation()
##
##    def hide(self):
##        super(Busy_Indicator_Widget, self).setVisible(False)
##        self.stopAnimation()


    def timerEvent(self,event):

        self.angle = (self.angle + 30) % 360

        self.update()

    def sizeHint(self):
        return QSize(20,20);

    def paintEvent(self,event):
        painter = QPainter()
        painter.begin(self)

        painter.setRenderHint(QPainter.Antialiasing)

        width = min([self.width(),self.height()])

        outerRadius = (width-1)*0.5
        innerRadius = (width-1)*0.5*0.38

        capsuleHeight = outerRadius - innerRadius
        if width > 32:
            capsuleWidth  =  capsuleHeight *.23
        else:
            capsuleWidth = capsuleHeight *.35

        capsuleRadius = capsuleWidth//2.0


        if self.timer_id:

            for i in xrange(12):
                color = self.color

                color.setAlphaF(1.0 - (i//12.0))

                painter.setPen(Qt.NoPen)

                painter.setBrush(color)
                painter.save()

                painter.translate(self.rect().center())
                painter.rotate(self.angle - i*30.0)

                painter.drawRoundedRect(-capsuleWidth*0.5,
                                        -(innerRadius+capsuleHeight),
                                         capsuleWidth, capsuleHeight,
                                         capsuleRadius, capsuleRadius)
                painter.restore()
        else:
            for i in xrange(12):
                #color = self.color

                #color.setAlphaF(1.0 - (i/12.0))
                color = QColor(0,0,0)
                color.setAlphaF(.2)

                painter.setPen(Qt.NoPen)

                painter.setBrush(color)
                painter.save()

                painter.translate(self.rect().center())
                painter.rotate(self.angle - i*30.0)

                painter.drawRoundedRect(-capsuleWidth*0.5,
                                        -(innerRadius+capsuleHeight),
                                         capsuleWidth, capsuleHeight,
                                         capsuleRadius, capsuleRadius)
                painter.restore()


        painter.end()

"""
from shot.toolbar


class Spinner(busySpinner.Busy_Indicator_Widget):
	def __init__(self, parent, label):
		super(Spinner, self).__init__(parent)
		self._label = label
		#self.thread_manager = None

	def on_thread_started(self, thread_manager):
		self.startAnimation()
		self.show()
		if len(thread_manager.running_threads)>1:
			self._label.show()
		self.set_label_and_tooltip(thread_manager)
		#QtGui.QApplication.pro2cessEvents()
		#self.thread_manager = thread_manager

	def on_thread_stopped(self, thread_manager):
		thread_count = len(thread_manager.running_threads)
		if thread_count == 0:
			self.hide()
			self._label.hide()
			self.stopAnimation()
		self.set_label_and_tooltip(thread_manager)
		#self.set_thread_counter(thread_manager)

	def set_label_and_tooltip(self, thread_manager):
		running_threads = list(thread_manager.running_threads.values())
		count = len(running_threads)
		self._label.setText(['',str(count)][count>1])

		#thread_descriptions = []
		#for t in running_threads
		# round(time.time()-t.time_started, 3)
		tooltip = '\n'.join(sorted([t.description for t in running_threads]))
		#    ['%s - %s' % (t.description, round(time.time()-t.time_started, 3))\
		#               for t in running_threads]))
		self.setToolTip('<font color=white>'+tooltip)
		self._label.setToolTip('<font color=white>'+tooltip)

##	def set_thread_counter(self, thread_manager):
##		running_threads = thread_manager.running_threads
##		count = len(thread_manager.running_threads)
##		self._label.setText(str(count))
"""
if __name__=='__main__':
    from qshot.qt.launch import launch
    launch(Busy_QEdit, startAnimation=True, gradient=False, dark=True, sysexit=False)
    launch(Busy_Indicator_Widget, startAnimation=True, dark=True, sysexit=False)
##    qapp = QApplication([])
##    widget = QWidget()
##    x = Busy_QEdit(widget, True)
##    widget.show()
##    qapp.exec_()
