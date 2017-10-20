#!/usr/bin/env python
# $RCSfile: imageviewer.py,v $ $Revision: 527a78cd8251 $ $Date: 2010/10/18 20:47:58 $

"""
Adapted from http://tpgit.github.io/MDIImageViewer/introduction.html.
Dont know the license.
"""

# ====================================================================

from __future__ import division
from __future__ import print_function
from __future__ import unicode_literals
from future_builtins import *

# ====================================================================

import os
import platform
import sys

import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.vlc.gui as vlcgui
ICONDIR = os.path.dirname(__file__) + '/icons/imageviewer/'
PARENT_TO_MAIN_WINDOW = True
# ====================================================================

class SynchableGraphicsView(QtGui.QGraphicsView):
	"""|QGraphicsView| that can synchronize panning & zooming of multiple
	instances.

	Also adds support for various scrolling operations and mouse wheel
	zooming."""

	def __init__(self, scene=None, parent=None):
		""":param scene: initial |QGraphicsScene|
		:type scene: QGraphicsScene or None
		:param QWidget: parent widget
		:type QWidget: QWidget or None"""
		if scene:
			super(SynchableGraphicsView, self).__init__(scene, parent)
		else:
			super(SynchableGraphicsView, self).__init__(parent)

		self._handDrag = False #disable panning view by dragging
		self.clearTransformChanges()
		self.connectSbarSignals(self.scrollChanged)
		self.mousePressPos = None
		self.setFocusPolicy(Qt.NoFocus)

	# ------------------------------------------------------------------

	#Signals

	transformChanged = QtCore.pyqtSignal()
	"""Transformed Changed **Signal**.

    Emitted whenever the |QGraphicsView| Transform matrix has been
    changed."""

	scrollChanged = QtCore.pyqtSignal()
	"""Scroll Changed **Signal**.

    Emitted whenever the scrollbar position or range has changed."""

	wheelNotches = QtCore.pyqtSignal(float)
	"""Wheel Notches **Signal** (*float*).

    Emitted whenever the mouse wheel has been rolled. A wheelnotch is
    equal to wheel delta / 240""" # NO< FIX


	wheelChange = QtCore.pyqtSignal(int)


	def connectSbarSignals(self, slot):
		"""Connect to scrollbar changed signals to synchronize panning.

		:param slot: slot to connect scrollbar signals to."""
		sbar = self.horizontalScrollBar()
		sbar.valueChanged.connect(slot, type=QtCore.Qt.UniqueConnection)
		#sbar.sliderMoved.connect(slot, type=QtCore.Qt.UniqueConnection)
		sbar.rangeChanged.connect(slot, type=QtCore.Qt.UniqueConnection)

		sbar = self.verticalScrollBar()
		sbar.valueChanged.connect(slot, type=QtCore.Qt.UniqueConnection)
		#sbar.sliderMoved.connect(slot, type=QtCore.Qt.UniqueConnection)
		sbar.rangeChanged.connect(slot, type=QtCore.Qt.UniqueConnection)

		#self.scrollChanged.connect(slot, type=QtCore.Qt.UniqueConnection)

	def disconnectSbarSignals(self):
		"""Disconnect from scrollbar changed signals."""
		sbar = self.horizontalScrollBar()
		sbar.valueChanged.disconnect()
		#sbar.sliderMoved.disconnect()
		sbar.rangeChanged.disconnect()

		sbar = self.verticalScrollBar()
		sbar.valueChanged.disconnect()
		#sbar.sliderMoved.disconnect()
		sbar.rangeChanged.disconnect()

	# ------------------------------------------------------------------

	@property
	def handDragging(self):
		"""Hand dragging state (*bool*)"""
		return self._handDrag

	@property
	def scrollState(self):
		"""Tuple of percentage of scene extents
		*(sceneWidthPercent, sceneHeightPercent)*"""
		centerPoint = self.mapToScene(self.viewport().width()/2,
				                      self.viewport().height()/2)
		sceneRect = self.sceneRect()
		centerWidth = centerPoint.x() - sceneRect.left()
		centerHeight = centerPoint.y() - sceneRect.top()
		sceneWidth =  sceneRect.width()
		sceneHeight = sceneRect.height()

		sceneWidthPercent = centerWidth / sceneWidth if sceneWidth != 0 else 0
		sceneHeightPercent = centerHeight / sceneHeight if sceneHeight != 0 else 0
		return (sceneWidthPercent, sceneHeightPercent)

	@scrollState.setter
	def scrollState(self, state):
		sceneWidthPercent, sceneHeightPercent = state
		x = (sceneWidthPercent * self.sceneRect().width() +
			 self.sceneRect().left())
		y = (sceneHeightPercent * self.sceneRect().height() +
			 self.sceneRect().top())
		self.centerOn(x, y)

	@property
	def zoomFactor(self):
		"""Zoom scale factor (*float*)."""
		return self.transform().m11()

	@zoomFactor.setter
	def zoomFactor(self, newZoomFactor):
		newZoomFactor = newZoomFactor / self.zoomFactor
		self.scale(newZoomFactor, newZoomFactor)

	# ------------------------------------------------------------------

##    def wheelEvent(self, wheelEvent):
##        """Overrides the wheelEvent to handle zooming.
##
##        :param QWheelEvent wheelEvent: instance of |QWheelEvent|"""
##        assert isinstance(wheelEvent, QtGui.QWheelEvent)
##        self.wheelNotches.emit(wheelEvent.delta() / 240.0)
####        if wheelEvent.modifiers() & QtCore.Qt.ControlModifier:
####            self.wheelNotches.emit(wheelEvent.delta() / 240.0)
####            wheelEvent.accept()
####        else:
####            super(SynchableGraphicsView, self).wheelEvent(wheelEvent)

	def wheelEvent(self, wheelEvent):
		#print(wheelEvent.delta())
		self.wheelChange.emit((1,0)[wheelEvent.delta()>0])

	def mousePressEvent(self, event):
		self._mousePressPos = self.mapToScene(event.pos())

		if event.button()==Qt.RightButton:
			self.mousePressPos = event.pos().x()
			#self.wheelNotches.emit(event.delta() / 240.0)
		else:
			super(SynchableGraphicsView, self).mousePressEvent(event)

	def mouseReleaseEvent(self, event):
		self.mousePressPos = None
		super(SynchableGraphicsView, self).mouseReleaseEvent(event)

	def mouseMoveEvent(self, event):
		#if event.button()==Qt.RightButton:
		#prinxt ('self.mousePressPos',self.mousePressPos)
		if self.mousePressPos is not None:
			distanceTravelled = event.pos().x() - self.mousePressPos
			#prinxt (event.pos().x() - self.mousePressPos)
			#if distanceTravelled > 0:
			self.wheelNotches.emit(0.02 * distanceTravelled)
			#else:
			#    self.wheelNotches.emit(-0.1)
			self.mousePressPos  = event.pos().x()
		else:
			super(SynchableGraphicsView, self).mouseMoveEvent(event)



	def keyReleaseEvent(self, keyEvent):
		"""Overrides to make sure key release passed on to other classes.

		:param QKeyEvent keyEvent: instance of |QKeyEvent|"""
		assert isinstance(keyEvent, QtGui.QKeyEvent)
		#prinxt("graphicsView keyRelease count=%d, autoRepeat=%s" %
				#(keyEvent.count(), keyEvent.isAutoRepeat()))
		keyEvent.ignore()
		#super(SynchableGraphicsView, self).keyReleaseEvent(keyEvent)

	# ------------------------------------------------------------------

	def checkTransformChanged(self):
		"""Return True if view transform has changed.

		Overkill. For current implementation really only need to check
		if ``m11()`` has changed.

		:rtype: bool"""
		delta = 0.001
		result = False

		def different(t, u):
			if u == 0.0:
				d = abs(t - u)
			else:
				d = abs((t - u) / u)
			return d > delta

		t = self.transform()
		u = self._transform

		if False:
			#prinxt("t = ")
			self.dumpTransform(t, "    ")
			#prinxt("u = ")
			self.dumpTransform(u, "    ")
			#prinxt("")

		if (different(t.m11(), u.m11()) or
			different(t.m22(), u.m22()) or
			different(t.m12(), u.m12()) or
			different(t.m21(), u.m21()) or
			different(t.m31(), u.m31()) or
			different(t.m32(), u.m32())):
			self._transform = t
			self.transformChanged.emit()
			result = True
		return result

	def clearTransformChanges(self):
		"""Reset view transform changed info."""
		self._transform = self.transform()

	def scrollToTop(self):
		"""Scroll view to top."""
		sbar = self.verticalScrollBar()
		sbar.setValue(sbar.minimum())

	def scrollToBottom(self):
		"""Scroll view to bottom."""
		sbar = self.verticalScrollBar()
		sbar.setValue(sbar.maximum())

	def scrollToBegin(self):
		"""Scroll view to left edge."""
		sbar = self.horizontalScrollBar()
		sbar.setValue(sbar.minimum())

	def scrollToEnd(self):
		"""Scroll view to right edge."""
		sbar = self.horizontalScrollBar()
		sbar.setValue(sbar.maximum())

	def centerView(self):
		"""Center view."""
		sbar = self.verticalScrollBar()
		sbar.setValue((sbar.maximum() + sbar.minimum())/2)
		sbar = self.horizontalScrollBar()
		sbar.setValue((sbar.maximum() + sbar.minimum())/2)

	def enableScrollBars(self, enable):
		"""Set visiblility of the view's scrollbars.

		:param bool enable: True to enable the scrollbars """
		if enable:
			self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
			self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
		else:
			self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
			self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)

	def enableHandDrag(self, enable):
		"""Set whether dragging the view with the hand cursor is allowed.

		:param bool enable: True to enable hand dragging """
		if enable:
			if not self._handDrag:
				self._handDrag = True
				self.setDragMode(QtGui.QGraphicsView.ScrollHandDrag)
		else:
			if self._handDrag:
				self._handDrag = False
				self.setDragMode(QtGui.QGraphicsView.NoDrag)

	# ------------------------------------------------------------------

	def dumpTransform(self, t, padding=""):
		"""Dump the transform t to stdout.

		:param t: the transform to dump
		:param str padding: each line is preceded by padding"""
##        print("%s%5.3f %5.3f %5.3f" % (padding, t.m11(), t.m12(), t.m13()))
##        print("%s%5.3f %5.3f %5.3f" % (padding, t.m21(), t.m22(), t.m23()))
##        print("%s%5.3f %5.3f %5.3f" % (padding, t.m31(), t.m32(), t.m33()))


class ImageViewer(QtGui.QFrame):
	"""Image Viewer than can pan & zoom images (|QPixmap|\ s)."""

	def __init__(self, parent, pixmap=None, name=None, parentedToMainWindow=False):
		""":param pixmap: |QPixmap| to display
		:type pixmap: |QPixmap| or None
		:param name: name associated with this ImageViewer
		:type name: str or None"""
		# 1.5 1 82, 2.5
		super(ImageViewer, self).__init__(parent)
		self.setContentsMargins(0,0,0,0)
		self._parentedToMainWindow = parentedToMainWindow

		self.SCALED = False

		#self.setFrameStyle(QtGui.QFrame.Sunken | QtGui.QFrame.StyledPanel)
		self.setFrameStyle(QtGui.QFrame.NoFrame)

		self._relativeScale = 1.0 #scale relative to other ImageViewer instances
		self._zoomFactorDelta = 1.25

		self._scene = QtGui.QGraphicsScene()
		self._view = SynchableGraphicsView(self._scene)

		self._view.setInteractive(False)
		#self._view.setCacheMode(QtGui.QGraphicsView.CacheBackground)
		self._view.setViewportUpdateMode(QtGui.QGraphicsView.MinimalViewportUpdate)
		#self._view.setViewportUpdateMode(QtGui.QGraphicsView.SmartViewportUpdate)
		#self._view.setTransformationAnchor(QtGui.QGraphicsView.NoAnchor)
		self._view.setTransformationAnchor(QtGui.QGraphicsView.AnchorViewCenter)

		# doesnt work
		# self._view.setResizeAnchor(QtGui.QGraphicsView.AnchorUnderMouse)

		#pass along underlying signals
		self._scene.changed.connect(self.sceneChanged)
		self._view.transformChanged.connect(self.transformChanged)
		self._view.scrollChanged.connect(self.scrollChanged)
		self._view.wheelNotches.connect(self.handleWheelNotches)

##        gridSize = 10
##        backgroundPixmap = QtGui.QPixmap(gridSize*2, gridSize*2)
##        backgroundPixmap.fill(QtGui.QColor(77,77,77))
##        painter = QtGui.QPainter(backgroundPixmap)
##        backgroundColor = QtGui.QColor(60,60,60)
##        painter.fillRect(0, 0, gridSize, gridSize, backgroundColor)
##        painter.fillRect(gridSize, gridSize, gridSize, gridSize, backgroundColor)
##        painter.end()
##
##        self._scene.setBackgroundBrush(QtGui.QBrush(backgroundPixmap))
		self._view.setRenderHint(QtGui.QPainter.SmoothPixmapTransform)

		self._pixmapItem = QtGui.QGraphicsPixmapItem(scene=self._scene)
		if pixmap:
			if isinstance(pixmap, basestring):
				pixmap = QtGui.QPixmap(pixmap)
			self.pixmap = pixmap

##        rect = self._scene.addRect(QtCore.QRectF(0, 0, 100, 100),
##                                   QtGui.QPen(QtGui.QColor("red")))
##        rect.setZValue(1.0)

		self.mainLayout = layout = QtGui.QVBoxLayout(self)
		layout.setContentsMargins(0, 0, 0, 0)
		#layout.setSpacing(0)

##        self._label = QtGui.QLabel()
##        #self._label.setFrameStyle(QtGui.QFrame.Panel | QtGui.QFrame.Raised)
##        self._label.setFrameStyle(QtGui.QFrame.Panel)
##        self._label.setAutoFillBackground(True);
##        self._label.setBackgroundRole(QtGui.QPalette.ToolTipBase)
##        self.viewName = name

		layout.addWidget(self._view)
		#layout.addWidget(self._label, 0, 0, QtCore.Qt.AlignTop | QtCore.Qt.AlignLeft)
		self.setLayout(layout)

		self.enableScrollBars(False)
		self._view.show()
		self.enableHandDrag(True)

		self.createActions()

	# ------------------------------------------------------------------

	sceneChanged = QtCore.pyqtSignal('QList<QRectF>')
	"""Scene Changed **Signal**.

    Emitted whenever the |QGraphicsScene| content changes."""

	transformChanged = QtCore.pyqtSignal()
	"""Transformed Changed **Signal**.

    Emitted whenever the |QGraphicsView| Transform matrix has been changed."""

	scrollChanged = QtCore.pyqtSignal()
	"""Scroll Changed **Signal**.

    Emitted whenever the scrollbar position or range has changed."""

	def connectSbarSignals(self, slot):
		"""Connect to scrollbar changed signals.

		:param slot: slot to connect scrollbar signals to."""
		self._view.connectSbarSignals(slot)

	def disconnectSbarSignals(self):
		self._view.disconnectSbarSignals()

	# ------------------------------------------------------------------

	@property
	def pixmap(self):
		"""The currently viewed |QPixmap| (*QPixmap*)."""
		return self._pixmapItem.pixmap()

	@pixmap.setter
	def pixmap(self, pixmap):
		if isinstance(pixmap, basestring):
			pixmap = QtGui.QPixmap(pixmap)
		assert isinstance(pixmap, QtGui.QPixmap)
		self._pixmapItem.setPixmap(pixmap)
		self._pixmapItem.setOffset(-pixmap.width()/2.0, -pixmap.height()/2.0)
		self._pixmapItem.setTransformationMode(QtCore.Qt.SmoothTransformation)
		self.fitToWindow()

	@property
	def viewName(self):
		"""The name associated with ImageViewer (*str*)."""
		return self._name

	@viewName.setter
	def viewName(self, name):
		if name:
			self._label.setText("<b>%s</b>" % name)
			self._label.show()
		else:
			self._label.setText("")
			self._label.hide()
		self._name = name

	@property
	def handDragging(self):
		"""Hand dragging state (*bool*)"""
		return self._view.handDragging

	@property
	def scrollState(self):
		"""Tuple of percentage of scene extents
		*(sceneWidthPercent, sceneHeightPercent)*"""
		return self._view.scrollState

	@scrollState.setter
	def scrollState(self, state):
		self._view.scrollState = state

	@property
	def zoomFactor(self):
		"""Zoom scale factor (*float*)."""
		return self._view.zoomFactor

	@zoomFactor.setter
	def zoomFactor(self, newZoomFactor):
		if newZoomFactor < 1.0:
			self._pixmapItem.setTransformationMode(QtCore.Qt.SmoothTransformation)
		else:
			self._pixmapItem.setTransformationMode(QtCore.Qt.FastTransformation)
		self._view.zoomFactor = newZoomFactor

	@property
	def _horizontalScrollBar(self):
		"""Get the ImageViewer horizontal scrollbar widget (*QScrollBar*).

		(Only used for debugging purposes)"""
		return self._view.horizontalScrollBar()

	@property
	def _verticalScrollBar(self):
		"""Get the ImageViewer vertical scrollbar widget (*QScrollBar*).

		(Only used for debugging purposes)"""
		return self._view.verticalScrollBar()

	@property
	def _sceneRect(self):
		"""Get the ImageViewer sceneRect (*QRectF*).

		(Only used for debugging purposes)"""
		return self._view.sceneRect()

	# ------------------------------------------------------------------

	@QtCore.pyqtSlot()
	def scrollToTop(self):
		"""Scroll to top of image."""
		self._view.scrollToTop()

	@QtCore.pyqtSlot()
	def scrollToBottom(self):
		"""Scroll to bottom of image."""
		self._view.scrollToBottom()

	@QtCore.pyqtSlot()
	def scrollToBegin(self):
		"""Scroll to left side of image."""
		self._view.scrollToBegin()

	@QtCore.pyqtSlot()
	def scrollToEnd(self):
		"""Scroll to right side of image."""
		self._view.scrollToEnd()

	@QtCore.pyqtSlot()
	def centerView(self):
		"""Center image in view."""
		self._view.centerView()

	@QtCore.pyqtSlot(bool)
	def enableScrollBars(self, enable):
		"""Set visiblility of the view's scrollbars.

		:param bool enable: True to enable the scrollbars """
		self._view.enableScrollBars(enable)

	@QtCore.pyqtSlot(bool)
	def enableHandDrag(self, enable):
		"""Set whether dragging the view with the hand cursor is allowed.

		:param bool enable: True to enable hand dragging """
		self._view.enableHandDrag(enable)

	@QtCore.pyqtSlot()
	def zoomIn(self):
		"""Zoom in on image."""
		self.scaleImage(self._zoomFactorDelta)

	@QtCore.pyqtSlot()
	def zoomOut(self):
		"""Zoom out on image."""
		self.scaleImage(1 / self._zoomFactorDelta)

	@QtCore.pyqtSlot()
	def actualSize(self):
		"""Change zoom to show image at actual size.

		(image pixel is equal to screen pixel)"""
		self.scaleImage(1.0, combine=False, anchorToMouse=False)

	@QtCore.pyqtSlot()
	def fitToWindow(self, force=False):
		"""Fit image within view."""
		if (self.SCALED and not force) or not self._pixmapItem.pixmap():
			return
		self._pixmapItem.setTransformationMode(QtCore.Qt.SmoothTransformation)
		self._view.fitInView(self._pixmapItem, QtCore.Qt.KeepAspectRatio)
		self._view.checkTransformChanged()
		self.SCALED = False


	def resizeEvent(self, event):
		super(ImageViewer, self).resizeEvent(event)
		self.fitToWindow()

	@QtCore.pyqtSlot()
	def fitWidth(self):
		"""Fit image width to view width."""
		if not self._pixmapItem.pixmap():
			return
		margin = 2
		viewRect = self._view.viewport().rect().adjusted(margin, margin,
				                                         -margin, -margin)
		factor = viewRect.width() / self._pixmapItem.pixmap().width()
		self.scaleImage(factor, combine=False)

	@QtCore.pyqtSlot()
	def fitHeight(self):
		"""Fit image height to view height."""
		if not self._pixmapItem.pixmap():
			return
		margin = 2
		viewRect = self._view.viewport().rect().adjusted(margin, margin,
				                                         -margin, -margin)
		factor = viewRect.height() / self._pixmapItem.pixmap().height()
		self.scaleImage(factor, combine=False)

	# ------------------------------------------------------------------

	def handleWheelNotches(self, notches):
		"""Handle wheel notch event from underlying |QGraphicsView|.

		:param float notches: Mouse wheel notches"""
		#prinxt ('_zoomFactorDelta/notches:', self._zoomFactorDelta, notches, self._zoomFactorDelta ** notches)
		self.scaleImage(self._zoomFactorDelta ** notches, anchorToMouse=True)

	def closeEvent(self, event):
		"""Overriden in order to disconnect scrollbar signals before
		closing.

		:param QEvent event: instance of a |QEvent|

		If this isn't done Python crashes!"""
		#self.scrollChanged.disconnect() #doesn't prevent crash
		self.disconnectSbarSignals()
		super(ImageViewer, self).closeEvent(event)

	# ------------------------------------------------------------------

	def scaleImage(self, factor, combine=True, zoomingIn=False, anchorToMouse=False):
		"""Scale image by factor.

		:param float factor: either new :attr:`zoomFactor` or amount to scale
		                     current :attr:`zoomFactor`

		:param bool combine: if ``True`` scales the current
		                     :attr:`zoomFactor` by factor.  Otherwise
		                     just sets :attr:`zoomFactor` to factor

		:param bool anchorToMouse: ``True`` when zooming is done by dragging
		                    across the mouse cursor across the image"""
##		print('scaleImage', factor)
		if not self._pixmapItem.pixmap():
			return
		self.SCALED = True

		#Remove possible Anchors
		self._view.setTransformationAnchor(QtGui.QGraphicsView.NoAnchor)
		self._view.setResizeAnchor(QtGui.QGraphicsView.NoAnchor)

		if anchorToMouse:
			# Get Scene Pos when mouse was clicked
			target_viewport_pos = self._view._mousePressPos#= self._view.mapToScene(self._view.MouSEpreSSpoSSS)
			#Translate Scene
			self._view.translate(target_viewport_pos.x(),target_viewport_pos.y())

		if combine:
			self.zoomFactor = self.zoomFactor * factor
		else:
			self.zoomFactor = factor
		self._view.checkTransformChanged()
		if anchorToMouse:
			# Translate back
			self._view.translate(-target_viewport_pos.x(),-target_viewport_pos.y())
##			print (-target_viewport_pos.x(),-target_viewport_pos.y())

	def dumpTransform(self):
		"""Dump view transform to stdout."""
		self._view.dumpTransform(self._view.transform(), " "*4)

	def createActions(self):
		"""Create actions for the menus."""
		self._imageViewer = self
		self.actions = {}

##        self.actions['scrollToTopAct'] = QtGui.QAction(
##            "&Top", self,
##            shortcut=QtGui.QKeySequence.MoveToStartOfDocument,
##            triggered=self._imageViewer.scrollToTop)
##
##        self.actions['scrollToBottomAct'] = QtGui.QAction(
##            "&Bottom", self,
##            shortcut=QtGui.QKeySequence.MoveToEndOfDocument,
##            triggered=self._imageViewer.scrollToBottom)

		self.actions['scrollToTopAct2'] = QtGui.QAction(
			"&Top", self,
			shortcut='Ctrl+Up',
			triggered=self._imageViewer.scrollToTop)

		self.actions['scrollToBottomAct2'] = QtGui.QAction(
			"&Bottom", self,
			shortcut='Ctrl+Down',
			triggered=self._imageViewer.scrollToBottom)

		self.actions['scrollToBeginAct'] = QtGui.QAction(
			"&Left Edge", self,
			shortcut='Ctrl+Left',
			#shortcut=QtGui.QKeySequence.MoveToStartOfLine,
			triggered=self._imageViewer.scrollToBegin)

		self.actions['scrollToEndAct'] = QtGui.QAction(
			"&Right Edge", self,
			shortcut='Ctrl+Right',
			#shortcut=QtGui.QKeySequence.MoveToEndOfLine,
			triggered=self._imageViewer.scrollToEnd)

		self.actions['centerView'] = QtGui.QAction(
			"&Center", self,
			shortcut="c",
			triggered=self._imageViewer.centerView)

		#zoom actions
		self.actions['zoomInAct'] = QtGui.QAction(
			"Zoo&m In (25%)", self,
			shortcut='+',
			triggered=self._imageViewer.zoomIn)

		self.actions['zoomOutAct'] = QtGui.QAction(
			"Zoom &Out (25%)", self,
			shortcut='-',
			triggered=self._imageViewer.zoomOut)

		self.actions['actualSizeAct'] = QtGui.QAction(
			"Actual &Size", self,
			shortcut="a",
			triggered=self._imageViewer.actualSize)

		self.actions['fitToWindowAct'] = QtGui.QAction(
			"Fit &Image", self,
			shortcut="f",
			triggered=lambda: self._imageViewer.fitToWindow(force=True))

		self.actions['fitWidthAct'] = QtGui.QAction(
			"Fit &Width", self,
			shortcut="w",
			triggered=self._imageViewer.fitWidth)

		self.actions['fitHeightAct'] = QtGui.QAction(
			"Fit &Height", self,
			shortcut="h",
			triggered=self._imageViewer.fitHeight)

		self.actions['zoomToAct'] = QtGui.QAction(
			"&Zoom To...", self,
			shortcut="Z"
		)

		self.actions['maximiseToggle'] = QtGui.QAction(
			"&Zoom To...", self,
			shortcut="enter",
			triggered=self.toggleFullscreen
		)

		if not self._parentedToMainWindow:
			self.actions['maximiseOff'] = QtGui.QAction(
			    "&Zoom To...", self,
			    shortcut="Esc",
			    triggered=lambda: self.toggleFullscreen(True)
			)

		for ac in self.actions.values():
			self.addAction(ac)

	def toggleFullscreen(self, escape=False):
		if self._parentedToMainWindow:
			app = qshot._get_app_from_parent(self)
			if app.window.isFullScreen():
				app.window.showNormal()
			else:
				app.window.showFullScreen()

		elif escape and self.parent().closeOnEscapePressed:
			self.parent().close() # hacky
			return
		if self.parent().isFullScreen() or escape:
			self.parent().showNormal()
			self.fitToWindow(True)
		else:
			self.parent().showFullScreen()
##        if self._view.isFullScreen() or escape:
##            self._view.showNormal()
##            self.fitToWindow(True)
##        else:
##            self._view.showFullScreen()

# ====================================================================

import qshot.qt.qthelpers as qth
class ToolBar(QtGui.QToolBar):
	wheelChange = QtCore.pyqtSignal(int)

	def __init__(self, parent, viewer, qshotWindow=None):
		super(ToolBar, self).__init__(parent)
		self.DICT = self.__dict__
		self._qshotWindow = qshotWindow
		self._viewer = viewer
		self.build()

	def build(self):
		self.setMaximumHeight(30)
		if self._qshotWindow:
			self._addQshotButton()
			self.addSeparator()
		self._addNavButtons()
		self.addSeparator()
		self._addZoomButtons()

	def _addNavButtons(self):
		parent = self.parent()
		qth.makeAction(self, 'Previous', lambda: parent.switchImage(0), ICONDIR+'previous.png', 'Select previous image (use scroll wheel to browse images quickly)')
		qth.makeAction(self, 'Next', lambda: parent.switchImage(1),     ICONDIR+'next.png',     'Select next image (use scroll wheel to browse images quickly)' )

	def _addZoomButtons(self):
		viewer = self._viewer
		qth.makeAction(self, 'Zoom In',  viewer.zoomIn,  ICONDIR+'zoom_in.png',  'Zoom In - Shortcut: +, or drag image with right mouse button')
		qth.makeAction(self, 'Zoom Out', viewer.zoomOut, ICONDIR+'zoom_out.png', 'Zoom In - Shortcut: -, or drag image with right mouse button')
		qth.makeAction(self, 'Actual Size', viewer.actualSize, None, 'Shortcut: A')
		qth.makeAction(self, 'Fit to Window', lambda: viewer.fitToWindow(force=True), None, 'Shortcut: F')
		qth.makeAction(self, 'Fit Width', viewer.fitWidth,   None, 'Shortcut: W')
		qth.makeAction(self, 'Fit Height', viewer.fitHeight, None, 'Shortcut: H')
		self.addSeparator()
		qth.makeAction(self, 'FullScreen', viewer.toggleFullscreen, None, 'Shortcut: Enter')

	def _addQshotButton(self):
		butt = QtGui.QPushButton('Return to Qshot (esc) ')
		import qshot.icons as qicons
		import qshot.configg.gui
		butt.setIcon(qicons.Icon(ICONDIR+'return.png').QIcon)
		butt.clicked.connect(lambda: self.parent()._restoreMainWindow())
		butt.setStyleSheet(qshot.configg.gui.blueButton)
		self.addWidget(butt)

	def wheelEvent(self, wheelEvent):
		self.wheelChange.emit((1,0)[wheelEvent.delta()>0])


class MainWindow(QtGui.QWidget):
	"""Sample app to test the :class:`ImageViewer` class."""
	closed = QtCore.Signal()
	signal_command = QtCore.Signal(str, object)

	def __init__(self, parent, images, startAt=0,
	             qshotWindow = None,
	             closeOnEscapePressed=False,
	             launchNewOnDoubleClick=False,
	             app_id=None):
		""":param QPixmap pixmap: |QPixmap| to display"""
		self.DICT = self.__dict__
		self.images = images
		self._app_id = app_id
		self._qshotWindow = qshotWindow
		self.currentImage = startAt
		self.closeOnEscapePressed = closeOnEscapePressed

		super(MainWindow, self).__init__(parent)
		self.setWindowTitle(os.path.basename(self.imagePath(startAt)))

		layout = QtGui.QVBoxLayout(self)
		layout.setContentsMargins(0,0,0,0)
		layout.setSpacing(0)
		self.setLayout(layout)

##		self.readSettings()
		#self._buildImageViewer(startAt)

		self._imageViewer = ImageViewer(self,
		                                self.imagePath(startAt),
		                                "View 1",
		                                parentedToMainWindow=self._qshotWindow is not None)
		# FIXME: Stupid toolbar belongs to this class. SHould be in ImageViewer class
		self.toolbar = self._addToolBar()
		self.toolbar.wheelChange.connect(self.switchImage)
		self._imageViewer.mainLayout.insertWidget(0, self.toolbar)

		self.vlcPlayer = vlcgui.PlayerWidget(self)
		#self.vlcPlayer.setStyleSheet('background:rgb(65,65,65)')
		#layout.addWidget(self.player)

		self.tabWidget = QtGui.QTabWidget(self)
		self.tabWidget.addTab(self._imageViewer, 'Piss')
		self.tabWidget.addTab(self.vlcPlayer, 'Kuk')
		layout.addWidget(self.tabWidget)

		if WITH(self._imageViewer):
			#layout.addWidget(self._imageViewer)

			#self._imageViewer.sceneChanged.connect(self.sceneChanged)
			self._imageViewer.transformChanged.connect(self.transformChanged)
			self._imageViewer.scrollChanged.connect(self.scrollChanged)
			self._imageViewer._view.wheelChange.connect(self.switchImage)
			self._imageViewer.enableHandDrag(True)


		#self.
		#self._imageViewer.enableScrollBars(True)
		#self._imageViewer.enableHandDrag(True)

		#self.createActions()
		#self.createMenus()

		self.eventCounter = 0

##	def _buildImageViewer(self, startAt):
##		self._imageViewer = ImageViewer(self, self.imagePath(startAt), "View 1",
##		                                parentedToMainWindow=self._qshotWindow is not None)

	# ------------------------------------------------------------------

	def _addToolBar(self):
		return ToolBar(self, self._imageViewer, self._qshotWindow)

	def _attachToMainWindow(self):
		self._qshotWindow.centralWidget().layout().addWidget(self)
		self._showInMainWindow()

	def _restoreMainWindow(self):
		window = self._qshotWindow
		window.setUpdatesEnabled(False)
		if window.isFullScreen():
			window.showNormal()
		window.pages.widget.show()
		window.gui.widget.show()
		self.hide()
		window.setUpdatesEnabled(True)

	def _showInMainWindow(self):
		self._qshotWindow.pages.widget.hide()
		self._qshotWindow.gui.widget.hide()
		self.show()

	def imagePath(self, num):
		img = self.images[num]
		if isinstance(img, basestring):
			return img
		return img['path']

	def setImage(self, path): # hmm
		self._imageViewer.pixmap = QtGui.QPixmap(path)
		self._imageViewer.fitToWindow(force=True)
		self.setWindowTitle(os.path.basename(path))

	def switchImage(self, direction):
		newImage = 0
		if direction==0:
			newImage = self.currentImage - 1
		else:
			newImage = self.currentImage + 1

		if newImage > -1 and newImage < len(self.images):
			#self._imageViewer.deleteLater()
			pth = self.images[newImage]
			ext = Path(pth).ext.lower()
			if ext in vlcgui.VLC_FORMATS:
				raise Exception('only implemented in gallery viewer')
				self.tabWidget.setCurrentIndex(1)
				self.vlcPlayer.openFile(pth)
			else:
				self._imageViewer.pixmap = QtGui.QPixmap(self.images[newImage])
				#prinxt(newImage, self.images[newImage])
				self.currentImage = newImage
			self.setWindowTitle(os.path.basename(self.images[newImage]))

	def jumpTo(self, num):
		if num > -1 and num < len(self.images):
			self.currentImage = num
			imgPath = self.imagePath(num)
			self._imageViewer.pixmap = QtGui.QPixmap(imgPath)
			self.setWindowTitle(os.path.basename(imgPath))

	# The following are from the example widget - I dont think they actually do
	# anything of importance
	@QtCore.pyqtSlot(list)
	def sceneChanged(self, rects):
		"""Triggered when the underlying graphics scene has changed.

		:param list rects: scene rectangles that indicate the area that
		                   has been changed."""
		r = self._imageViewer._sceneRect
		#prinxt("%3d Scene changed = (%.2f,%.2f,%.2f,%.2f %.2fx%.2f)" %
		#      (self.eventCounter, r.left(), r.top(), r.right(), r.bottom(),
		#       r.width(), r.height()))
		self.eventCounter += 1

	@QtCore.pyqtSlot()
	def transformChanged(self):
		"""Triggered when the underlying view has been scaled, translated,
		or rotated.

		In practice, only scaling occurs."""
		#prinxt("%3d transform changed = " % self.eventCounter)
		self._imageViewer.dumpTransform()
		self.eventCounter += 1

	@QtCore.pyqtSlot()
	def scrollChanged(self):
		"""Triggered when the views scrollbars have changed."""
		hbar = self._imageViewer._horizontalScrollBar
		hpos = hbar.value()
		hmin = hbar.minimum()
		hmax = hbar.maximum()

		vbar = self._imageViewer._verticalScrollBar
		vpos = vbar.value()
		vmin = vbar.minimum()
		vmax = vbar.maximum()

		#prinxt("%3d scroll changed h=(%d,%d,%d) v=(%d,%d,%d)" %
		#      (self.eventCounter, hpos,hmin,hmax, vpos,vmin,vmax))
		self.eventCounter += 1

	# ------------------------------------------------------------------

	#overriden events

##    def keyPressEvent(self, keyEvent):
##        """Overrides to enable panning while dragging.
##
##        :param QKeyEvent keyEvent: instance of |QKeyEvent|"""
##        assert isinstance(keyEvent, QtGui.QKeyEvent)
##        if keyEvent.key() == QtCore.Qt.Key_Space:
##            if (not keyEvent.isAutoRepeat() and
##                not self._imageViewer.handDragging):
##                self._imageViewer.enableHandDrag(True)
##            keyEvent.accept()
##        else:
##            keyEvent.ignore()
##            super(MainWindow, self).keyPressEvent(keyEvent)
##
##    def keyReleaseEvent(self, keyEvent):
##        """Overrides to disable panning while dragging.
##
##        :param QKeyEvent keyEvent: instance of |QKeyEvent|"""
##        assert isinstance(keyEvent, QtGui.QKeyEvent)
##        if keyEvent.key() == QtCore.Qt.Key_Space:
##            if not keyEvent.isAutoRepeat() and self._imageViewer.handDragging:
##                self._imageViewer.enableHandDrag(False)
##            keyEvent.accept()
##        else:
##            keyEvent.ignore()
##            super(MainWindow, self).keyReleaseEvent(keyEvent)

	def showEvent(self, event):
		"""Overrides close event to save application settings.

		:param QEvent event: instance of |QEvent|"""
		self._imageViewer.fitToWindow()
		event.accept()

	def closeEvent(self, event):
		"""Overrides close event to save application settings.

		:param QEvent event: instance of |QEvent|"""
		event.accept()
		self.closed.emit()
		self.showNormal()
##		self.writeSettings()
		self.hide()

# writeSettings is redundant, since we're shoing this inside main Qshot window.
# Maybe we'll need it again, bit wasn't working anyway
####    def hideEvent(self, event):
####        """Overrides close event to save application settings.
####
####        :param QEvent event: instance of |QEvent|"""
####        self.writeSettings()
####        event.accept()
##
##	# ------------------------------------------------------------------
##
##	def writeSettings(self):
##		"""Write application settings."""
##		if self._app_id:
##			settings = QtCore.QSettings(*self._app_id)
##			settings.beginGroup('imageViewer')
##			settings.setValue('imageViewer_pos', self.pos())
##			settings.setValue('imageViewer_size', self.size())
##			#settings.setValue('windowgeometry', self.saveGeometry())
##			#settings.setValue('windowstate', self.saveState())
##			settings.endGroup()
##
##	def readSettings(self):
##		"""Read application settings."""
##		return
####		if self._app_id:
####			settings = QtCore.QSettings(*self._app_id)
####			settings.beginGroup('imageViewer')
####			pos  = settings.value('imageViewer_pos',  QtCore.QPoint(200, 200))
####			size = settings.value('imageViewer_size', QtCore.QSize(800, 800))
####			try:
####				self.move(pos)
####				self.resize(size)
####			except:
####				print 'Applying saved settings failed:'
####				print repr(err)
####			settings.endGroup()
######        if settings.contains('windowgeometry'):
######            self.restoreGeometry(settings.value('windowgeometry'))
######        if settings.contains('windowstate'):
######            self.restoreState(settings.value('windowstate'))
####		#settings.endGroup()



#    sys.exit(app.exec_())

##def imageWindow(parent, paths):#, maxWidth, maxHeight):
####    pixmap = QtGui.QPixmap(path)
####    if (not pixmap or
####        pixmap.width()==0 or pixmap.height==0):
####        print('File "%s" is not an image file that Qt can open.' % path)
####        return
##
##	#QtCore.QSettings.setDefaultFormat(QtCore.QSettings.IniFormat)
##
##	mainWin = MainWindow(None, paths)
##	#mainWin.setWindowTitle(os.path.basename(path))
##	#mainWin.readSettings()
##
####    w, h = pixmap.width(), pixmap.height()
####    if  w <= maxWidth and h <= maxHeight:
####        mainWin.resize(w, h)
####    else:
####        if w > h:
####            scaleFactor = w / maxWidth
####            w = maxWidth
####            h = h/scaleFactor
####            print (w, h, scaleFactor)
####        else:
####            scaleFactor = h / maxHeight
####            h = maxHeight
####            w = w/scaleFactor
####            print (w, h, scaleFactor)
####    mainWin.resize(w,h)
##	#mainWin.show()
##	#mainWin._imageViewer.fitToWindow()
##	return mainWin


##class MainWindow(MainWindow):
##	def __init__(self, parent, qshotWindow = None,
##	             closeOnEscapePressed=False,
##	             launchNewOnDoubleClick=False,
##	             app_id=None):
##		""":param QPixmap pixmap: |QPixmap| to display"""
##		self.DICT = self.__dict__
##		self._qshotWindow = qshotWindow
##		QtGui.QWidget.__init__(self, parent)
##
##		layout = QtGui.QVBoxLayout(self)
##		layout.setContentsMargins(0,0,0,0)
##		layout.setSpacing(0)
##		self.setLayout(layout)
##
##		import qshot.qt.vlc.gui as vlcgui
##		self.player = vlcgui.PlayerWidget(self)
##		layout.addWidget(self.player)

if PARENT_TO_MAIN_WINDOW:
	def load(what, parent, images, startAt, closeOnEscapePressed=True,
	         launchNewOnDoubleClick=False):
		assert isinstance(images, (list, tuple))
		app = qshot._get_app_from_parent(parent)
		qshotWindow = app.window
		if not qshotWindow._imageViewers.get(what):
			import time;tm = time.time()
			imageViewer = MainWindow(parent, images, startAt,
			                         qshotWindow = qshotWindow,
			                         closeOnEscapePressed=closeOnEscapePressed,
			                         launchNewOnDoubleClick=launchNewOnDoubleClick)
			imageViewer._attachToMainWindow()
			qshotWindow._imageViewers[what] = imageViewer
			print('------------------------IMAGEVIEWER', round(time.time()-tm, 3))
		else:
			imageViewer = qshotWindow._imageViewers[what]
			imageViewer.images = images
			imageViewer.startAt = startAt
			imageViewer.jumpTo(startAt)
			imageViewer.raise_()
			imageViewer._imageViewer.fitToWindow(force=True)
			imageViewer._showInMainWindow()

		return imageViewer
##else:
##	def load(what, parent, images, startAt, closeOnEscapePressed=True, launchNewOnDoubleClick=False):
##		if not owner.imageViewer:
##			#import qshot.qt.imageviewer as imageviewer
##
##			owner.imageViewer = MainWindow(None, images, startAt,
##			                               closeOnEscapePressed=closeOnEscapePressed,
##			                               launchNewOnDoubleClick=launchNewOnDoubleClick)
##			owner.imageViewer.resize(1000, 800)
##			owner.imageViewer.show()
##		else:
##			#self.imageViewer.jumpTo(startAt)
##			owner.imageViewer.images = images
##			owner.imageViewer.startAt = startAt
##			owner.imageViewer.jumpTo(startAt)
##			owner.imageViewer.raise_()
##			owner.imageViewer._imageViewer.fitToWindow(force=True)
##			owner.imageViewer.show()
##		return owner.imageViewer


def WITH(x):
	return True

if __name__ == '__main__':
	from qshot import Path
	from qshot.qt.launch import launch
	launch(MainWindow, parent=None,
		   images=[r'D:\E\PYTHON\gillian\4o4G1N8.jpg',
	               r'"C:\qvisten_pipeline\qshot-dev\qshot\qt\vlc\q038.0_s007.0_layout_v001.mov"'],
		   dark=True)
##
##    app = QtGui.QApplication(sys.argv)
##    win = imageWindow(None, Path(r"D:\Google Drive\pix").files('*.jpg'))
##    win.show()
##    win._imageViewer.fitToWindow()
##    app.exec_()


"""
    def mousePressEvent(self, event):
#		prinxt "self.image.width() = %d" % self.image.width()
#		prinxt "self.image.height() = %d" % self.image.height()
#		prinxt "self.image.size() = %s" % self.image.size()
#		prinxt "self.size() = %s" % self.size()
#		prinxt "event.pos() = %s" % event.pos()
	if event.button() == QtCore.Qt.LeftButton:
	    self.lastPoint = event.pos()
	    self.scribbling = True

    def mouseMoveEvent(self, event):
	    if (event.buttons() & QtCore.Qt.LeftButton) and self.scribbling:
		    self.drawLineTo(event.pos())

    def mouseReleaseEvent(self, event):
	    if event.button() == QtCore.Qt.LeftButton and self.scribbling:
		    self.drawLineTo(event.pos())
		    self.scribbling = False
"""


"""
http://stackoverflow.com/questions/19113532/qgraphicsview-zooming-in-and-out-under-mouse-position-using-mouse-wheel
	def wheelEvent(self, evt):
		#Remove possible Anchors
		self.setTransformationAnchor(QtGui.QGraphicsView.NoAnchor)
		self.setResizeAnchor(QtGui.QGraphicsView.NoAnchor)
		#Get Scene Pos
		target_viewport_pos = self.mapToScene(evt.pos())
		#Translate Scene
		self.translate(target_viewport_pos.x(),target_viewport_pos.y())
		# ZOOM
		if evt.delta() > 0:
			self.zoomFactor = (1.2)
		else:
			self.zoomFactor = (0.83333)
		# Translate back
		self.translate(-target_viewport_pos.x(),-target_viewport_pos.y())
"""