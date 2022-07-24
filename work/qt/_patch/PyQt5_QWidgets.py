from __future__ import print_function
import traceback
import qshot
from PyQt5.QtWidgets import *
import PyQt5.QtWidgets as _QtWidgets
from qshot.qt.tank.debug import monitor_qobject_lifetime

class QWidget(_QtWidgets.QWidget):
	def __init__(self, parent=None):
		super(_QtWidgets.QWidget, self).__init__(parent)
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

class QAbstractButton(_QtWidgets.QAbstractButton):
	def __init__(self, *args):
		super(_QtWidgets.QAbstractButton, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QAbstractGraphicsShapeItem(_QtWidgets.QAbstractGraphicsShapeItem):
	def __init__(self, *args):
		super(_QtWidgets.QAbstractGraphicsShapeItem, self).__init__(*args)

class QAbstractItemDelegate(_QtWidgets.QAbstractItemDelegate):
	def __init__(self, *args):
		super(_QtWidgets.QAbstractItemDelegate, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QAbstractItemView(_QtWidgets.QAbstractItemView):
	def __init__(self, *args):
		super(_QtWidgets.QAbstractItemView, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QAbstractScrollArea(_QtWidgets.QAbstractScrollArea):
	def __init__(self, *args):
		super(_QtWidgets.QAbstractScrollArea, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QAbstractSlider(_QtWidgets.QAbstractSlider):
	def __init__(self, *args):
		super(_QtWidgets.QAbstractSlider, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QAbstractSpinBox(_QtWidgets.QAbstractSpinBox):
	def __init__(self, *args):
		super(_QtWidgets.QAbstractSpinBox, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QAction(_QtWidgets.QAction):
	def __init__(self, *args):
		super(_QtWidgets.QAction, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QActionGroup(_QtWidgets.QActionGroup):
	def __init__(self, *args):
		super(_QtWidgets.QActionGroup, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QApplication(_QtWidgets.QApplication):
	def __init__(self, *args):
		super(_QtWidgets.QApplication, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QBoxLayout(_QtWidgets.QBoxLayout):
	def __init__(self, *args):
		super(_QtWidgets.QBoxLayout, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QButtonGroup(_QtWidgets.QButtonGroup):
	def __init__(self, *args):
		super(_QtWidgets.QButtonGroup, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QCalendarWidget(_QtWidgets.QCalendarWidget):
	def __init__(self, *args):
		super(_QtWidgets.QCalendarWidget, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QCheckBox(_QtWidgets.QCheckBox):
	def __init__(self, *args):
		super(_QtWidgets.QCheckBox, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QColorDialog(_QtWidgets.QColorDialog):
	def __init__(self, *args):
		super(_QtWidgets.QColorDialog, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QColumnView(_QtWidgets.QColumnView):
	def __init__(self, *args):
		super(_QtWidgets.QColumnView, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QComboBox(_QtWidgets.QComboBox):
	def __init__(self, *args):
		super(_QtWidgets.QComboBox, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QCommandLinkButton(_QtWidgets.QCommandLinkButton):
	def __init__(self, *args):
		super(_QtWidgets.QCommandLinkButton, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QCommonStyle(_QtWidgets.QCommonStyle):
	def __init__(self, *args):
		super(_QtWidgets.QCommonStyle, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QCompleter(_QtWidgets.QCompleter):
	def __init__(self, *args):
		super(_QtWidgets.QCompleter, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QDataWidgetMapper(_QtWidgets.QDataWidgetMapper):
	def __init__(self, *args):
		super(_QtWidgets.QDataWidgetMapper, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QDateEdit(_QtWidgets.QDateEdit):
	def __init__(self, *args):
		super(_QtWidgets.QDateEdit, self).__init__(*args)
		monitor_qobject_lifetime(self)
	@classmethod
	def __instancecheck__(cls, instance):
		return isinstance(instance, _QtWidgets.QDateEdit)

class QDateTimeEdit(_QtWidgets.QDateTimeEdit):
	def __init__(self, *args):
		super(_QtWidgets.QDateTimeEdit, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QDesktopWidget(_QtWidgets.QDesktopWidget):
	def __init__(self, *args):
		super(_QtWidgets.QDesktopWidget, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QDial(_QtWidgets.QDial):
	def __init__(self, *args):
		super(_QtWidgets.QDial, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QDialog(_QtWidgets.QDialog):
	def __init__(self, *args):
		super(_QtWidgets.QDialog, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QDialogButtonBox(_QtWidgets.QDialogButtonBox):
	def __init__(self, *args):
		super(_QtWidgets.QDialogButtonBox, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QDirModel(_QtWidgets.QDirModel):
	def __init__(self, *args):
		super(_QtWidgets.QDirModel, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QDockWidget(_QtWidgets.QDockWidget):
	def __init__(self, *args):
		super(_QtWidgets.QDockWidget, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QDoubleSpinBox(_QtWidgets.QDoubleSpinBox):
	def __init__(self, *args):
		super(_QtWidgets.QDoubleSpinBox, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QErrorMessage(_QtWidgets.QErrorMessage):
	def __init__(self, *args):
		super(_QtWidgets.QErrorMessage, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QFileDialog(_QtWidgets.QFileDialog):
	def __init__(self, *args):
		super(_QtWidgets.QFileDialog, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QFileIconProvider(_QtWidgets.QFileIconProvider):
	def __init__(self, *args):
		super(_QtWidgets.QFileIconProvider, self).__init__(*args)

class QFileSystemModel(_QtWidgets.QFileSystemModel):
	def __init__(self, *args):
		super(_QtWidgets.QFileSystemModel, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QFocusFrame(_QtWidgets.QFocusFrame):
	def __init__(self, *args):
		super(_QtWidgets.QFocusFrame, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QFontComboBox(_QtWidgets.QFontComboBox):
	def __init__(self, *args):
		super(_QtWidgets.QFontComboBox, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QFontDialog(_QtWidgets.QFontDialog):
	def __init__(self, *args):
		super(_QtWidgets.QFontDialog, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QFormLayout(_QtWidgets.QFormLayout):
	def __init__(self, *args):
		super(_QtWidgets.QFormLayout, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QFrame(_QtWidgets.QFrame):
	def __init__(self, *args):
		super(_QtWidgets.QFrame, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGesture(_QtWidgets.QGesture):
	def __init__(self, *args):
		super(_QtWidgets.QGesture, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGestureEvent(_QtWidgets.QGestureEvent):
	def __init__(self, *args):
		super(_QtWidgets.QGestureEvent, self).__init__(*args)

class QGestureRecognizer(_QtWidgets.QGestureRecognizer):
	def __init__(self, *args):
		super(_QtWidgets.QGestureRecognizer, self).__init__(*args)

class QGraphicsAnchor(_QtWidgets.QGraphicsAnchor):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsAnchor, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsAnchorLayout(_QtWidgets.QGraphicsAnchorLayout):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsAnchorLayout, self).__init__(*args)

class QGraphicsBlurEffect(_QtWidgets.QGraphicsBlurEffect):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsBlurEffect, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsColorizeEffect(_QtWidgets.QGraphicsColorizeEffect):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsColorizeEffect, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsDropShadowEffect(_QtWidgets.QGraphicsDropShadowEffect):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsDropShadowEffect, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsEffect(_QtWidgets.QGraphicsEffect):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsEffect, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsEllipseItem(_QtWidgets.QGraphicsEllipseItem):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsEllipseItem, self).__init__(*args)

class QGraphicsGridLayout(_QtWidgets.QGraphicsGridLayout):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsGridLayout, self).__init__(*args)

class QGraphicsItem(_QtWidgets.QGraphicsItem):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsItem, self).__init__(*args)

class QGraphicsItemGroup(_QtWidgets.QGraphicsItemGroup):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsItemGroup, self).__init__(*args)

class QGraphicsLayout(_QtWidgets.QGraphicsLayout):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsLayout, self).__init__(*args)

class QGraphicsLayoutItem(_QtWidgets.QGraphicsLayoutItem):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsLayoutItem, self).__init__(*args)

class QGraphicsLineItem(_QtWidgets.QGraphicsLineItem):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsLineItem, self).__init__(*args)

class QGraphicsLinearLayout(_QtWidgets.QGraphicsLinearLayout):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsLinearLayout, self).__init__(*args)

class QGraphicsObject(_QtWidgets.QGraphicsObject):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsObject, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsOpacityEffect(_QtWidgets.QGraphicsOpacityEffect):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsOpacityEffect, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsPathItem(_QtWidgets.QGraphicsPathItem):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsPathItem, self).__init__(*args)

class QGraphicsPixmapItem(_QtWidgets.QGraphicsPixmapItem):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsPixmapItem, self).__init__(*args)

class QGraphicsPolygonItem(_QtWidgets.QGraphicsPolygonItem):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsPolygonItem, self).__init__(*args)

class QGraphicsProxyWidget(_QtWidgets.QGraphicsProxyWidget):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsProxyWidget, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsRectItem(_QtWidgets.QGraphicsRectItem):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsRectItem, self).__init__(*args)

class QGraphicsRotation(_QtWidgets.QGraphicsRotation):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsRotation, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsScale(_QtWidgets.QGraphicsScale):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsScale, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsScene(_QtWidgets.QGraphicsScene):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsScene, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsSceneContextMenuEvent(_QtWidgets.QGraphicsSceneContextMenuEvent):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsSceneContextMenuEvent, self).__init__(*args)

class QGraphicsSceneDragDropEvent(_QtWidgets.QGraphicsSceneDragDropEvent):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsSceneDragDropEvent, self).__init__(*args)

class QGraphicsSceneEvent(_QtWidgets.QGraphicsSceneEvent):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsSceneEvent, self).__init__(*args)

class QGraphicsSceneHelpEvent(_QtWidgets.QGraphicsSceneHelpEvent):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsSceneHelpEvent, self).__init__(*args)

class QGraphicsSceneHoverEvent(_QtWidgets.QGraphicsSceneHoverEvent):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsSceneHoverEvent, self).__init__(*args)

class QGraphicsSceneMouseEvent(_QtWidgets.QGraphicsSceneMouseEvent):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsSceneMouseEvent, self).__init__(*args)

class QGraphicsSceneMoveEvent(_QtWidgets.QGraphicsSceneMoveEvent):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsSceneMoveEvent, self).__init__(*args)

class QGraphicsSceneResizeEvent(_QtWidgets.QGraphicsSceneResizeEvent):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsSceneResizeEvent, self).__init__(*args)

class QGraphicsSceneWheelEvent(_QtWidgets.QGraphicsSceneWheelEvent):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsSceneWheelEvent, self).__init__(*args)

class QGraphicsSimpleTextItem(_QtWidgets.QGraphicsSimpleTextItem):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsSimpleTextItem, self).__init__(*args)

class QGraphicsTextItem(_QtWidgets.QGraphicsTextItem):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsTextItem, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsTransform(_QtWidgets.QGraphicsTransform):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsTransform, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsView(_QtWidgets.QGraphicsView):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsView, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGraphicsWidget(_QtWidgets.QGraphicsWidget):
	def __init__(self, *args):
		super(_QtWidgets.QGraphicsWidget, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGridLayout(_QtWidgets.QGridLayout):
	def __init__(self, *args):
		super(_QtWidgets.QGridLayout, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QGroupBox(_QtWidgets.QGroupBox):
	def __init__(self, *args):
		super(_QtWidgets.QGroupBox, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QHBoxLayout(_QtWidgets.QHBoxLayout):
	def __init__(self, *args):
		super(_QtWidgets.QHBoxLayout, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QHeaderView(_QtWidgets.QHeaderView):
	def __init__(self, *args):
		super(_QtWidgets.QHeaderView, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QInputDialog(_QtWidgets.QInputDialog):
	def __init__(self, *args):
		super(_QtWidgets.QInputDialog, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QItemDelegate(_QtWidgets.QItemDelegate):
	def __init__(self, *args):
		super(_QtWidgets.QItemDelegate, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QItemEditorCreatorBase(_QtWidgets.QItemEditorCreatorBase):
	def __init__(self, *args):
		super(_QtWidgets.QItemEditorCreatorBase, self).__init__(*args)

class QItemEditorFactory(_QtWidgets.QItemEditorFactory):
	def __init__(self, *args):
		super(_QtWidgets.QItemEditorFactory, self).__init__(*args)

class QKeyEventTransition(_QtWidgets.QKeyEventTransition):
	def __init__(self, *args):
		super(_QtWidgets.QKeyEventTransition, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QKeySequenceEdit(_QtWidgets.QKeySequenceEdit):
	def __init__(self, *args):
		super(_QtWidgets.QKeySequenceEdit, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QLCDNumber(_QtWidgets.QLCDNumber):
	def __init__(self, *args):
		super(_QtWidgets.QLCDNumber, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QLabel(_QtWidgets.QLabel):
	def __init__(self, *args):
		super(_QtWidgets.QLabel, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QLayout(_QtWidgets.QLayout):
	def __init__(self, *args):
		super(_QtWidgets.QLayout, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QLayoutItem(_QtWidgets.QLayoutItem):
	def __init__(self, *args):
		super(_QtWidgets.QLayoutItem, self).__init__(*args)

class QLineEdit(_QtWidgets.QLineEdit):
	def __init__(self, *args):
		super(_QtWidgets.QLineEdit, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QListWidget(_QtWidgets.QListWidget):
	def __init__(self, *args):
		super(_QtWidgets.QListWidget, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QListWidgetItem(_QtWidgets.QListWidgetItem):
	def __init__(self, *args):
		super(_QtWidgets.QListWidgetItem, self).__init__(*args)

class QMainWindow(_QtWidgets.QMainWindow):
	def __init__(self, *args):
		super(_QtWidgets.QMainWindow, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QMdiArea(_QtWidgets.QMdiArea):
	def __init__(self, *args):
		super(_QtWidgets.QMdiArea, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QMdiSubWindow(_QtWidgets.QMdiSubWindow):
	def __init__(self, *args):
		super(_QtWidgets.QMdiSubWindow, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QMenu(_QtWidgets.QMenu):
	def __init__(self, *args):
		super(_QtWidgets.QMenu, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QMenuBar(_QtWidgets.QMenuBar):
	def __init__(self, *args):
		super(_QtWidgets.QMenuBar, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QMessageBox(_QtWidgets.QMessageBox):
	def __init__(self, *args):
		super(_QtWidgets.QMessageBox, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QMouseEventTransition(_QtWidgets.QMouseEventTransition):
	def __init__(self, *args):
		super(_QtWidgets.QMouseEventTransition, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QOpenGLWidget(_QtWidgets.QOpenGLWidget):
	def __init__(self, *args):
		super(_QtWidgets.QOpenGLWidget, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QPanGesture(_QtWidgets.QPanGesture):
	def __init__(self, *args):
		super(_QtWidgets.QPanGesture, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QPinchGesture(_QtWidgets.QPinchGesture):
	def __init__(self, *args):
		super(_QtWidgets.QPinchGesture, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QPlainTextDocumentLayout(_QtWidgets.QPlainTextDocumentLayout):
	def __init__(self, *args):
		super(_QtWidgets.QPlainTextDocumentLayout, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QPlainTextEdit(_QtWidgets.QPlainTextEdit):
	def __init__(self, *args):
		super(_QtWidgets.QPlainTextEdit, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QProgressBar(_QtWidgets.QProgressBar):
	def __init__(self, *args):
		super(_QtWidgets.QProgressBar, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QProgressDialog(_QtWidgets.QProgressDialog):
	def __init__(self, *args):
		super(_QtWidgets.QProgressDialog, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QProxyStyle(_QtWidgets.QProxyStyle):
	def __init__(self, *args):
		super(_QtWidgets.QProxyStyle, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QPushButton(_QtWidgets.QPushButton):
	def __init__(self, *args):
		super(_QtWidgets.QPushButton, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QRadioButton(_QtWidgets.QRadioButton):
	def __init__(self, *args):
		super(_QtWidgets.QRadioButton, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QRubberBand(_QtWidgets.QRubberBand):
	def __init__(self, *args):
		super(_QtWidgets.QRubberBand, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QScrollArea(_QtWidgets.QScrollArea):
	def __init__(self, *args):
		super(_QtWidgets.QScrollArea, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QScrollBar(_QtWidgets.QScrollBar):
	def __init__(self, *args):
		super(_QtWidgets.QScrollBar, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QScroller(_QtWidgets.QScroller):
	def __init__(self, *args):
		super(_QtWidgets.QScroller, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QScrollerProperties(_QtWidgets.QScrollerProperties):
	def __init__(self, *args):
		super(_QtWidgets.QScrollerProperties, self).__init__(*args)

class QShortcut(_QtWidgets.QShortcut):
	def __init__(self, *args):
		super(_QtWidgets.QShortcut, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QSizeGrip(_QtWidgets.QSizeGrip):
	def __init__(self, *args):
		super(_QtWidgets.QSizeGrip, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QSizePolicy(_QtWidgets.QSizePolicy):
	def __init__(self, *args):
		super(_QtWidgets.QSizePolicy, self).__init__(*args)

class QSlider(_QtWidgets.QSlider):
	def __init__(self, *args):
		super(_QtWidgets.QSlider, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QSpacerItem(_QtWidgets.QSpacerItem):
	def __init__(self, *args):
		super(_QtWidgets.QSpacerItem, self).__init__(*args)

class QSpinBox(_QtWidgets.QSpinBox):
	def __init__(self, *args):
		super(_QtWidgets.QSpinBox, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QSplashScreen(_QtWidgets.QSplashScreen):
	def __init__(self, *args):
		super(_QtWidgets.QSplashScreen, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QSplitter(_QtWidgets.QSplitter):
	def __init__(self, *args):
		super(_QtWidgets.QSplitter, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QSplitterHandle(_QtWidgets.QSplitterHandle):
	def __init__(self, *args):
		super(_QtWidgets.QSplitterHandle, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QStackedLayout(_QtWidgets.QStackedLayout):
	def __init__(self, *args):
		super(_QtWidgets.QStackedLayout, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QStackedWidget(_QtWidgets.QStackedWidget):
	def __init__(self, *args):
		super(_QtWidgets.QStackedWidget, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QStatusBar(_QtWidgets.QStatusBar):
	def __init__(self, *args):
		super(_QtWidgets.QStatusBar, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QStyle(_QtWidgets.QStyle):
	def __init__(self, *args):
		super(_QtWidgets.QStyle, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QStyleFactory(_QtWidgets.QStyleFactory):
	def __init__(self, *args):
		super(_QtWidgets.QStyleFactory, self).__init__(*args)

class QStyleHintReturn(_QtWidgets.QStyleHintReturn):
	def __init__(self, *args):
		super(_QtWidgets.QStyleHintReturn, self).__init__(*args)

class QStyleHintReturnMask(_QtWidgets.QStyleHintReturnMask):
	def __init__(self, *args):
		super(_QtWidgets.QStyleHintReturnMask, self).__init__(*args)

class QStyleHintReturnVariant(_QtWidgets.QStyleHintReturnVariant):
	def __init__(self, *args):
		super(_QtWidgets.QStyleHintReturnVariant, self).__init__(*args)

class QStyleOption(_QtWidgets.QStyleOption):
	def __init__(self, *args):
		super(_QtWidgets.QStyleOption, self).__init__(*args)

class QStyleOptionButton(_QtWidgets.QStyleOptionButton):
	def __init__(self, *args):
		super(_QtWidgets.QStyleOptionButton, self).__init__(*args)

class QStyleOptionComboBox(_QtWidgets.QStyleOptionComboBox):
	def __init__(self, *args):
		super(_QtWidgets.QStyleOptionComboBox, self).__init__(*args)

class QStyleOptionComplex(_QtWidgets.QStyleOptionComplex):
	def __init__(self, *args):
		super(_QtWidgets.QStyleOptionComplex, self).__init__(*args)

class QStyleOptionDockWidget(_QtWidgets.QStyleOptionDockWidget):
	def __init__(self, *args):
		super(_QtWidgets.QStyleOptionDockWidget, self).__init__(*args)

class QStyleOptionFocusRect(_QtWidgets.QStyleOptionFocusRect):
	def __init__(self, *args):
		super(_QtWidgets.QStyleOptionFocusRect, self).__init__(*args)

class QStyleOptionFrame(_QtWidgets.QStyleOptionFrame):
	def __init__(self, *args):
		super(_QtWidgets.QStyleOptionFrame, self).__init__(*args)

class QStyleOptionGraphicsItem(_QtWidgets.QStyleOptionGraphicsItem):
	def __init__(self, *args):
		super(_QtWidgets.QStyleOptionGraphicsItem, self).__init__(*args)

class QStyleOptionGroupBox(_QtWidgets.QStyleOptionGroupBox):
	def __init__(self, *args):
		super(_QtWidgets.QStyleOptionGroupBox, self).__init__(*args)

class QStyleOptionHeader(_QtWidgets.QStyleOptionHeader):
	def __init__(self, *args):
		super(_QtWidgets.QStyleOptionHeader, self).__init__(*args)

class QStyleOptionMenuItem(_QtWidgets.QStyleOptionMenuItem):
	def __init__(self, *args):
		super(_QtWidgets.QStyleOptionMenuItem, self).__init__(*args)

class QStyleOptionProgressBar(_QtWidgets.QStyleOptionProgressBar):
	def __init__(self, *args):
		super(_QtWidgets.QStyleOptionProgressBar, self).__init__(*args)

class QStyleOptionRubberBand(_QtWidgets.QStyleOptionRubberBand):
	def __init__(self, *args):
		super(_QtWidgets.QStyleOptionRubberBand, self).__init__(*args)

class QStyleOptionSizeGrip(_QtWidgets.QStyleOptionSizeGrip):
	def __init__(self, *args):
		super(_QtWidgets.QStyleOptionSizeGrip, self).__init__(*args)

class QStyleOptionSlider(_QtWidgets.QStyleOptionSlider):
	def __init__(self, *args):
		super(_QtWidgets.QStyleOptionSlider, self).__init__(*args)

class QStyleOptionSpinBox(_QtWidgets.QStyleOptionSpinBox):
	def __init__(self, *args):
		super(_QtWidgets.QStyleOptionSpinBox, self).__init__(*args)

class QStyleOptionTab(_QtWidgets.QStyleOptionTab):
	def __init__(self, *args):
		super(_QtWidgets.QStyleOptionTab, self).__init__(*args)

class QStyleOptionTabBarBase(_QtWidgets.QStyleOptionTabBarBase):
	def __init__(self, *args):
		super(_QtWidgets.QStyleOptionTabBarBase, self).__init__(*args)

class QStyleOptionTabWidgetFrame(_QtWidgets.QStyleOptionTabWidgetFrame):
	def __init__(self, *args):
		super(_QtWidgets.QStyleOptionTabWidgetFrame, self).__init__(*args)

class QStyleOptionTitleBar(_QtWidgets.QStyleOptionTitleBar):
	def __init__(self, *args):
		super(_QtWidgets.QStyleOptionTitleBar, self).__init__(*args)

class QStyleOptionToolBar(_QtWidgets.QStyleOptionToolBar):
	def __init__(self, *args):
		super(_QtWidgets.QStyleOptionToolBar, self).__init__(*args)

class QStyleOptionToolBox(_QtWidgets.QStyleOptionToolBox):
	def __init__(self, *args):
		super(_QtWidgets.QStyleOptionToolBox, self).__init__(*args)

class QStyleOptionToolButton(_QtWidgets.QStyleOptionToolButton):
	def __init__(self, *args):
		super(_QtWidgets.QStyleOptionToolButton, self).__init__(*args)

class QStyleOptionViewItem(_QtWidgets.QStyleOptionViewItem):
	def __init__(self, *args):
		super(_QtWidgets.QStyleOptionViewItem, self).__init__(*args)

class QStylePainter(_QtWidgets.QStylePainter):
	def __init__(self, *args):
		super(_QtWidgets.QStylePainter, self).__init__(*args)

class QStyledItemDelegate(_QtWidgets.QStyledItemDelegate):
	def __init__(self, *args):
		super(_QtWidgets.QStyledItemDelegate, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QSwipeGesture(_QtWidgets.QSwipeGesture):
	def __init__(self, *args):
		super(_QtWidgets.QSwipeGesture, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QSystemTrayIcon(_QtWidgets.QSystemTrayIcon):
	def __init__(self, *args):
		super(_QtWidgets.QSystemTrayIcon, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QTabBar(_QtWidgets.QTabBar):
	def __init__(self, *args):
		super(_QtWidgets.QTabBar, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QTabWidget(_QtWidgets.QTabWidget):
	def __init__(self, *args):
		super(_QtWidgets.QTabWidget, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QTableView(_QtWidgets.QTableView):
	def __init__(self, *args):
		super(_QtWidgets.QTableView, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QTableWidget(_QtWidgets.QTableWidget):
	def __init__(self, *args):
		super(_QtWidgets.QTableWidget, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QTableWidgetItem(_QtWidgets.QTableWidgetItem):
	def __init__(self, *args):
		super(_QtWidgets.QTableWidgetItem, self).__init__(*args)

class QTableWidgetSelectionRange(_QtWidgets.QTableWidgetSelectionRange):
	def __init__(self, *args):
		super(_QtWidgets.QTableWidgetSelectionRange, self).__init__(*args)

class QTapAndHoldGesture(_QtWidgets.QTapAndHoldGesture):
	def __init__(self, *args):
		super(_QtWidgets.QTapAndHoldGesture, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QTapGesture(_QtWidgets.QTapGesture):
	def __init__(self, *args):
		super(_QtWidgets.QTapGesture, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QTextBrowser(_QtWidgets.QTextBrowser):
	def __init__(self, *args):
		super(_QtWidgets.QTextBrowser, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QTextEdit(_QtWidgets.QTextEdit):
	def __init__(self, *args):
		super(_QtWidgets.QTextEdit, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QTimeEdit(_QtWidgets.QTimeEdit):
	def __init__(self, *args):
		super(_QtWidgets.QTimeEdit, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QToolBar(_QtWidgets.QToolBar):
	def __init__(self, *args):
		super(_QtWidgets.QToolBar, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QToolBox(_QtWidgets.QToolBox):
	def __init__(self, *args):
		super(_QtWidgets.QToolBox, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QToolButton(_QtWidgets.QToolButton):
	def __init__(self, *args):
		super(_QtWidgets.QToolButton, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QToolTip(_QtWidgets.QToolTip):
	def __init__(self, *args):
		super(_QtWidgets.QToolTip, self).__init__(*args)

class QTreeWidget(_QtWidgets.QTreeWidget):
	def __init__(self, *args):
		super(_QtWidgets.QTreeWidget, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QTreeWidgetItem(_QtWidgets.QTreeWidgetItem):
	def __init__(self, *args):
		super(_QtWidgets.QTreeWidgetItem, self).__init__(*args)

class QTreeWidgetItemIterator(_QtWidgets.QTreeWidgetItemIterator):
	def __init__(self, *args):
		super(_QtWidgets.QTreeWidgetItemIterator, self).__init__(*args)

class QUndoCommand(_QtWidgets.QUndoCommand):
	def __init__(self, *args):
		super(_QtWidgets.QUndoCommand, self).__init__(*args)

class QUndoGroup(_QtWidgets.QUndoGroup):
	def __init__(self, *args):
		super(_QtWidgets.QUndoGroup, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QUndoStack(_QtWidgets.QUndoStack):
	def __init__(self, *args):
		super(_QtWidgets.QUndoStack, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QUndoView(_QtWidgets.QUndoView):
	def __init__(self, *args):
		super(_QtWidgets.QUndoView, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QVBoxLayout(_QtWidgets.QVBoxLayout):
	def __init__(self, *args):
		super(_QtWidgets.QVBoxLayout, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QWhatsThis(_QtWidgets.QWhatsThis):
	def __init__(self, *args):
		super(_QtWidgets.QWhatsThis, self).__init__(*args)

class QWidgetAction(_QtWidgets.QWidgetAction):
	def __init__(self, *args):
		super(_QtWidgets.QWidgetAction, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QWidgetItem(_QtWidgets.QWidgetItem):
	def __init__(self, *args):
		super(_QtWidgets.QWidgetItem, self).__init__(*args)

class QWizard(_QtWidgets.QWizard):
	def __init__(self, *args):
		super(_QtWidgets.QWizard, self).__init__(*args)
		monitor_qobject_lifetime(self)

class QWizardPage(_QtWidgets.QWizardPage):
	def __init__(self, *args):
		super(_QtWidgets.QWizardPage, self).__init__(*args)
		monitor_qobject_lifetime(self)