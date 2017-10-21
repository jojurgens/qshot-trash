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
import qshot.qt.vlc as vlc
ICONDIR = os.path.dirname(__file__) + '/icons/imageviewer/'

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
		# print("%s%5.3f %5.3f %5.3f" % (padding, t.m11(), t.m12(), t.m13()))
		# print("%s%5.3f %5.3f %5.3f" % (padding, t.m21(), t.m22(), t.m23()))
		# print("%s%5.3f %5.3f %5.3f" % (padding, t.m31(), t.m32(), t.m33()))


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

		self._view.setRenderHint(QtGui.QPainter.SmoothPixmapTransform)

		self._pixmapItem = QtGui.QGraphicsPixmapItem(scene=self._scene)
		if pixmap:
			if isinstance(pixmap, basestring):
				pixmap = QtGui.QPixmap(pixmap)
			self.pixmap = pixmap

		self.mainLayout = layout = QtGui.QVBoxLayout(self)
		layout.setContentsMargins(0, 0, 0, 0)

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

# ====================================================================

import qshot.qt.qthelpers as qth
class ToolBar(QtGui.QToolBar):
	wheelChange = QtCore.pyqtSignal(int)

	def __init__(self, parent, viewer, qshotWindow=None):
		super(ToolBar, self).__init__(parent)
		self.DICT = self.__dict__
		self._qshotWindow = qshotWindow
		self._viewer = viewer
		self._actions = {}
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
		ac = self._actions
		ac['previous'] = qth.makeAction(self, 'Previous', lambda: parent.switchImage(0), ICONDIR+'previous.png', 'Select previous image (use scroll wheel to browse images quickly)')
		ac['next']     = qth.makeAction(self, 'Next', lambda: parent.switchImage(1),     ICONDIR+'next.png',     'Select next image (use scroll wheel to browse images quickly)' )

	def _addZoomButtons(self):
		viewer = self._viewer
		ac = self._actions
		ac['zoomIn']      = qth.makeAction(self, 'Zoom In',  viewer.zoomIn,  ICONDIR+'zoom_in.png',  'Zoom In - Shortcut: +, or drag image with right mouse button')
		ac['zoomOut']     = qth.makeAction(self, 'Zoom Out', viewer.zoomOut, ICONDIR+'zoom_out.png', 'Zoom In - Shortcut: -, or drag image with right mouse button')
		ac['actualSize']  = qth.makeAction(self, 'Actual Size', viewer.actualSize, None, 'Shortcut: A')
		ac['fitToWindow'] = qth.makeAction(self, 'Fit to Window', lambda: viewer.fitToWindow(force=True), None, 'Shortcut: F')
		ac['fitWidth']    = qth.makeAction(self, 'Fit Width', viewer.fitWidth,   None, 'Shortcut: W')
		ac['fitHeight']   = qth.makeAction(self, 'Fit Height', viewer.fitHeight, None, 'Shortcut: H')
		self.addSeparator()
		ac['toggleFullscreen'] = qth.makeAction(self, 'FullScreen', viewer.toggleFullscreen, None, 'Shortcut: Enter')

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

	def switchedViewer(self, which):
		for name, action in self._actions.items():
			if name not in ('previous','next'):
				action.setEnabled(which=='image')


STACKLAYOUT = 1
if STACKLAYOUT:
	class ViewersStackedLayout(QtGui.QStackedWidget):
		switchedViewer = QtCore.Signal(str)
		def __init__(self, parent, imageViewer, vlcPlayer):
			super(ViewersStackedLayout, self).__init__(parent)
			self._imageViewer = imageViewer
			self._vlcPlayer = vlcPlayer
			self.addWidget(self._imageViewer)
			self.addWidget(self._vlcPlayer)
			self.currentChanged.connect(self.onChange)

		def onChange(self, tabnum):
			if tabnum==0:
				self._vlcPlayer.pause()
				self.switchedViewer.emit('image')
			else:
				self.switchedViewer.emit('movie')

		def hideEvent(self, event):
			self._vlcPlayer.pause()
			super(ViewersStackedLayout, self).hideEvent(event)
else:
	class ViewersTabWidget(QtGui.QTabWidget):
		switchedViewer = QtCore.Signal(str)
		def __init__(self, parent, imageViewer, vlcPlayer):
			super(ViewersTabWidget, self).__init__(parent)
			self._imageViewer = imageViewer
			self.vlcPlayer = vlcPlayer
			self.addTab(self._imageViewer, 'Image Viewer')
			self.addTab(self.vlcPlayer, 'Movie Player')
			self.currentChanged.connect(self.onChange)

		def onChange(self, tabnum):
			if tabnum==0:
				self.vlcPlayer.pause()
				self.switchedViewer.emit('image')
			else:
				self.switchedViewer.emit('movie')

		def hideEvent(self, event):
			self.vlcPlayer.pause()
			super(ViewersTabWidget, self).hideEvent(event)


class MediaViewer(QtGui.QWidget):
	"""Sample app to test the :class:`ImageViewer` class."""
	# TODO: Each FileInfo widget has its own MediaViewer. We're reusing the
	# same MediaViewer for the Gallery - maybe we want to do that here as well?
	# Otherwise, we'll risk ending up with lot of VLC instances all over the
	# place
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
		self._firstShow = False
		self.closeOnEscapePressed = closeOnEscapePressed

		super(MediaViewer, self).__init__(parent)
		self.setWindowTitle(os.path.basename(self.imagePath(startAt)))

		layout = QtGui.QVBoxLayout(self)
		layout.setContentsMargins(0,0,0,0)
		layout.setSpacing(0)
		self.setLayout(layout)

		self._imageViewer = ImageViewer(self,
		                                self.imagePath(startAt),
		                                "View 1",
		                                parentedToMainWindow=self._qshotWindow is not None)
		self._imageViewer.enableHandDrag(True)
		##self._imageViewer.fitToWindow(force=True)
		##self._imageViewer.transformChanged.connect(self.transformChanged)
		##self._imageViewer.scrollChanged.connect(self.scrollChanged)
		self._imageViewer._view.wheelChange.connect(self.switchImage)

		# FIXME: Stupid toolbar belongs to this class. SHould be in ImageViewer class
		self.toolbar = self._addToolBar()
		self.toolbar.wheelChange.connect(self.switchImage)
		layout.addWidget(self.toolbar)

		self.vlcPlayer = vlc.PlayerWidget(self)
		#self.vlcPlayer.setStyleSheet('background:rgb(65,65,65)')
		#layout.addWidget(self.player)

		if STACKLAYOUT:
			self.stackedLayout = ViewersStackedLayout(self, self._imageViewer, self.vlcPlayer)
			#layout.addLayout(self.stackedLayout)
		else:
			self.stackedLayout = ViewersTabWidget(self, self._imageViewer, self.vlcPlayer)
		layout.addWidget(self.stackedLayout)
		self.stackedLayout.switchedViewer.connect(self.toolbar.switchedViewer)

		self.eventCounter = 0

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

	def switchImage(self, direction):
		num = 0
		if direction==0:
			num = self.currentImage - 1
		else:
			num = self.currentImage + 1

		if num > -1 and num < len(self.images):
			#self._imageViewer.deleteLater()
			self.setMedia(num)

	def jumpTo(self, num):
		if num > -1 and num < len(self.images):
			self.setMedia(num)

	def setMedia(self, num):
		# A bit messy, since this also contains code specific to GalleryViewer for the time being
		self.currentImage = num
		self.currentEntity = self.images[num] # Gallery view only needs this

		imageFormats = map(str, QtGui.QImageReader.supportedImageFormats())
		path = self.imagePath(num)
		ext = os.path.splitext(path)[-1][1:]

		try:
			isImSeq = self.currentEntity['format']=='imseq' # Gallery view only needs this
		except TypeError:
			isImSeq = False

		if ext.lower() not in imageFormats or isImSeq:
			import qshot.qt.vlc
			if ext.lower() in qshot.qt.vlc.VLC_FORMATS:
				self.stackedLayout.setCurrentWidget(self.vlcPlayer)
				self.vlcPlayer.openFile(path)
			else:
				pix1 = QtGui.QPixmap("S:\pipeline\qshot_storage2\misc\placeholders\gallery_fileformat.jpg")
				thumbnail = self.currentEntity['thumbnail']
				if thumbnail:
					pix2 = QtGui.QPixmap(thumbnail['thumbnail_path'])
					painter = QtGui.QPainter(pix1)
					scale = 1.5
					painter.drawPixmap(30, 30,
						               (pix2.width() * scale) +30,
						               (pix2.height() * scale) +30,
						               pix2)
					painter.end()
				self._imageViewer.pixmap = pix1
		else:
			self.stackedLayout.setCurrentWidget(self._imageViewer)
			self._imageViewer.pixmap = QtGui.QPixmap(path)

		try:
			# Gallery view only - use signal for this
			self.toolbar.setCheckedStatusButton(self.currentEntity['status'])
		except AttributeError:
			pass

		name = os.path.basename(self.imagePath(num))
		try:
			if self.currentEntity['link_code']:
				name = u'%s: %s' % (self.currentEntity['link_code'], name)
		except TypeError:
			pass

		if self._qshotWindow:
			self._qshotWindow.setStatusTip(name)
			self._qshotWindow.setWindowTitle(name)
		else:
			self.setWindowTitle(name)

	def pausePlayback(self):
		self.vlcPlayer.pause()

	def showEvent(self, event):
		super(MediaViewer, self).showEvent(event)
		if not self._firstShow:
			self._imageViewer.fitToWindow(force=True)
			self._firstShow = True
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
##            super(MediaViewer, self).keyPressEvent(keyEvent)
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
##            super(MediaViewer, self).keyReleaseEvent(keyEvent)


def WITH(x):
	return True

if __name__ == '__main__':
	from qshot import Path
	from qshot.qt.launch import launch
	launch(MediaViewer, parent=None,
		   images=[r'D:\E\PYTHON\gillian\4o4G1N8.jpg',
	               r'C:\qvisten_pipeline\qshot-dev\qshot\qt\vlc\q038.0_s007.0_layout_v001.mov',
	               r"E:\1920 1920s - A Journey To Mars (CCCP).jpg"],
		   dark=True)