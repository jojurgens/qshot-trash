# pyright: reportGeneralTypeIssues=false

import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot.qsix import basestring
q = QtGui
DRAW_OBJECTNAME = False
NO_FOCUS = True

class _Base(object):
	def __init__(self,
	             objectName = '',
	             minimumWidth = None,
	             minimumHeight = None,
	             maximumWidth = None,
	             maximumHeight = None,
	             fixedSize = None,
	             focusPolicy = None,

	             styleSheet = '',
	             tip = '',
	             toolTip = '',
	             statusTip = '',
	             whatsThis = '',
	             noFocus = NO_FOCUS,
	             enabled = None,
	             disabled = None,
	             visible = True,

	             parentLayout = None,
	             APPX = None,
	             debugColor = 'green',
	             **kwargs):
		if APPX:
			qshot.RAISE_HELL('qtwidgets app')

		kwargs.update(locals())
		del(kwargs['self'], kwargs['kwargs'])
		self = self # type: QtGui.QWidget # type hinting helper

		self.set(self.setObjectName, objectName)
		self.set(self.setMinimumWidth, minimumWidth)
		self.set(self.setMinimumHeight, minimumHeight)
		self.set(self.setMaximumWidth, maximumWidth)
		self.set(self.setMaximumHeight, maximumHeight)
		self.set(self.setEnabled, enabled)
		self.set(self.setDisabled, disabled)
		self.set(self.setToolTip, toolTip or kwargs.get('tooltip',''))
		self.set(self.setStatusTip, statusTip)
		self.set(self.setVisible, visible)
		if tip:
			self.setToolTip(tip)
			self.setStatusTip(tip)

		if styleSheet:
			self.setStyleSheet(styleSheet)

		if noFocus and focusPolicy is None and hasattr(self, 'setFocusPolicy'):
			self.setFocusPolicy(Qt.NoFocus)

		if parentLayout is not None:
			parentLayout.addWidget(self)

		for key, function in (['text', 'setText'], ['value', 'setValue'],
		                      ['icon', 'setIcon']):
			if kwargs.get(key) is not None:
				getattr(self, function)(kwargs[key])

		if fixedSize:
			self.setFixedSize(*fixedSize)

		if DRAW_OBJECTNAME:
			self.setMouseTracking(True)
			self._debugColor = debugColor
			self._mouseOver = False

	def set(self, func, value):
		if value is not None:
			func(value)

	if DRAW_OBJECTNAME:
		def enterEvent(self, event):
			q.QWidget.enterEvent(self, event)
			self._mouseOver = True
			self.repaint()
			print('enterEvent')

		def leaveEvent(self, event):
			q.QWidget.enterEvent(self, event)
			self._mouseOver = False
			self.repaint()
			print('leaveEvent')

		def paintEvent(self, event):
			self.__class__.paintEvent(self, event)
			if self._mouseOver:
				r = self.rect()
				x,y,w,h = r.x(),r.y(),r.width(),r.height()
				painter = q.QPainter(self)

				color = q.QColor(self._debugColor)
				pen = q.QPen(q.QColor('red'))
				painter.setPen(pen)
				painter.fillRect(r, color)
				painter.drawRect(x,y,w-1,h-1)

				text = self.objectName() or self.__class__.__name__
				fontColor = q.QColor(1,222,22)
				painter.setPen(fontColor.toRgb())
				painter.drawText(x+5, y+5,
					             w, 20, Qt.AlignLeft | Qt.AlignTop,
					             text)




class CheckBox(q.QCheckBox, _Base):
	def __init__(self, parent = None,
	             text = '',
	             checked = False,
	             clicked = None,

	             # QAbstractButton/QCheckbox
	             icon = None,
	             iconSize = None,
	             tristate = None,

	             # standard arguments
	             objectName='', minimumWidth=None, minimumHeight=None,
	             maximumWidth=None, maximumHeight=None, fixedSize=None,
	             focusPolicy=None, styleSheet='', tip='', toolTip='',
	             statusTip='', whatsThis='', enabled=None, disabled=None, visible=True,
	             noFocus=NO_FOCUS, parentLayout=None, APPX=None):
		q.QCheckBox.__init__(self, parent)
		args = locals().copy();del(args['self'])
		_Base.__init__(self, **args)

	def setValue(self, value, blockSignals=True):
		if blockSignals:
			self.blockSignals(True)
		self.setChecked(value)
		self.blockSignals(False)

	def getValue(self, value):
		return self.isChecked()




class RadioButton(q.QRadioButton, _Base):
	def __init__(self, parent = None,
	             text = '',
	             checked = False,
	             clicked = None,
	             icon = None,
	             iconSize = None,
	             radioCollection = None,
	             objectName='', minimumWidth=None, minimumHeight=None,
	             maximumWidth=None, maximumHeight=None, fixedSize=None,
	             focusPolicy=None, styleSheet='', tip='', toolTip='',
	             statusTip='', whatsThis='', enabled=None, disabled=None, visible=True,
	             noFocus=NO_FOCUS, parentLayout=None, APPX=None):
		q.QRadioButton.__init__(self, parent)
		args = locals().copy();del(args['self'])
		_Base.__init__(self, **args)

	def setValue(self, value, blockSignals=True):
		if blockSignals:
			self.blockSignals(True)
		self.setChecked(value)
		self.blockSignals(False)

	def getValue(self, value):
		return self.isChecked()



class SpinBox(q.QSpinBox, _Base):
	def __init__(self, parent = None,
	             value = None,
	             minimum = None,
	             maximum = None,
	             suffix = '',
	             onChanged = None,
	             objectName='', minimumWidth=None, minimumHeight=None,
	             maximumWidth=None, maximumHeight=None, fixedSize=None,
	             focusPolicy=None, styleSheet='', tip='', toolTip='',
	             statusTip='', whatsThis='', enabled=None, disabled=None, visible=True,
	             noFocus=NO_FOCUS, parentLayout=None, APPX=None, **kwargs):
		q.QSpinBox.__init__(self, parent)

		kwargs.update(locals())
		del(kwargs['self'], kwargs['kwargs'])
		_Base.__init__(self, **kwargs)

		if kwargs['maximum'] is not None and kwargs['maximum'] < kwargs['value'] \
		   or kwargs['maximum'] is None and kwargs['value']>99:
			kwargs['maximum'] = kwargs['value']

		if kwargs['minimum'] is not None and kwargs['minimum'] > kwargs['value']\
		   or kwargs['minimum'] is None and kwargs['value'] < 0:
			kwargs['minimum'] = kwargs['value']

		self.set(self.setMinimum, kwargs['minimum'])
		self.set(self.setMaximum, kwargs['maximum'])
		self.set(self.setSuffix, kwargs['suffix'])

		if kwargs.get('onChanged'):
			self.valueChanged.connect(kwargs['onChanged'])


class LineEdit(q.QLineEdit, _Base):
	def __init__(self, parent = None,
	             value = '',
	             readOnly = False,

	             objectName = '',
	             minimumWidth = None,
	             minimumHeight = None,
	             maximumWidth = None,
	             maximumHeight = None,
	             styleSheet = '',
	             tip = None,
	             toolTip = None,
	             statusTip = None,
	             enabled = None,
	             disabled = None,
	             visible = True,
	             #onChanged = None,
	             parentLayout = None,
	             debugColor = 'green'):
		q.QLineEdit.__init__(self, parent)
		args = locals().copy();del(args['self'])
		_Base.__init__(self, **args)

		self.set(self.setReadOnly, readOnly)

	def setValue(self, value, blockSignals=False):
		self.setText(value)


class DateEdit(q.QDateEdit, _Base):
	def __init__(self, parent = None,
	             objectName = '',
	             value = None,
	             calendarPopup = False,
	             clearable = False,
	             **kwargs):
		q.QDateEdit.__init__(self, parent)
		kwargs.update(locals().copy())
		del(kwargs['self'], kwargs['kwargs'])
		_Base.__init__(self, **kwargs)

		self._clearable = clearable
		self.active = None
		self.setDisplayFormat('MMM d') # http://doc.qt.io/qt-4.8/qdate.html#toString

		self.setCalendarPopup(calendarPopup)

		if clearable:
			self.active = False
			class LineEdit(q.QLineEdit):
				def paintEvent(self, event):
					if self.parent().active:
						super(LineEdit, self).paintEvent(event)
					else:
						event.ignore()
			self.setLineEdit(LineEdit(self))
			self.dateChanged.connect(self._dateChanged)

	def setValue(self, value, blockSignals=False):
		#QtCore.QDate.currentDate()
		block = self.blockSignals(blockSignals)
		self.setDate(value)
		block = self.blockSignals(False)

	def getValue(self):
		if self.active is False:
			return None
		else:
			return self.date()

	def clear(self):
		self.active = False

	def _dateChanged(self, date):
		if self._clearable:
			self.active = True
			self.lineEdit().repaint()


class ComboBox(q.QComboBox, _Base):
	def __init__(self, parent,
                 objectName = '',
                 minimumWidth = None,
                 minimumHeight = None,
                 maximumWidth = None,
                 maximumHeight = None,
                 fixedSize = None,
                 styleSheet = '',
                 tip = None,
                 toolTip = None,
                 statusTip = None,
                 enabled = None,
                 disabled = None,
                 visible = True,
                 noFocus = True,
                 #onChanged = None,
                 parentLayout = None,
                 blue = False,
                 debugColor = 'orange'):
		q.QComboBox.__init__(self, parent)
		args = locals().copy();del(args['self'],args['blue'])
		_Base.__init__(self, **args)


class PushButton(q.QPushButton, _Base):
	def __init__(self, parent,
	             text = '',
	             icon = None,
	             flat = False,
	             clicked = None,
	             checkable = False,
	             checked = False,
	             APPX = None,
	             objectName = '',
	             minimumWidth = None,
	             minimumHeight = None,
	             maximumWidth = None,
	             maximumHeight = None,
	             fixedSize = None,
	             styleSheet = '',
	             tip = None,
	             toolTip = None,
	             statusTip = None,
	             enabled = None,
	             disabled = None,
	             visible = True,
	             noFocus = True,
	             #onChanged = None,
	             parentLayout = None,
	             blue = False,
	             debugColor = 'orange',
	             namedStyleSheet=''):
		q.QPushButton.__init__(self, parent)
		args = locals().copy();del(args['self'],args['blue'])
		_Base.__init__(self, **args)

		self.setCheckable(checkable)
		self.setChecked(False)
		self.setFlat(flat)
		if clicked:
			self.clicked[bool].connect(clicked)

		if namedStyleSheet:
			if blue or styleSheet:
				raise qshot.exc.ArgumentError('blue or styleSheet')
			if APPX:
				APPX.gui.set_widget_stylesheet(namedStyleSheet, self)
			else:
				import qshot.qt.style as qtstyle
				self.setStyleSheet(qtstyle.STYLESHEET.BUTTON_CSS[namedStyleSheet])
		elif blue and not styleSheet:
			import qshot.qt.style as qtstyle
			self.setStyleSheet(qtstyle.STYLESHEET.BUTTON_CSS['blue'])



class FlatHoverButt2(PushButton):
	def __init__(self, *args, **kwargs):
		kwargs['flat'] = True
		kwargs['debugColor'] = 'lightGreen'
		super(FlatHoverButt2, self).__init__(*args, **kwargs)
		self.setMouseTracking(True)
		self.setFocusPolicy(Qt.NoFocus)

	def enterEvent(self, e):
		super(FlatHoverButt2, self).enterEvent(e)
		#self.setFlat(False)
		self.setStyleSheet('background-color: rgb(70,70,70); color: silver;')

	def leaveEvent(self, e):
		super(FlatHoverButt2, self).leaveEvent(e)
		self.setStyleSheet('')
		#self.setFlat(False)



class _QWidget_QLayout_base(object):
	def __init__(self, parent,
	             objectName = '',
	             parentLayout = None,
	             margin = 0,
	             spacing = 0):
		super(_QWidget_QLayout_base, self).__init__(parent)
		if isinstance(parentLayout, basestring):
			raise TypeError('parentLayout - expected Qt layout; got string')
		if objectName and not isinstance(objectName, basestring):
			raise TypeError('objectName')
		if not isinstance(margin, (type(None), int)):
			raise TypeError('margin')
		if not isinstance(spacing, (type(None), int)):
			raise TypeError('spacing')

		self.DICT = self.__dict__
		self._parent = parent
		if isinstance(self, QtGui.QWidget):
			self._parentLayout = parentLayout
			if parentLayout is not None:
				parentLayout.addWidget(self)

		if not objectName:
			objectName # breakpoint
		self.setObjectName(objectName)

		if hasattr(self, 'setMargin') and isinstance(margin, int):
			self.setContentsMargins(margin, margin, margin, margin)
		elif hasattr(self, 'setMargin') and isinstance(margin, (list, tuple)):
			self.setContentsMargins(*margin)

		if hasattr(self, 'setSpacing') and isinstance(spacing, int):
			self.setSpacing(spacing)


class qHBoxLayout(_QWidget_QLayout_base, QtGui.QHBoxLayout):
	pass

class qVBoxLayout(_QWidget_QLayout_base, QtGui.QVBoxLayout):
	pass


class qWidget(_QWidget_QLayout_base, QtGui.QWidget):
	def __init__(self, parent,
	             objectName = '',
	             parentLayout = None,
	             margin = 0,
	             spacing = 0,
	             direction = ''):
		super(qWidget, self).__init__(parent, objectName, parentLayout, margin, spacing)

		layout = None
		if direction in ('vertical', Qt.Vertical):
			name = objectName+'_HBoxLayout' if objectName else 	''
			layout = qVBoxLayout(self, objectName+'/VBoxLayout', parentLayout, margin, spacing)
		elif direction in ('horizontal', Qt.Horizontal):
			name = objectName+'_HBoxLayout' if objectName else 	''
			layout = qHBoxLayout(self, objectName+'/VBoxLayout', parentLayout, margin, spacing)
		elif direction:
			raise qshot.exc.ArgumentError("direction")

		if layout:
			self.setLayout(layout)

	def spacer(self, layout, width, height):
		spacerItem = QtGui.QSpacerItem(width, height, QtGui.QSizePolicy.Fixed,
	                                   QtGui.QSizePolicy.Minimum)
		layout.addItem(spacerItem)
		return spacerItem

"""
class Label(_Base, QtGui.QLabel):
	# args can be text, parent- or just parent
	def __init__(self, parent,
	             thirdArgCantBeStringHack = None,
	             objectName = '',
	             value = None,
	             minimumWidth = None,
	             minimumHeight = None,
	             maximumWidth = None,
	             maximumHeight = None,
	             fixedSize = None,
	             focusPolicy = Qt.NoFocus,
	             styleSheet = '',
	             tip = None,
	             toolTip = None,
	             statusTip = None,
	             noFocus = False,
	             enabled = None,
	             disabled = None,
	             visible = True,
	             onChanged = None,
	             parentLayout = None,
	             APP = None,
	             debugColor = 'yellow',
	             **kwargs):
		if thirdArgCantBeStringHack is not None:
			raise qshot.exc.ArgumentError('thirdArgCantBeStringHack')
		QtGui.QLabel.__init__(self, parent)
		if value and kwargs.get('text'):
			raise qshot.exc.ArgumentError('Cannot pass both text and value')
		elif not value:
			value = kwargs.get('text')

		kwargs = locals().copy()
		kwargs.update(kwargs.pop('kwargs'))
		del(kwargs['self'])
		_Base.__init__(self, **kwargs)

	def setValue(self, text):
		self.setText(text)
##		if len(args)==2:
##			assert isinstance(args[0], basestring)
##			assert isinstance(args[1], QtGui.QWidget)
##			parent, text = args
##		elif len(args) == 1:
##			text = args[0]
##			super(Label, self).__init__(args[0], **kwargs)
##			self.setText(text)
##			if isinstance(args[0], basestring):
##				super(Label, self).__init__(
##		super(EllideLabel, self).__init__(parent, **kwargs)
##		self._text = ''
"""


class Label(_Base, QtGui.QLabel):
	# args can be text, parent - or just parent
	def __init__(self, *args, **kwargs):
		args = list(args)
		if isinstance(args[0], basestring):
			kwargs['text'] = args.pop(0)
		if args:
			QtGui.QLabel.__init__(self, args.pop(0))
		else:
			QtGui.QLabel.__init__(self, None)
		_Base.__init__(self, *args, **kwargs)
##		if len(args)==2:
##			assert isinstance(args[0], basestring)
##			assert isinstance(args[1], QtGui.QWidget)
##			parent, text = args
##		elif len(args) == 1:
##			text = args[0]
##			super(Label, self).__init__(args[0], **kwargs)
##			self.setText(text)
##			if isinstance(args[0], basestring):
##				super(Label, self).__init__(
##		super(EllideLabel, self).__init__(parent, **kwargs)
##		self._text = ''
	def setValue(self, text):
		self.setText(text)


class EllideLabel(Label):
	"""http://stackoverflow.com/a/11764662/378409"""
	def __init__(self, *args, **kwargs):
		super(EllideLabel, self).__init__(*args, **kwargs)
		self._text = self.text()

	def setText(self, text):
		self._text = text
		self.repaint()

	def paintEvent( self, event ):
		painter = QtGui.QPainter(self)

		metrics = QtGui.QFontMetrics(self.font())
		elided  = metrics.elidedText(self._text, Qt.ElideRight, self.width())

		painter.drawText(self.rect(), self.alignment(), elided)


if __name__=='__main__':
	qapp = q.QApplication([])
	w = QtGui.QWidget()
##	lab1 = EllideLabel(w)
##	lab1.show()
	lab2 = QtGui.QLabel('xsdksjdkjskdjskdjksjd', w)
	lab2.show()
	lab3 = EllideLabel('xsdksjdk djskdjksjdx sdksjdkjskdjskdjksj ojkjikjk jk jk jkjjjjkjkj asduiohwx xsdksjdk djskdjksjdx sdksjdkjskdjskdjksj ojkjikjk jk jk jkjjjjkjkj asduiohwx')
	lab3.show()
##	def callback():
##		print 'CLICKED'
##	b = FlatHoverButt2(None, text='Hello, shitbrain', flat=True,
##	                   styleSheet='color:blue', objectName='balle',
##	                   clicked=callback)
##	#fb = FlatHoverButt(None, 'fittekule')
##
##	#b.show()
####	w1 = DateEdit(objectName='dada', clearable=True, calendarPopup=True)
####	w1.setValue(QtCore.QDate.currentDate(), True)
####	def onChanged(x):
####		print x
####	w1.dateChanged.connect(onChanged)
####	w1.show()
######	w2 = SpinBox(value=10101)
######	w2.show()
######	w3 = LineEdit(value='abcdefg')
######	w3.show()
	qapp.exec_()
