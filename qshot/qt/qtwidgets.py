from qshot.qt import QtGui, QtCore, Qt
DRAW_OBJECTNAME = False
q = QtGui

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
	             noFocus = False,
	             enabled = None,
	             disabled = None,
	             visible = True,
	             onChanged = None,
	             parentLayout = None,
	             APP = None,
	             debugColor = 'green',
	             **kwargs):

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

		if noFocus and hasattr(self, 'setFocusPolicy'):
			self.setFocusPolicy(Qt.NoFocus)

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

		if APP:
##			print 'ADD APP WIDGET', self, self.objectName()
			APP.THINGS[objectName] = self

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
			print 'enterEvent'

		def leaveEvent(self, event):
			q.QWidget.enterEvent(self, event)
			self._mouseOver = False
			self.repaint()
			print 'leaveEvent'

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


class SpinBox(q.QSpinBox, _Base):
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
		q.QSpinBox.__init__(self, parent)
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


class LineEdit(q.QLineEdit, _Base):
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
		q.QLineEdit.__init__(self, parent)
		args = locals().copy()
		del(args['self'])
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


class PushButton(q.QPushButton, _Base):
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
	             debugColor = 'green',
	             APP = None):
		q.QPushButton.__init__(self, parent)
		args = locals().copy();del(args['self'])
		_Base.__init__(self, **args)

		self.setCheckable(checkable)
		self.setChecked(False)
		self.setFlat(flat)
		if clicked:
			self.clicked[bool].connect(clicked)


class FlatHoverButt2(PushButton):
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
	             debugColor = 'green',
	             APP = None):
		kwargs = locals().copy();del(kwargs['self'])
		kwargs['flat'] = True
		kwargs['debugColor'] = 'lightGreen'
		super(FlatHoverButt2, self).__init__(**kwargs)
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


##	def __init__(self, parent=None, label=None,
##	             minimumWidth=None, minimumHeight=None,
##	             maximumWidth=None, maximumHeight=None,
##	             tip=None, toolTip=None, statusTip=None,
##	             enabled=None, disabled=None,
##	             onClicked=None, parentLayout=None,
##	             flat=False):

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
			raise qshot.ArgumentError('thirdArgCantBeStringHack')
		QtGui.QLabel.__init__(self, parent)
		if value and kwargs.get('text'):
			raise qshot.ArgumentError('Cannot pass both text and value')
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


class EllideLabel(Label):
	"""http://stackoverflow.com/a/11764662/378409"""
	def __init__(self, *args, **kwargs):
		self._text = args[0] if isinstance(args[0],basestring) else ''
		super(EllideLabel, self).__init__(*args, **kwargs)

	def setText(self, text):
		self._text = text
		self.repaint()

	def paintEvent( self, event ):
		painter = QtGui.QPainter(self)

		metrics = QtGui.QFontMetrics(self.font())
		elided  = metrics.elidedText(self._text, Qt.ElideRight, self.width())

		painter.drawText(self.rect(), self.alignment(), elided)

if __name__=='__main__':
	app = q.QApplication([])
	widget = SpinBox(value=10101)
	widget.show()
	app.exec_()
