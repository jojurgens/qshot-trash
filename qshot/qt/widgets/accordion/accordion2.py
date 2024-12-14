"""
Todo: add a series of code samples showing how to maipulate an existing AccordionWidget or a specific AccoridonItems

Something like this

   # Create a new box with a widget:
   AccordionWidget.addItem('foo', 'Bsarf', <dsome widget>...)

   # Collapse a box
   ....

   # Move box up, down...
**********************************************

Bug: Blue underline is always




"""

import os
import qshot
import qshot.qt
from qshot.qt import QtCore, QtGui, Qt
from qshot.qt.QtCore import Qt, pyqtSignal, QRect, QEvent, QMimeData
from qshot.qt.QtGui import (
	QApplication, QVBoxLayout, QWidget, QScrollArea, QCursor, QDrag, QPixmap,
	QPainter, QFormLayout, QLabel, QLineEdit, QComboBox, QCheckBox, QSpinBox,
	QGroupBox, QColor, QFont, QFrame, QMouseEvent
)
from qshot.qt.qthelpers import makeColor
import qshot.icons2 as qicons
import qshot.qt.style as qtstyle
import qshot.qt.style.colors
from qshot.qsix import range2
from qshot import loggers

LOGALOT = False
ICONDIR = qshot.Path(__file__).parent / 'icons'

class AccordionConfig(object):
	# type: () -> None
	"""Config constants."""
	HEADER_HEIGHT = 25
	ITEM_CORNER_RADIUS = 4
	DEFAULT_SPACING = 3
	DEFAULT_MARGIN_L = 3
	DEFAULT_MARGIN_T = 3
	DEFAULT_MARGIN_R = 7
	DEFAULT_MARGIN_B = 3
	DEFAULT_GROUPBOX_MARGIN = 10
	DEFAULT_GROUPBOX_TOP_MARGIN = 20
	DEFAULT_GROUPBOX_SIDE_MARGIN = 10
	DEFAULT_GROUPBOX_BOTTOM_MARGIN = 15

	ROLLOUT_BOXED = 1
	ROLLOUT_ROUNDED = 2

	DRAGDROP_MODE_NONE = 0
	DRAGDROP_MODE_INTERNAL = 1

	DROP_BEHAVIOR_SPLIT_THRESHOLD = 0.5

	COLORS = qshot.qt.style.colors.accordion
	SHOW_UNDERLINE = False

class Icons:
	icondir = qshot.Path(__file__).parent / 'icons'
	close = icondir / 'closeTriangle.png'
	clear = icondir / 'clear.png'
	config = icondir / 'config10.png'


class ClearButton(object):
	"""Clear button helper."""
	def __init__(self, parent): # type: (QWidget) -> None
		"""Initialize clear button properties and icon."""
		self.iconOffsetRight = 20
		self.iconOffsetTop = 6
		self.offsetRight = 20
		self.offsetTop = 3
		self.width = 16
		self.height = 16
		self.parent = parent
		self.icon = QPixmap(ICONDIR / 'clear.png')

	def rect(self): # type: () -> QRect
		"""Return button rectangle."""
		rect = self.parent.rect()
		return QRect(
			rect.right() - self.offsetRight,
			rect.y() + self.offsetTop,
			self.width,
			self.height,
		)

	def isClicked(self, event): # type: (QMouseEvent) -> bool
		"""Return True if event is a left-click on the button."""
		return event.button() == Qt.LeftButton and self.rect().contains(event.pos())


class DragMixin(object):
	"""Mixin for drag and drop support."""
	def dragDropRect(self): # type: () -> QRect
		"""Return rectangle for drag handle."""
		rect = self.rect() # type: ignore
		return QRect(
			rect.left() + 50, rect.y(), rect.right() - 50, AccordionConfig.HEADER_HEIGHT
		)


class CollapseMixin(object):
	# type: () -> None
	"""Mixin for collapse support."""
	def expandCollapseRect(self):
		# type: () -> QRect
		"""Return rectangle for toggling collapsed state."""
		return QRect(
			0, 0, self.width()-50, AccordionConfig.HEADER_HEIGHT # type: ignore
		)


class AccordionItem(QGroupBox, DragMixin, CollapseMixin):
	# type: (QScrollArea, str, str, QWidget, str) -> None
	"""Accordion item with collapse, drag, and menu support."""
	_log = loggers.getLogger(__name__+'.AccordionItem')
	clear_selection = pyqtSignal()

	def __init__(self, accordion, code, title, widget, icon=''):
		# type: (QScrollArea, str, str, QWidget, str) -> None
		"""
		Initialize item, set layout, handle collapse state, show icons, and support drag-drop reordering.
		"""
		QGroupBox.__init__(self, accordion)
		self._log.nag2('')
		layout = QVBoxLayout()
		layout.setContentsMargins(
			AccordionConfig.DEFAULT_GROUPBOX_MARGIN,
			AccordionConfig.DEFAULT_GROUPBOX_TOP_MARGIN,
			AccordionConfig.DEFAULT_GROUPBOX_SIDE_MARGIN,
			AccordionConfig.DEFAULT_GROUPBOX_BOTTOM_MARGIN,
		)
		layout.setSpacing(0)
		layout.addWidget(widget)
		self.setLayout(layout)
		self.setFlat(True)
		self.setStyleSheet("QGroupBox { border: none; }")

		self.MOUSE_OVER = False
		self._accordionWidget = accordion
		self._rolloutStyle = AccordionConfig.ROLLOUT_ROUNDED
		self._dragDropMode = AccordionConfig.DRAGDROP_MODE_NONE
		self._showClearButton = False
		self._code = code
		self.setAcceptDrops(True)
		self.setContextMenuPolicy(Qt.CustomContextMenu)
		self.customContextMenuRequested.connect(self.showMenu)
		self._widget = widget
		self._collapsed = False
		self._collapsible = True
		self._clicked = False
		self._customData = {}

		ic = qicons.Icon(Icons.close)
		self._pixmap = ic.getQPixmap(invert='maybe')

		self._default_close_icon = self._pixmap
		self._clear = QPixmap(Icons.clear)
		self._config = QPixmap(Icons.config)
		self.custom_icon = (self._pixmap != self._default_close_icon)

		self.clearButton = ClearButton(self)
		self.tits = title
		self.setTitle(title)
		self.COLORS = AccordionConfig.COLORS
		self._blueLabelState = False

	def accordionWidget(self): # type: () -> QScrollArea
		"""Return parent accordion widget."""
		return self._accordionWidget

	def customData(self, key, default=None):
		# type: (str, object) -> object
		"""Return stored custom data."""
		return self._customData.get(str(key), default)

	def dragEnterEvent(self, event): # type: (QtGui.QDragEnterEvent) -> None
		"""Accept drag from sibling items if internal drag-drop mode is enabled."""
		if not self._dragDropMode:
			return
		source = event.source()
		if (
			source
			and source != self
			and source.parent() == self.parent()
			and isinstance(source, AccordionItem)
		):
			event.acceptProposedAction()

	def dragMoveEvent(self, event): # type: (QtGui.QDragMoveEvent) -> None
		"""Accept drag moves from sibling items if allowed."""
		if not self._dragDropMode:
			return
		source = event.source()
		if source and source != self and source.parent() == self.parent() and isinstance(source, AccordionItem):
			event.acceptProposedAction()

	def dropEvent(self, event): # type: (QtGui.QDropEvent) -> None
		"""
		Reorder items based on drop position, inserting dragged item above or below current item.
		"""
		self._log.debug('')
		widget = event.source()
		pos = event.pos().y()
		half = self.height() * AccordionConfig.DROP_BEHAVIOR_SPLIT_THRESHOLD
		layout = self.parent().layout()
		idx = layout.indexOf(self)
		layout.removeWidget(widget)
		if pos > half:
			layout.insertWidget(idx+1, widget)
		else:
			layout.insertWidget(idx, widget)
		self._accordionWidget.emitItemsReordered()

	def dragDropMode(self): # type: () -> int
		"""Return current drag-drop mode."""
		return self._dragDropMode

	def enterEvent(self, event): # type: (QEvent) -> None
		"""Handle mouse entering item area."""
		if LOGALOT:
			self._log.debug('')
		self.accordionWidget().leaveEvent(event)
		self.MOUSE_OVER = True
		self.repaint()
		event.accept()

	def leaveEvent(self, event): # type: (QEvent) -> None
		"""Handle mouse leaving item area."""
		if not self.underMouse():
			if LOGALOT:
				self._log.debug('not under mouse')
			self.MOUSE_OVER = False
			self.repaint()
			self.accordionWidget().enterEvent(event)
		event.accept()

	def mouseReleaseEvent(self, event): # type: (QMouseEvent) -> None
		"""Toggle collapsed state if header is released."""
		self._log.debug('')
		if self._clicked and self.expandCollapseRect().contains(event.pos()):
			self.toggleCollapsed()
			event.accept()
		else:
			event.ignore()
		self._clicked = False

	def mousePressEvent(self, event): # type: (QMouseEvent) -> None
		"""
		Handle mouse press for dragging or toggling collapse, and clearing if clear button clicked.
		"""
		pos = event.pos()
		posX, posY = pos.x(), pos.y()
		x, y, w, h = self.dragDropRect().getRect()
		isWithinDragArea = (posX >= x and posX <= w) and (posY >= y and posY <= h)

		if (
			event.button() == Qt.LeftButton
			and isWithinDragArea
			and self._dragDropMode == AccordionConfig.DRAGDROP_MODE_INTERNAL
		):
			self._log.debug('dragging')
			if qshot.qt._QT5:
				pixmap = self.grab()
			else:
				pixmap = QPixmap.grabWidget(self, self.rect())
			mimeData = QMimeData()
			drag = QDrag(self)
			drag.setMimeData(mimeData)
			drag.setPixmap(pixmap)
			drag.setHotSpot(event.pos())
			drag.exec_()
			event.accept()
		elif self.clearButton.isClicked(event):
			self._log.debug('clearButton clicked; emit clear_selection')
			self.clear_selection.emit()
			event.accept()
		elif event.button() == Qt.LeftButton and self.expandCollapseRect().contains(event.pos()):
			self._log.debug('expandCollapseRect clicked')
			self._clicked = True
			event.accept()
		else:
			event.ignore()

	def isCollapsed(self): # type: () -> bool
		"""Return True if item is collapsed."""
		return self._collapsed is True

	def isCollapsible(self): # type: () -> bool
		"""Return True if collapsing is allowed."""
		return self._collapsible

	def paintEvent(self, event):
		# type: (QtGui.QPaintEvent) -> None
		"""
		Draw header, border, icons, highlight if enabled, and optionally underline header.
		"""
		painter = QPainter()
		painter.begin(self)
		painter.setRenderHint(painter.Antialiasing)
		RECT = self.rect()
		x, y, w, h = RECT.x(), RECT.y(), RECT.width() - 1, RECT.height() - 1
		roundness = AccordionConfig.ITEM_CORNER_RADIUS
		height_offset = [4, 0][self._collapsed is True]

		if self.COLORS['fill_header']:
			hdrRect = QtCore.QRect(x+1, y+1, w-1, AccordionConfig.HEADER_HEIGHT)
			painter.fillRect(hdrRect, makeColor(self.COLORS['headerColor']))

		pen = QtGui.QPen(QColor(*self.COLORS['borderColor']))
		pen.setWidthF(1)
		painter.setPen(pen)

		if self._rolloutStyle == AccordionConfig.ROLLOUT_ROUNDED:
			painter.drawRoundedRect(x+1, y+1, w-1, h-height_offset, roundness, roundness)
		else:
			painter.drawRect(x+1, y+1, w-1, h-height_offset)

		if not self.custom_icon and not self.isCollapsed():
			if qshot.qt._QT5:
				transform = QtGui.QTransform().rotate(90)
			else:
				transform = QtGui.QMatrix().rotate(90)
			rotated_pixmap = self._pixmap.transformed(transform)
			painter.drawPixmap(x + 10, y + 4, rotated_pixmap)
		else:
			painter.drawPixmap(x + 10, y + 4, self._pixmap)

		if self.isEnabled():
			color = self.COLORS['textColor']
		else:
			color = self.COLORS['textColor_disabled']

		if self._blueLabelState:
			color = (68,121,240)

		pen = QtGui.QPen(QtGui.QColor(*color))
		painter.setPen(pen)
		font = QFont()
		font.setBold(True)
		painter.setFont(font)
		ic_offset = (25, 30)[self.custom_icon]
		painter.drawText(x + ic_offset, y + 6, w, 16, Qt.AlignLeft | Qt.AlignTop, self.title())

		if AccordionConfig.SHOW_UNDERLINE:
			pen = QtGui.QPen(QtGui.QColor(68,121,240))
			pen.setWidthF(1.5)
			painter.setPen(pen)
			painter.drawLine(
				x + 1,
				y + AccordionConfig.HEADER_HEIGHT,
				x + w - 1,
				y + AccordionConfig.HEADER_HEIGHT,
			)

		if self._showClearButton:
			painter.drawPixmap(
				w - self.clearButton.iconOffsetRight,
				y + self.clearButton.iconOffsetTop,
				self.clearButton.icon,
			)

		painter.end()

	def setShowClearButton(self, state, repaint=False):
		# type: (bool, bool) -> None
		"""Enable or disable clear button and optionally repaint."""
		self._showClearButton = state
		if repaint:
			self.repaint()

	def setBlueLabelState(self, state, repaint=False):
		# type: (bool, bool) -> None
		"""Highlight header text or revert to normal color."""
		self._blueLabelState = state
		if repaint:
			self.repaint()

	def setCollapsed(self, state=True):
		# type: (bool) -> None
		"""Collapse or expand content and update layout."""
		self._log.nag(str(state))
		if self._collapsible:
			accord = self.accordionWidget()
			accord.setUpdatesEnabled(False)
			self._collapsed = state
			if state:
				self.setMinimumHeight(AccordionConfig.HEADER_HEIGHT)
				self.setMaximumHeight(AccordionConfig.HEADER_HEIGHT)
				self.widget().setVisible(False)
			else:
				self.setMinimumHeight(0)
				self.setMaximumHeight(1000000)
				self.widget().setVisible(True)
			self._accordionWidget.emitItemCollapsed(self)
			accord.setUpdatesEnabled(True)

	def setCollapsible(self, state=True): # type: (bool) -> None
		"""Enable or disable collapse functionality."""
		self._collapsible = state

	def setDragDropMode(self, mode): # type: (int) -> None
		"""Set drag-drop behavior mode."""
		self._dragDropMode = mode

	def setRolloutStyle(self, style): # type: (int) -> None
		"""Set item header style (rounded or boxed)."""
		self._rolloutStyle = style

	def showMenu(self): # type: () -> None
		"""Show context menu if triggered on header."""
		if QRect(0, 0, self.width(), AccordionConfig.HEADER_HEIGHT).contains(
			self.mapFromGlobal(QCursor.pos())
		):
			self._accordionWidget.emitItemMenuRequested(self)

	def rolloutStyle(self): # type: () -> int
		"""Return current rollout style."""
		return self._rolloutStyle

	def toggleCollapsed(self):
		# type: () -> None
		"""Toggle collapsed state."""
		self.setCollapsed(not self.isCollapsed())

	def widget(self): # type: () -> QWidget
		"""Return associated content widget."""
		return self._widget


class AccordionWidget(QScrollArea):
	_log = loggers.getLogger(__name__+'.AccordionWidget')

	itemCollapsed = pyqtSignal(AccordionItem)
	itemMenuRequested = pyqtSignal(AccordionItem)
	itemDragFailed = pyqtSignal(AccordionItem)
	itemsReordered = pyqtSignal()

	def __init__(self, parent):
		# type: (QWidget) -> None
		"""Initialize accordion container with scroll area and default style."""
		try:
			QScrollArea.__init__(self, parent)
		except:
			QScrollArea.__init__(self, None)

		self.setFrameShape(QScrollArea.NoFrame)
		self.setAutoFillBackground(False)
		self.setWidgetResizable(True)
		self.setMouseTracking(True)
		self.verticalScrollBar().setMaximumWidth(20)

		widget = QWidget(self)
		self._rolloutStyle = AccordionConfig.ROLLOUT_ROUNDED
		self._dragDropMode = AccordionConfig.DRAGDROP_MODE_NONE
		self._itemClass = AccordionItem

		layout = QVBoxLayout()
		layout.setContentsMargins(
			AccordionConfig.DEFAULT_MARGIN_L,
			AccordionConfig.DEFAULT_MARGIN_T,
			AccordionConfig.DEFAULT_MARGIN_R,
			AccordionConfig.DEFAULT_MARGIN_B,
		)
		layout.setSpacing(AccordionConfig.DEFAULT_SPACING)
		layout.addStretch(1)
		widget.setLayout(layout)
		self.mainLayout = layout
		self.setWidget(widget)
		self.setDragDropMode(AccordionConfig.DRAGDROP_MODE_INTERNAL)

		if qshot._GUI_STYLE != 'light':
			self.setVerticalScrollBar(qtstyle.STYLESHEET.ScrollBar(self))
			self.setHorizontalScrollBar(qtstyle.STYLESHEET.ScrollBar(self))

	def addItem(self, code, title, widget, collapsed=False, **swallow):
		# type: (str, str, QWidget, bool, dict) -> AccordionItem
		"""Add a new item with given code, title, widget, and optional collapsed state."""
		self.setUpdatesEnabled(False)
		item = self._itemClass(self, code, title, widget)
		item.setRolloutStyle(self.rolloutStyle())
		item.setDragDropMode(self.dragDropMode())
		layout = self.widget().layout()
		layout.insertWidget(layout.count() - 1, item)
		if collapsed:
			item.setCollapsed(collapsed)
		self.setUpdatesEnabled(True)
		return item

	if not qshot._PY3:
		# Not entirely sure what this is for, but it broke scrolling in Python 3, so...
		def eventFilter(self, object, event):
			# type: (QObject, QEvent) -> bool
			"""Filter events to handle mouse interactions inside the scroll area."""
			if event.type() == QEvent.MouseButtonPress:
				self.mousePressEvent(event)
				return True
			elif event.type() == QEvent.MouseMove:
				self.mouseMoveEvent(event)
				return True
			elif event.type() == QEvent.MouseButtonRelease:
				self.mouseReleaseEvent(event)
				return True
			return False

	def canScroll(self): # type: () -> bool
		"""Return True if vertical scrolling is possible."""
		return self.verticalScrollBar().maximum() > 0

	def count(self): # type: () -> int
		"""Return number of items."""
		return self.widget().layout().count() - 1

	def dragDropMode(self): # type: () -> int
		"""Return current drag-drop mode."""
		return self._dragDropMode

	def indexOf(self, w): # type: (QWidget) -> int
		"""Return index of item that holds the given widget."""
		layout = self.widget().layout()
		for i in range2(layout.count()):
			it = layout.itemAt(i)
			wd = it.widget()
			if wd and wd.widget() == w:
				return i
		return -1

	def isBoxedMode(self): # type: () -> bool
		"""Return True if rollout style is boxed."""
		return self._rolloutStyle == AccordionConfig.ROLLOUT_BOXED

	def itemClass(self): # type: () -> type
		"""Return the current item class used."""
		return self._itemClass

	def itemAt(self, index):
		# type: (int) -> AccordionItem
		"""Return item at given index."""
		layout = self.widget().layout()
		if 0 <= index < layout.count() - 1:
			return layout.itemAt(index).widget()
		return None

	def emitItemCollapsed(self, item): # type: (AccordionItem) -> None
		"""Emit signal when item collapsed state changes."""
		if not self.signalsBlocked():
			self.itemCollapsed.emit(item)

	def emitItemDragFailed(self, item): # type: (AccordionItem) -> None
		"""Emit signal if drag action fails."""
		if not self.signalsBlocked():
			self.itemDragFailed.emit(item)

	def emitItemMenuRequested(self, item): # type: (AccordionItem) -> None
		"""Emit signal when context menu is requested for an item."""
		if not self.signalsBlocked():
			self.itemMenuRequested.emit(item)

	def emitItemsReordered(self): # type: () -> None
		"""Emit signal after items are reordered."""
		if not self.signalsBlocked():
			self.itemsReordered.emit()

	def moveItemDown(self, index):
		# type: (int) -> None
		"""Move item down by one position if possible."""
		layout = self.widget().layout()
		if (layout.count() - 1) > (index + 1):
			w = layout.takeAt(index).widget()
			layout.insertWidget(index + 1, w)

	def moveItemUp(self, index):
		# type: (int) -> None
		"""Move item up by one position if possible."""
		if index > 0:
			layout = self.widget().layout()
			w = layout.takeAt(index).widget()
			layout.insertWidget(index - 1, w)

	def setDragDropMode(self, dragDropMode):
		# type: (int) -> None
		"""Set drag-drop mode for all items."""
		self._dragDropMode = dragDropMode
		for item in self.findChildren(AccordionItem):
			item.setDragDropMode(self._dragDropMode)

	def setItemClass(self, itemClass):
		# type: (type) -> None
		"""Set custom item class to be used when adding items."""
		self._itemClass = itemClass

	def rolloutStyle(self):
		# type: () -> int
		"""Return current rollout style."""
		return self._rolloutStyle

	def takeAt(self, index):
		# type: (int) -> QWidget
		"""Remove and return the widget at given index."""
		self.setUpdatesEnabled(False)
		layout = self.widget().layout()
		w = None
		if 0 <= index < layout.count() - 1:
			it = layout.itemAt(index)
			w = it.widget()
			layout.removeWidget(w)
			w.close()
		self.setUpdatesEnabled(True)
		return w

	def widgetAt(self, index):
		# type: (int) -> QWidget
		"""Return the content widget at given index."""
		it = self.itemAt(index)
		if it:
			return it.widget()
		return None

	def getItemsState(self):
		# type: () -> dict
		"""
		Return a dict with current order of items and their collapsed states.
		"""
		order = []
		collapse = {}
		layout = self.widget().layout()
		for i in range2(layout.count()-1):
			it = self.itemAt(i)
			if it:
				order.append(it._code)
				collapse[it._code] = it.isCollapsed()
		return {'order': order, 'collapse': collapse}

	def setItemsState(self, order=None, collapse=None):
		# type: (list, dict) -> None
		"""
		Set items' order and collapsed states, reordering items and applying stored collapse info.
		"""
		if order:
			current_items = []
			layout = self.widget().layout()
			for i in reversed(range2(layout.count()-1)):
				w = layout.takeAt(i).widget()
				current_items.append(w)
			current_dict = {w._code: w for w in current_items}
			for code in order:
				if code in current_dict:
					layout.insertWidget(layout.count()-1, current_dict[code])
			for code, w in current_dict.items():
				if code not in order:
					layout.insertWidget(layout.count()-1, w)

		if collapse:
			for i in range2(self.count()):
				it = self.itemAt(i)
				if it and it._code in collapse:
					it.setCollapsed(collapse[it._code])

	def setAllCollapsed(self, state=True):
		# type: (bool) -> None
		"""Collapse or expand all items."""
		for i in range2(self.count()):
			it = self.itemAt(i)
			if it:
				it.setCollapsed(state)
