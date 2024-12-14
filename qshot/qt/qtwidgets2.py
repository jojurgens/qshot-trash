
"""
Build Qt widgets in a declarative style.

Supports contexts with auto parenting for layouts (as long as widgets created
inside the ``with *BoxLayout`` context are derrived from widgets in this
module). ::

The following... ::

    with VBoxLayout():
        PushButton('a1')
        with HBoxLayout):
            PushButton('b1')
            PushButton('b2')
        PushButton('a2')
        QtGui.QPushButton('a3')

Will build a layout like this: ::

    .====================.
    | .----------------. |
    | |       a1       | |
    |  ----------------  |
    | .------.  .------. |
    | |  b1  |  |  b2  | |
    |  ------    ------  |
    | .----------------. |
    | |       a2       | |
    |  ----------------  |
     ====================

The last *a3* `QPushButton` will not be added to the layout, since standard
Qt widgets do not support the context.

All widgets allow passing (most) setters as keyword arguments. Instead of...

    layout = QtGui.QVBoxLayout()
    layout.setMargin(10)
    button = QtGui.QPushButton(self)
    button.setText('Hello')
    button.setFlat(True)
    button.clicked.connect(mycallback)
    layout.addWidget(button)

... you can do this: ::

    layout = QtGui.QVBoxLayout(margin=10)
    button = PushButton(
        self,
        parentLayout = layout,
        text = 'hello',
        flat = True
        clicked = mycallback
    )
"""
# pyright: reportGeneralTypeIssues=false, reportUndefinedVariable=false

import qshot
import qshot.qt
import qshot.qt.qthelpers as qth
from qshot.qt import QtGui, QtCore, Qt
from qshot.qsix import basestring

PRINT_SETATTR = False
PRINT_HIERARCHY = False

class Base(object):
	_LAYOUTS = []
	_CURRENT_WIDGET = None

	def __init__(self, objectName='', parentLayout=None, tip='', signals=None, extra=None, **kwargs):
		name = kwargs.pop('name', None)
		if objectName or name:
			self.setObjectName(objectName or name)

		self._validateArguments()


		if PRINT_HIERARCHY:
			if self._LAYOUTS:
				print('#%s%s' % ('    '*len(self._LAYOUTS), self))
			else:
				print('# %s' % self)

		# ---------------------------------------------------------------------

		if parentLayout is not None:
			if isinstance(self, (QtGui.QHBoxLayout, QtGui.QVBoxLayout)):
				if isinstance(parentLayout, QtGui.QWidget):
					parentLayout.setLayout(self)
				else:
					parentLayout.addLayout(self)
			else:
				parentLayout.addWidget(self)

		elif self._LAYOUTS:
			if isinstance(self, QtGui.QLayout):
				if not self.parent():
					# Not 100% about whether to check for a parent, but doing
					# so helps us avoid warnings saying
					# 'QLayout::addChildLayout: layout "" already has a parent'
					self._LAYOUTS[-1].addLayout(self)
			else:
				if isinstance(self, QtGui.QSpacerItem):
					self._LAYOUTS[-1].addItem(self)
				else:
					self._LAYOUTS[-1].addWidget(self)

		if tip:
			self.setToolTip(tip)
			self.setStatusTip(tip)

		if signals:
			# Signals can be passed as tuples of [signal, slot]
			# eg [button.clicked, widget.buttonClicked]
			if len(signals)==2 and not isinstance(signals[1], (list, tuple)):
				signals = [signals]
			for signal, slot in signals:
				sig = getattr(self, signal)
				sig.connect(slot)

		# Avoid accidents if setting value AFTER connecting corresponding signal
		if hasattr(self, 'blockSignals'):
			self.blockSignals(True)

		if kwargs.get('buttonGroup'):
			kwargs.pop('buttonGroup').addButton(self)

		for k, v in kwargs.items():
			name = str(getattr(self, k, None))
			if any([x in name for x in ('bound signal', 'SignalInstance', 'PYQT_SIGNAL')]):
				# If signals are just passed as normal arguments, eg clicked=widget.buttonClicked
				# we will try our best to figure out that the argument is a signal.
				# This has not been tested that much
				signal = getattr(self, k)
				self._print('.%s.connect(%s)' % (k, v))
				signal.connect(v)
				continue

			func, funcName = self._getFunction(k, kwargs, v)
			if func==-1:
				if hasattr(self, 'blockSignals'):
					self.blockSignals(False)
				return
			if isinstance(v, basestring):
				self._print(".%s('%s')" % (funcName, v))
			else:
				self._print(".%s(%s)" % (funcName, v))

			if isinstance(v, (list,tuple)):
				# Just stupidly attempt to call methods that may or may not take
				# a single tuple OR a list of ints (or similar) as argument
				if funcName=='setContentsMargins' and qshot.EXECUTABLE=='rv':
					continue
				else:
					try:
						func(v)
					except TypeError:
						func(*v)
			else:
				if k=='icon':
					try:
						self.setIcon(v)
					except:
						self.setIcon(v.QIcon)
				elif k=='contentsMargins' and isinstance(v, int):
					func(v,v,v,v)
				elif v is not None:
					func(v)

		if hasattr(self, 'blockSignals'):
			self.blockSignals(False)

		if extra:
			for k, v in extra.items():
				setattr(self, k, v)

	def __repr__(self):
		return qth.reprWidget(self)

	def _getFunction(self, k, kwargs, v):
		setter = 'set' + k[0].upper() + k[1:]
		if hasattr(self, setter):
			return getattr(self, setter), setter

		elif k in('width', 'height', 'size') and hasattr(self, 'setFixedWidth'):
			name = 'setFixed'+k.capitalize()
			return getattr(self, name), name

		elif k=='margins' and hasattr(self, 'setContentsMargins'):
			if isinstance(v, int):
				self.setContentsMargins(v,v,v,v)
				return -1, -1 # hack

			elif v is not None:
				self.setContentsMargins(*v)
				return -1, -1 # hack
		else:
			try:
				import inspect
				mro = inspect.getmro(self.__class__)
				if 'Qt' in str(mro[0]):
					qt_class = str(mro[0])
				elif 'Qt' in str(mro[1]):
					qt_class = str(mro[1])
				else:
					qt_class = str(self.__class__)
			except:
				qt_class = str(self.__class__)

			raise AttributeError(
				"Could not resolve argument `{k}` to any matching method on `{qt_class}`"
				.format(k=k, qt_class=qt_class.split("'")[1])
			)

	def _print(self, text='', prefix='  '):
		if PRINT_SETATTR:
			print(u"# {depth}{prefix}{className}{text}"
				  .format(prefix=prefix,
				          depth=('    ' * len(self._LAYOUTS)),
				          className=self.__class__.__name__,
				          objectName=self.objectName(), text=text.replace('\n', '\\n')))

	def __enter__(self):
		return self

	def __exit__(self, *x):
		pass

	def isVisibleEnough(self, minimumWidthHeight=40):
		"""
		Returns True if widget is visible *and* is at least as wide or
		high as given ``minimumWidthHeight`` (default 40)"""
		if not self.isVisible():
			return False
		return not (self.width() < minimumWidthHeight or self.height() < minimumWidthHeight)

	def _validateArguments(self, **kw):
		for k in ('objectName', 'tip'):
			if kw.get(k):
				assert isinstance(kw[k], basestring), TypeError(k)

		for wrong, right in [('objectname','objectName')]:
			if wrong in kw:
				raise AttributeError("Incorrectly named argument: '%s'. Please use '%s'" % (wrong, right))

		if kw.get('parentLayout'):
			assert isinstance(parentLayout, (QtGui.QWidget, QtGui.QLayout)), TypeError('parentLayout')


class _LayoutBase(Base):
	def __init__(self, *args, **kwargs):
		children = kwargs.pop('children', [])
		Base.__init__(self, *args, **kwargs)
		for c in children:
			if isinstance(c, QtGui.QSpacerItem):
				self.addItem(c)
			elif isinstance(c,  QtGui.QLayout):
				self.addLayout(c)
			else:
				self.addWidget(c)

	def addWidgets(self, *widgets):
		if len(widgets)==1 and isinstance(widgets[0], (list,tuple)):
			widgets = widgets[0]
		for w in widgets:
			self.addWidget(w)

	def __enter__(self):
		#self._print(" ENTER (%i _LAYOUTS)" % len(Base._LAYOUTS))
		Base._LAYOUTS.append(self)
		return self

	def __exit__(self, *x):
		Base._LAYOUTS.pop(-1)
		#self._print(" LEAVE (%i _LAYOUTS)" % len(Base._LAYOUTS))


class HBoxLayout(QtGui.QHBoxLayout, _LayoutBase):
	def __init__(self, parent=None, deprecatedArg='', **kwargs):
		if parent is None and Base._CURRENT_WIDGET:
			parent = Base._CURRENT_WIDGET
			#Base._CURRENT_WIDGET = None
		if deprecatedArg:
			qshot.RAISE_HELL('deprecatedArg (objectName)')
		QtGui.QHBoxLayout.__init__(self, parent)
		_LayoutBase.__init__(self, **kwargs)


class VBoxLayout(QtGui.QVBoxLayout, _LayoutBase):
	def __init__(self, parent=None, deprecatedArg='', **kwargs):
		if parent is None and Base._CURRENT_WIDGET:
			parent = Base._CURRENT_WIDGET

		if deprecatedArg:
			qshot.RAISE_HELL('deprecatedArg (objectName)')
		QtGui.QVBoxLayout.__init__(self, parent)
		_LayoutBase.__init__(self, **kwargs)


class Widget(Base, QtGui.QWidget):
	def __init__(self, parent=None, deprecatedArg='', **kwargs):
		if deprecatedArg:
			qshot.RAISE_HELL('deprecatedArg (objectName)')
		QtGui.QWidget.__init__(self, parent)
		Base.__init__(self, **kwargs)
		Base._CURRENT_WIDGET = self

class Frame(Base, QtGui.QFrame):
	def __init__(self, parent=None, deprecatedArg='', **kwargs):
		if deprecatedArg:
			qshot.RAISE_HELL('deprecatedArg (objectName)')
		QtGui.QFrame.__init__(self, parent)
		Base.__init__(self, **kwargs)
		Base._CURRENT_WIDGET = self

class TabWidget(Base, QtGui.QTabWidget):
	def __init__(self, parent=None, **kwargs):
		QtGui.QTabWidget.__init__(self, parent)
		Base.__init__(self, **kwargs)


class Combo(QtGui.QComboBox, Base):
	def __init__(self, parent,
	             items=None,
	             parentLayout=None,
	             tip='',
	             signals=None,
	             **kwargs):
		QtGui.QComboBox.__init__(self, parent)
		Base.__init__(self, parentLayout=parentLayout, tip=tip, signals=signals, **kwargs)

		if items:
			self.blockSignals(True)
			for item in items:
				self.addItem(item)
		self.blockSignals(False)
ComboBox = Combo

class PushButton(QtGui.QPushButton, Base):
	def __init__(self, parent, text='', flatHover=False, **kwargs):
		if isinstance(parent, basestring):
			if text:
				text2 = parent
				parent = text
				text = text2
			else:
				text = parent
				parent = None
		QtGui.QPushButton.__init__(self, parent)
		Base.__init__(self, text=text, **kwargs)
		self._flatHover = flatHover
		if flatHover:
			self.setFlat(True)

	def enterEvent(self, e):
		super(PushButton, self).enterEvent(e)
		if self._flatHover:
			self.setFlat(False)

	def leaveEvent(self, e):
		super(PushButton, self).leaveEvent(e)
		if self._flatHover:
			self.setFlat(True)




##class WaitButton(QtGui.QPushButton):
##	def __init__(self, parent, text='Close', wait=10):
##		super(WaitButton, self).__init__(parent)
##		self.wait = wait
##		self.waited = 0
##		self.text = text
##		self.setDisabled(True)
##		self.setText('%s (%i)' % (text, wait))
##
##		self.timer = QtCore.QTimer()
##		self.timer.start(1000)
##		self.timer.timerEvent = self.timerEvent
##
##	def timerEvent(self, event):
##		self.waited += 1
##		if self.waited == self.wait:
##			self.setEnabled(True)
##			self.setText(self.text)
##			self.timer.stop()
##		else:
##			self.setText('%s (%i)' % (self.text, self.wait-self.waited))
##			super(WaitButton, self).timerEvent(event)


class Label(QtGui.QLabel, Base):
	def __init__(self, parent, text='', **kwargs):
		if isinstance(parent, basestring):
			if text:
				text2 = parent
				parent = text
				text = text2
			else:
				text = parent
				parent = None
		QtGui.QLabel.__init__(self, parent)
		Base.__init__(self, text=text, **kwargs)


class LineEdit(QtGui.QLineEdit, Base):
	def __init__(self, parent, text='', **kwargs):
		if isinstance(parent, basestring):
			if text:
				text2 = parent
				parent = text
				text = text2
			else:
				text = parent
				parent = None
		QtGui.QLineEdit.__init__(self, parent)
		Base.__init__(self, parent=parent, text=text, **kwargs)


class SpinBox(QtGui.QSpinBox, Base):
	def __init__(self, parent, value=None, **kwargs):
		QtGui.QSpinBox.__init__(self, parent)
		Base.__init__(self, value=value, **kwargs)

class DoubleSpinBox(QtGui.QDoubleSpinBox, Base):
	def __init__(self, parent, value=None, **kwargs):
		QtGui.QDoubleSpinBox.__init__(self, parent)
		Base.__init__(self, value=value, **kwargs)

class CheckBox(QtGui.QCheckBox, Base):
	def __init__(self, parent, text='', checked=False, **kwargs):
		if isinstance(parent, basestring):
			parent, text = text, parent
		QtGui.QCheckBox.__init__(self, parent)
		Base.__init__(self, text=text, checked=checked, **kwargs)

class RadioButton(QtGui.QRadioButton, Base):
	def __init__(self, parent, text='', checked=None, **kwargs):
		if isinstance(parent, basestring):
			parent, text = text, parent
		QtGui.QRadioButton.__init__(self, parent)
		Base.__init__(self, text=text, checked=checked, **kwargs)

class TextBrowser(QtGui.QTextBrowser, Base):
	def __init__(self, parent, **kwargs):
		if 'value' in kwargs:
			raise qshot.ArgumentError("'value' must be passed as 'richText' or 'plainText'")
		QtGui.QTextBrowser.__init__(self, parent)
		Base.__init__(self, **kwargs)

class DialogButtonBox(QtGui.QDialogButtonBox, Base):
	def __init__(self, parent,
	             standardButtons = (QtGui.QDialogButtonBox.Ok |  QtGui.QDialogButtonBox.Cancel),
	             **kwargs):
		QtGui.QDialogButtonBox.__init__(self, parent)
		kwargs['standardButtons'] = standardButtons
		Base.__init__(self, **kwargs)


class SpacerItem(QtGui.QSpacerItem, Base):
	def __init__(self, parent=None, width=1, height=1, expandWidth=False, expandHeight=False, **kwargs):
		if parent is None and Base._CURRENT_WIDGET: # new parent funkiness
			parent = Base._CURRENT_WIDGET

		#if (expandWidth, expandHeight) == (False, False):
		#	raise qshot.exc.ArgumentError("Width and height can't both be False")
		if expandWidth is True:
			horPolicy = QtGui.QSizePolicy.Expanding
		elif expandWidth is False:
			horPolicy = QtGui.QSizePolicy.Fixed
		else:
			horPolicy = expandWidth

		if expandHeight is True:
			vertPolicy = QtGui.QSizePolicy.Expanding
		elif expandHeight is False:
			vertPolicy = QtGui.QSizePolicy.Fixed
		else:
			vertPolicy = expandHeight

		QtGui.QSpacerItem.__init__(self, width, height, horPolicy, vertPolicy)
		Base.__init__(self, **kwargs)


def _demo(parent=None):
	def onClicked(*x):
		print('clicked button %s' % x)

	from qshot.qt import qtwidgets2 as qtw
	with qtw.Widget(parent) as widget:
		with qtw.VBoxLayout(objectName='1'):
			qtw.PushButton('a1', objectName='a1',
						   styleSheet='background:yellow',
						   width=30, height=20,
						   clicked=onClicked)
			with qtw.HBoxLayout(objectName='2'):
				qtw.PushButton('b1', objectName='b1',
							   styleSheet='background:orange',
							   checkable = True,
							   size = (30, 20),
							   signals = ['clicked',onClicked])
				qtw.PushButton('b2', objectName='b2',
							   styleSheet='background:green',
							   signals = [['clicked',onClicked]])
			qtw.PushButton('a2', objectName='a2',
						   styleSheet='background:lightblue')
			qtw.LineEdit('Hello')
			with qtw.HBoxLayout(objectName='3'):
				qtw.CheckBox(widget, 'a')
				qtw.CheckBox(widget, 'b')
				qtw.CheckBox(widget, 'c')
	return widget

if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = _demo()
	widget.show()
	app.exec_()
