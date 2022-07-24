from __future__ import print_function
import traceback
import qshot
from PySide2.QtWidgets import *
from qshot.qt.tank.debug import monitor_qobject_lifetime

class QWidget(QWidget):
	def __init__(self, parent=None):
		super(QWidget, self).__init__(parent)
		monitor_qobject_lifetime(self)

		if parent is None:
			tb = traceback.extract_stack()[-2]
			if not tb[0].endswith('_ui.py'):
				print('Orphan QWidget - called by {2} - {0}, line {1}'.format(*tb))
				self
		if 'QshotWindow' in str(parent):
			tb = traceback.extract_stack()[-2]
			if not tb[0].endswith('_ui.py'):
				parent

class QAbstractButton(QAbstractButton):
	def __init__(self, *args):
		super(QAbstractButton, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QAbstractGraphicsShapeItem(QAbstractGraphicsShapeItem):
	def __init__(self, *args):
		super(QAbstractGraphicsShapeItem, self).__init__(*args)

class QAbstractItemDelegate(QAbstractItemDelegate):
	def __init__(self, *args):
		super(QAbstractItemDelegate, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QAbstractItemView(QAbstractItemView):
	def __init__(self, *args):
		super(QAbstractItemView, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QAbstractScrollArea(QAbstractScrollArea):
	def __init__(self, *args):
		super(QAbstractScrollArea, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QAbstractSlider(QAbstractSlider):
	def __init__(self, *args):
		super(QAbstractSlider, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QAbstractSpinBox(QAbstractSpinBox):
	def __init__(self, *args):
		super(QAbstractSpinBox, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QAction(QAction):
	def __init__(self, *args):
		super(QAction, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QActionGroup(QActionGroup):
	def __init__(self, *args):
		super(QActionGroup, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QApplication(QApplication):
	def __init__(self, *args):
		super(QApplication, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QBoxLayout(QBoxLayout):
	def __init__(self, *args):
		super(QBoxLayout, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QButtonGroup(QButtonGroup):
	def __init__(self, *args):
		super(QButtonGroup, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QCalendarWidget(QCalendarWidget):
	def __init__(self, *args):
		super(QCalendarWidget, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QCheckBox(QCheckBox):
	def __init__(self, *args):
		super(QCheckBox, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QColorDialog(QColorDialog):
	def __init__(self, *args):
		super(QColorDialog, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QColumnView(QColumnView):
	def __init__(self, *args):
		super(QColumnView, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QComboBox(QComboBox):
	def __init__(self, *args):
		super(QComboBox, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QCommandLinkButton(QCommandLinkButton):
	def __init__(self, *args):
		super(QCommandLinkButton, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QCommonStyle(QCommonStyle):
	def __init__(self, *args):
		super(QCommonStyle, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QCompleter(QCompleter):
	def __init__(self, *args):
		super(QCompleter, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QDataWidgetMapper(QDataWidgetMapper):
	def __init__(self, *args):
		super(QDataWidgetMapper, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QDateEdit(QDateEdit):
	def __init__(self, *args):
		super(QDateEdit, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QDateTimeEdit(QDateTimeEdit):
	def __init__(self, *args):
		super(QDateTimeEdit, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QDesktopWidget(QDesktopWidget):
	def __init__(self, *args):
		super(QDesktopWidget, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QDial(QDial):
	def __init__(self, *args):
		super(QDial, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QDialog(QDialog):
	def __init__(self, *args):
		super(QDialog, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QDialogButtonBox(QDialogButtonBox):
	def __init__(self, *args):
		super(QDialogButtonBox, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QDirModel(QDirModel):
	def __init__(self, *args):
		super(QDirModel, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QDockWidget(QDockWidget):
	def __init__(self, *args):
		super(QDockWidget, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QDoubleSpinBox(QDoubleSpinBox):
	def __init__(self, *args):
		super(QDoubleSpinBox, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QErrorMessage(QErrorMessage):
	def __init__(self, *args):
		super(QErrorMessage, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QFileDialog(QFileDialog):
	def __init__(self, *args):
		super(QFileDialog, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QFileIconProvider(QFileIconProvider):
	def __init__(self, *args):
		super(QFileIconProvider, self).__init__(*args)

class QFileSystemModel(QFileSystemModel):
	def __init__(self, *args):
		super(QFileSystemModel, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QFocusFrame(QFocusFrame):
	def __init__(self, *args):
		super(QFocusFrame, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QFontComboBox(QFontComboBox):
	def __init__(self, *args):
		super(QFontComboBox, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QFontDialog(QFontDialog):
	def __init__(self, *args):
		super(QFontDialog, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QFormLayout(QFormLayout):
	def __init__(self, *args):
		super(QFormLayout, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QFrame(QFrame):
	def __init__(self, *args):
		super(QFrame, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGesture(QGesture):
	def __init__(self, *args):
		super(QGesture, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGestureEvent(QGestureEvent):
	def __init__(self, *args):
		super(QGestureEvent, self).__init__(*args)

class QGestureRecognizer(QGestureRecognizer):
	def __init__(self, *args):
		super(QGestureRecognizer, self).__init__(*args)

##class QGraphicsAnchor(QGraphicsAnchor):
##	def __init__(self, *args):
##		super(QGraphicsAnchor, self).__init__(*args)
##		monitor_qobject_lifetime(self)

class QGraphicsAnchorLayout(QGraphicsAnchorLayout):
	def __init__(self, *args):
		super(QGraphicsAnchorLayout, self).__init__(*args)

class QGraphicsBlurEffect(QGraphicsBlurEffect):
	def __init__(self, *args):
		super(QGraphicsBlurEffect, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsColorizeEffect(QGraphicsColorizeEffect):
	def __init__(self, *args):
		super(QGraphicsColorizeEffect, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsDropShadowEffect(QGraphicsDropShadowEffect):
	def __init__(self, *args):
		super(QGraphicsDropShadowEffect, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsEffect(QGraphicsEffect):
	def __init__(self, *args):
		super(QGraphicsEffect, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsEllipseItem(QGraphicsEllipseItem):
	def __init__(self, *args):
		super(QGraphicsEllipseItem, self).__init__(*args)

class QGraphicsGridLayout(QGraphicsGridLayout):
	def __init__(self, *args):
		super(QGraphicsGridLayout, self).__init__(*args)

class QGraphicsItem(QGraphicsItem):
	def __init__(self, *args):
		super(QGraphicsItem, self).__init__(*args)

class QGraphicsItemAnimation(QGraphicsItemAnimation):
	def __init__(self, *args):
		super(QGraphicsItemAnimation, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsItemGroup(QGraphicsItemGroup):
	def __init__(self, *args):
		super(QGraphicsItemGroup, self).__init__(*args)

class QGraphicsLayout(QGraphicsLayout):
	def __init__(self, *args):
		super(QGraphicsLayout, self).__init__(*args)

class QGraphicsLayoutItem(QGraphicsLayoutItem):
	def __init__(self, *args):
		super(QGraphicsLayoutItem, self).__init__(*args)

class QGraphicsLineItem(QGraphicsLineItem):
	def __init__(self, *args):
		super(QGraphicsLineItem, self).__init__(*args)

class QGraphicsLinearLayout(QGraphicsLinearLayout):
	def __init__(self, *args):
		super(QGraphicsLinearLayout, self).__init__(*args)

class QGraphicsObject(QGraphicsObject):
	def __init__(self, *args):
		super(QGraphicsObject, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsOpacityEffect(QGraphicsOpacityEffect):
	def __init__(self, *args):
		super(QGraphicsOpacityEffect, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsPathItem(QGraphicsPathItem):
	def __init__(self, *args):
		super(QGraphicsPathItem, self).__init__(*args)

class QGraphicsPixmapItem(QGraphicsPixmapItem):
	def __init__(self, *args):
		super(QGraphicsPixmapItem, self).__init__(*args)

class QGraphicsPolygonItem(QGraphicsPolygonItem):
	def __init__(self, *args):
		super(QGraphicsPolygonItem, self).__init__(*args)

class QGraphicsProxyWidget(QGraphicsProxyWidget):
	def __init__(self, *args):
		super(QGraphicsProxyWidget, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsRectItem(QGraphicsRectItem):
	def __init__(self, *args):
		super(QGraphicsRectItem, self).__init__(*args)

class QGraphicsRotation(QGraphicsRotation):
	def __init__(self, *args):
		super(QGraphicsRotation, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsScale(QGraphicsScale):
	def __init__(self, *args):
		super(QGraphicsScale, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsScene(QGraphicsScene):
	def __init__(self, *args):
		super(QGraphicsScene, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsSceneContextMenuEvent(QGraphicsSceneContextMenuEvent):
	def __init__(self, *args):
		super(QGraphicsSceneContextMenuEvent, self).__init__(*args)

class QGraphicsSceneDragDropEvent(QGraphicsSceneDragDropEvent):
	def __init__(self, *args):
		super(QGraphicsSceneDragDropEvent, self).__init__(*args)

class QGraphicsSceneEvent(QGraphicsSceneEvent):
	def __init__(self, *args):
		super(QGraphicsSceneEvent, self).__init__(*args)

class QGraphicsSceneHelpEvent(QGraphicsSceneHelpEvent):
	def __init__(self, *args):
		super(QGraphicsSceneHelpEvent, self).__init__(*args)

class QGraphicsSceneHoverEvent(QGraphicsSceneHoverEvent):
	def __init__(self, *args):
		super(QGraphicsSceneHoverEvent, self).__init__(*args)

class QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent):
	def __init__(self, *args):
		super(QGraphicsSceneMouseEvent, self).__init__(*args)

class QGraphicsSceneMoveEvent(QGraphicsSceneMoveEvent):
	def __init__(self, *args):
		super(QGraphicsSceneMoveEvent, self).__init__(*args)

class QGraphicsSceneResizeEvent(QGraphicsSceneResizeEvent):
	def __init__(self, *args):
		super(QGraphicsSceneResizeEvent, self).__init__(*args)

class QGraphicsSceneWheelEvent(QGraphicsSceneWheelEvent):
	def __init__(self, *args):
		super(QGraphicsSceneWheelEvent, self).__init__(*args)

class QGraphicsSimpleTextItem(QGraphicsSimpleTextItem):
	def __init__(self, *args):
		super(QGraphicsSimpleTextItem, self).__init__(*args)

class QGraphicsTextItem(QGraphicsTextItem):
	def __init__(self, *args):
		super(QGraphicsTextItem, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsTransform(QGraphicsTransform):
	def __init__(self, *args):
		super(QGraphicsTransform, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsView(QGraphicsView):
	def __init__(self, *args):
		super(QGraphicsView, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsWidget(QGraphicsWidget):
	def __init__(self, *args):
		super(QGraphicsWidget, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGridLayout(QGridLayout):
	def __init__(self, *args):
		super(QGridLayout, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGroupBox(QGroupBox):
	def __init__(self, *args):
		super(QGroupBox, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QHBoxLayout(QHBoxLayout):
	def __init__(self, *args):
		super(QHBoxLayout, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QHeaderView(QHeaderView):
	def __init__(self, *args):
		super(QHeaderView, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QInputDialog(QInputDialog):
	def __init__(self, *args):
		super(QInputDialog, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QItemDelegate(QItemDelegate):
	def __init__(self, *args):
		super(QItemDelegate, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QItemEditorCreatorBase(QItemEditorCreatorBase):
	def __init__(self, *args):
		super(QItemEditorCreatorBase, self).__init__(*args)

class QItemEditorFactory(QItemEditorFactory):
	def __init__(self, *args):
		super(QItemEditorFactory, self).__init__(*args)

class QKeyEventTransition(QKeyEventTransition):
	def __init__(self, *args):
		super(QKeyEventTransition, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QLCDNumber(QLCDNumber):
	def __init__(self, *args):
		super(QLCDNumber, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QLabel(QLabel):
	def __init__(self, *args):
		super(QLabel, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QLayout(QLayout):
	def __init__(self, *args):
		super(QLayout, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QLayoutItem(QLayoutItem):
	def __init__(self, *args):
		super(QLayoutItem, self).__init__(*args)

class QLineEdit(QLineEdit):
	def __init__(self, *args):
		super(QLineEdit, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QListWidget(QListWidget):
	def __init__(self, *args):
		super(QListWidget, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QListWidgetItem(QListWidgetItem):
	def __init__(self, *args):
		super(QListWidgetItem, self).__init__(*args)

##class QMainWindow(QMainWindow):
##	def __init__(self, *args):
##		super(QMainWindow, self).__init__(*args)
##		monitor_qobject_lifetime(self)

class QMdiArea(QMdiArea):
	def __init__(self, *args):
		super(QMdiArea, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QMdiSubWindow(QMdiSubWindow):
	def __init__(self, *args):
		super(QMdiSubWindow, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QMenu(QMenu):
	def __init__(self, *args):
		super(QMenu, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QMenuBar(QMenuBar):
	def __init__(self, *args):
		super(QMenuBar, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QMessageBox(QMessageBox):
	def __init__(self, *args):
		super(QMessageBox, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QMouseEventTransition(QMouseEventTransition):
	def __init__(self, *args):
		super(QMouseEventTransition, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QPanGesture(QPanGesture):
	def __init__(self, *args):
		super(QPanGesture, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QPinchGesture(QPinchGesture):
	def __init__(self, *args):
		super(QPinchGesture, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QPlainTextDocumentLayout(QPlainTextDocumentLayout):
	def __init__(self, *args):
		super(QPlainTextDocumentLayout, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QPlainTextEdit(QPlainTextEdit):
	def __init__(self, *args):
		super(QPlainTextEdit, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QProgressBar(QProgressBar):
	def __init__(self, *args):
		super(QProgressBar, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QProgressDialog(QProgressDialog):
	def __init__(self, *args):
		super(QProgressDialog, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QPushButton(QPushButton):
	def __init__(self, *args):
		super(QPushButton, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QRadioButton(QRadioButton):
	def __init__(self, *args):
		super(QRadioButton, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QRubberBand(QRubberBand):
	def __init__(self, *args):
		super(QRubberBand, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QScrollArea(QScrollArea):
	def __init__(self, *args):
		super(QScrollArea, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QScrollBar(QScrollBar):
	def __init__(self, *args):
		super(QScrollBar, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QShortcut(QShortcut):
	def __init__(self, *args):
		super(QShortcut, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QSizeGrip(QSizeGrip):
	def __init__(self, *args):
		super(QSizeGrip, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QSizePolicy(QSizePolicy):
	def __init__(self, *args):
		super(QSizePolicy, self).__init__(*args)

class QSlider(QSlider):
	def __init__(self, *args):
		super(QSlider, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QSpacerItem(QSpacerItem):
	def __init__(self, *args):
		super(QSpacerItem, self).__init__(*args)

class QSpinBox(QSpinBox):
	def __init__(self, *args):
		super(QSpinBox, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QSplashScreen(QSplashScreen):
	def __init__(self, *args):
		super(QSplashScreen, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QSplitter(QSplitter):
	def __init__(self, *args):
		super(QSplitter, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QSplitterHandle(QSplitterHandle):
	def __init__(self, *args):
		super(QSplitterHandle, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QStackedLayout(QStackedLayout):
	def __init__(self, *args):
		super(QStackedLayout, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QStackedWidget(QStackedWidget):
	def __init__(self, *args):
		super(QStackedWidget, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QStatusBar(QStatusBar):
	def __init__(self, *args):
		super(QStatusBar, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QStyle(QStyle):
	def __init__(self, *args):
		super(QStyle, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QStyleFactory(QStyleFactory):
	def __init__(self, *args):
		super(QStyleFactory, self).__init__(*args)

class QStyleHintReturn(QStyleHintReturn):
	def __init__(self, *args):
		super(QStyleHintReturn, self).__init__(*args)

class QStyleHintReturnMask(QStyleHintReturnMask):
	def __init__(self, *args):
		super(QStyleHintReturnMask, self).__init__(*args)

class QStyleHintReturnVariant(QStyleHintReturnVariant):
	def __init__(self, *args):
		super(QStyleHintReturnVariant, self).__init__(*args)

class QStyleOption(QStyleOption):
	def __init__(self, *args):
		super(QStyleOption, self).__init__(*args)

class QStyleOptionButton(QStyleOptionButton):
	def __init__(self, *args):
		super(QStyleOptionButton, self).__init__(*args)

class QStyleOptionComboBox(QStyleOptionComboBox):
	def __init__(self, *args):
		super(QStyleOptionComboBox, self).__init__(*args)

class QStyleOptionComplex(QStyleOptionComplex):
	def __init__(self, *args):
		super(QStyleOptionComplex, self).__init__(*args)

class QStyleOptionDockWidget(QStyleOptionDockWidget):
	def __init__(self, *args):
		super(QStyleOptionDockWidget, self).__init__(*args)

class QStyleOptionFocusRect(QStyleOptionFocusRect):
	def __init__(self, *args):
		super(QStyleOptionFocusRect, self).__init__(*args)

class QStyleOptionFrame(QStyleOptionFrame):
	def __init__(self, *args):
		super(QStyleOptionFrame, self).__init__(*args)

class QStyleOptionGraphicsItem(QStyleOptionGraphicsItem):
	def __init__(self, *args):
		super(QStyleOptionGraphicsItem, self).__init__(*args)

class QStyleOptionGroupBox(QStyleOptionGroupBox):
	def __init__(self, *args):
		super(QStyleOptionGroupBox, self).__init__(*args)

class QStyleOptionHeader(QStyleOptionHeader):
	def __init__(self, *args):
		super(QStyleOptionHeader, self).__init__(*args)

class QStyleOptionMenuItem(QStyleOptionMenuItem):
	def __init__(self, *args):
		super(QStyleOptionMenuItem, self).__init__(*args)

class QStyleOptionProgressBar(QStyleOptionProgressBar):
	def __init__(self, *args):
		super(QStyleOptionProgressBar, self).__init__(*args)

class QStyleOptionRubberBand(QStyleOptionRubberBand):
	def __init__(self, *args):
		super(QStyleOptionRubberBand, self).__init__(*args)

class QStyleOptionSizeGrip(QStyleOptionSizeGrip):
	def __init__(self, *args):
		super(QStyleOptionSizeGrip, self).__init__(*args)

class QStyleOptionSlider(QStyleOptionSlider):
	def __init__(self, *args):
		super(QStyleOptionSlider, self).__init__(*args)

class QStyleOptionSpinBox(QStyleOptionSpinBox):
	def __init__(self, *args):
		super(QStyleOptionSpinBox, self).__init__(*args)

class QStyleOptionTab(QStyleOptionTab):
	def __init__(self, *args):
		super(QStyleOptionTab, self).__init__(*args)

class QStyleOptionTabBarBase(QStyleOptionTabBarBase):
	def __init__(self, *args):
		super(QStyleOptionTabBarBase, self).__init__(*args)

class QStyleOptionTabWidgetFrame(QStyleOptionTabWidgetFrame):
	def __init__(self, *args):
		super(QStyleOptionTabWidgetFrame, self).__init__(*args)

class QStyleOptionTitleBar(QStyleOptionTitleBar):
	def __init__(self, *args):
		super(QStyleOptionTitleBar, self).__init__(*args)

class QStyleOptionToolBar(QStyleOptionToolBar):
	def __init__(self, *args):
		super(QStyleOptionToolBar, self).__init__(*args)

class QStyleOptionToolBox(QStyleOptionToolBox):
	def __init__(self, *args):
		super(QStyleOptionToolBox, self).__init__(*args)

class QStyleOptionToolButton(QStyleOptionToolButton):
	def __init__(self, *args):
		super(QStyleOptionToolButton, self).__init__(*args)

class QStyleOptionViewItem(QStyleOptionViewItem):
	def __init__(self, *args):
		super(QStyleOptionViewItem, self).__init__(*args)

class QStylePainter(QStylePainter):
	def __init__(self, *args):
		super(QStylePainter, self).__init__(*args)

class QStyledItemDelegate(QStyledItemDelegate):
	def __init__(self, *args):
		super(QStyledItemDelegate, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QSwipeGesture(QSwipeGesture):
	def __init__(self, *args):
		super(QSwipeGesture, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QSystemTrayIcon(QSystemTrayIcon):
	def __init__(self, *args):
		super(QSystemTrayIcon, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QTabBar(QTabBar):
	def __init__(self, *args):
		super(QTabBar, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QTabWidget(QTabWidget):
	def __init__(self, *args):
		super(QTabWidget, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QTableView(QTableView):
	def __init__(self, *args):
		super(QTableView, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QTableWidget(QTableWidget):
	def __init__(self, *args):
		super(QTableWidget, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QTableWidgetItem(QTableWidgetItem):
	def __init__(self, *args):
		super(QTableWidgetItem, self).__init__(*args)

class QTableWidgetSelectionRange(QTableWidgetSelectionRange):
	def __init__(self, *args):
		super(QTableWidgetSelectionRange, self).__init__(*args)

class QTapAndHoldGesture(QTapAndHoldGesture):
	def __init__(self, *args):
		super(QTapAndHoldGesture, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QTapGesture(QTapGesture):
	def __init__(self, *args):
		super(QTapGesture, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QTextBrowser(QTextBrowser):
	def __init__(self, *args):
		super(QTextBrowser, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QTextEdit(QTextEdit):
	def __init__(self, *args):
		super(QTextEdit, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QTileRules(QTileRules):
	def __init__(self, *args):
		super(QTileRules, self).__init__(*args)

class QTimeEdit(QTimeEdit):
	def __init__(self, *args):
		super(QTimeEdit, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QToolBar(QToolBar):
	def __init__(self, *args):
		super(QToolBar, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QToolBox(QToolBox):
	def __init__(self, *args):
		super(QToolBox, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QToolButton(QToolButton):
	def __init__(self, *args):
		super(QToolButton, self).__init__(*args)
		monitor_qobject_lifetime(self)

##class QToolTip(QToolTip):
##	def __init__(self, *args):
##		super(QToolTip, self).__init__(*args)

class QTreeWidget(QTreeWidget):
	def __init__(self, *args):
		super(QTreeWidget, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QTreeWidgetItem(QTreeWidgetItem):
	def __init__(self, *args):
		super(QTreeWidgetItem, self).__init__(*args)

class QTreeWidgetItemIterator(QTreeWidgetItemIterator):
	def __init__(self, *args):
		super(QTreeWidgetItemIterator, self).__init__(*args)

class QUndoCommand(QUndoCommand):
	def __init__(self, *args):
		super(QUndoCommand, self).__init__(*args)

class QUndoGroup(QUndoGroup):
	def __init__(self, *args):
		super(QUndoGroup, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QUndoStack(QUndoStack):
	def __init__(self, *args):
		super(QUndoStack, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QUndoView(QUndoView):
	def __init__(self, *args):
		super(QUndoView, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QVBoxLayout(QVBoxLayout):
	def __init__(self, *args):
		super(QVBoxLayout, self).__init__(*args)
		monitor_qobject_lifetime(self)

##class QWhatsThis(QWhatsThis):
##	def __init__(self, *args):
##		super(QWhatsThis, self).__init__(*args)

class QWidgetAction(QWidgetAction):
	def __init__(self, *args):
		super(QWidgetAction, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QWidgetItem(QWidgetItem):
	def __init__(self, *args):
		super(QWidgetItem, self).__init__(*args)

class QWizard(QWizard):
	def __init__(self, *args):
		super(QWizard, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QWizardPage(QWizardPage):
	def __init__(self, *args):
		super(QWizardPage, self).__init__(*args)
		monitor_qobject_lifetime(self)