from qshot.qt import QtGui, QtCore, Qt

class _Base(object):
	def __init__(self,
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
	             enabled = None,
	             disabled = None,
	             visible = True,
	             onChanged = None,
	             parentLayout = None,
	             **kwargs):

		self.set(self.setObjectName, objectName)
		self.set(self.setMinimumWidth, minimumWidth)
		self.set(self.setMinimumHeight, minimumHeight)
		self.set(self.setMaximumWidth, maximumWidth)
		self.set(self.setMaximumHeight, maximumHeight)
		self.set(self.setEnabled, enabled)
		self.set(self.setDisabled, disabled)
		self.set(self.setToolTip, toolTip)
		self.set(self.setStatusTip, statusTip)
		self.set(self.setVisible, visible)
		if tip:
			self.setToolTip(tip)
			self.setStatusTip(tip)

		if styleSheet:
			self.setStyleSheet(styleSheet)

##		if noFocus 'and hasattr(self, 'setFocusPolicy'):
##			self.se'tFocusPolicy(Qt.NoFocus)

		if parentLayout is not None:
			parentLayout.addWidget(self)

		if value is not None:
			self.setValue(value)

		for key, function in (['text', 'setText'], ['value', 'setValue'],
		                      ['icon', 'setIcon']):
			if kwargs.get(key) is not None:
				getattr(self, function)(kwargs[key])

		if fixedSize:
			self.setFixedSize(*fixedSize)

	def set(self, func, value):
		if value is not None:
			func(value)

##	def _setup(self, **args):
##		pass


class FuckWidget(QtGui.QWidget, _Base):
	def __init__(self,
	             parent=None,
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
	             debugTextOffsetX = 5,
	             debugTextOffsetY = 5,
	             debugColor = 'gray',
	             **swallow):
		if parent:
			QtGui.QWidget.__init__(self, parent)
		else:
			QtGui.QWidget.__init__(self)
		args = locals().copy()
		del(args['self'])
		_Base.__init__(self, **args)
		self.setMouseTracking(True)
		self._debugTextOffsetX = debugTextOffsetX
		self._debugTextOffsetY = debugTextOffsetY
		self._debugColor = debugColor
		self._mouseOver = False

##	def enterEvent(self, event):
##		QtGui.QWidget.enterEvent(self, event)
##		self._mouseOver = True
##
##	def leaveEvent(self, event):
##		QtGui.QWidget.enterEvent(self, event)
##		self._mouseOver = False
##		self.repaint()
##
##	def paintEvent(self, event):
##		QtGui.QWidget.paintEvent(self, event)
##		r = self.rect()
##		x,y,w,h = r.x(),r.y(),r.width(),r.height()
##		painter = QtGui.QPainter(self)
##		if self._mouseOver:
##			fontColor = QtGui.QColor(222,222,0)
##			painter.setPen(fontColor.toRgb())
##			painter.drawText(x+self._debugTextOffsetX,
##				             y+self._debugTextOffsetY,
##			                 w, 20, Qt.AlignLeft | Qt.AlignTop,
##				             str('x:'+self.objectName()))
##
##			color = QtGui.QColor(self._debugColor)
##			pen = QtGui.QPen(QtGui.QColor(color))
##			painter.setPen(pen)
##			painter.drawRect(x-1,y-1,w-1,h-1)
##			painter.fillRect(r, color)


class SpinBox(QtGui.QSpinBox, _Base):
	def __init__(self, parent = None,
	             value = None,
	             minimum = None,
	             maximum = None,
	             suffix = '',

	             # standard arguments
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
	             onChanged = None,
	             parentLayout = None):
		QtGui.QSpinBox.__init__(self, parent)
		args = locals().copy()
		del(args['self'])
		_Base.__init__(self, **args)
		self._setup(**args)

	def _setup(self, **args):

		if args['maximum'] is not None and args['maximum'] < args['value'] \
		   or args['maximum'] is None and args['value']>99:
			args['maximum'] = args['value']

		if args['minimum'] is not None and args['minimum'] > args['value']\
		   or args['minimum'] is None and args['value'] < 0:
			args['minimum'] = args['value']

		self.set(self.setMinimum, args['minimum'])
		self.set(self.setMaximum, args['maximum'])
		self.set(self.setSuffix, args['suffix'])

		if args['onChanged']:
			self.valueChanged.connect(args['onChanged'])


class LineEdit(QtGui.QLineEdit, _Base):
	def __init__(self, parent = None,

	             readOnly = False,

	             # standard arguments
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
	             onChanged = None,
	             parentLayout = None):
		QtGui.QLineEdit.__init__(self, parent)
		args = locals().copy()
		del(args['self'])
		_Base.__init__(self, **args)

		self.set(self.setReadOnly, readOnly)

	def setValue(self, value, blockSignals=False):
		self.setText(value)


class PushButton(QtGui.QPushButton, _Base):
	def __init__(self, parent,
	             text = '',
	             icon = None,
	             flat = False,
	             clicked = None,
	             checkable = False,
	             checked = False,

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
	             debugColor = 'green'):
		QtGui.QPushButton.__init__(self, parent)
		args = locals().copy();del(args['self'])
		_Base.__init__(self, **args)

		self.setCheckable(checkable)
		self.setChecked(False)
		self.setFlat(flat)
		if clicked:
			self.clicked[bool].connect(clicked)

##class PushButtton(QtGui.QPushButton, _Base):
##	def __init__(self, parent=None, label=None,
##	             minimumWidth=None, minimumHeight=None,
##	             maximumWidth=None, maximumHeight=None,
##	             tip=None, toolTip=None, statusTip=None,
##	             enabled=None, disabled=None,
##	             onClicked=None, parentLayout=None,
##	             flat=False):

if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = SpinBox(value=10101)
	widget.show()
	app.exec_()
