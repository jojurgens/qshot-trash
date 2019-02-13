import qshot
from qshot.qt import QtGui, QtCore, Qt


class Base(object):
	def __init__(self, objectName='', parentLayout=None, tip='', signals=None, **kwargs):
		if objectName:
			assert isinstance(objectName, basestring)
		if parentLayout:
			assert isinstance(parentLayout, (QtGui.QWidget,QtGui.QLayout))
		if tip:
			assert isinstance(tip, basestring)
##		assert signals is None

		for a, b in [('objectname','objectName')]:
			if a in kwargs:
				raise AttributeError('%s - did you mean %s?' % (a,b))

		# ---------------------------------------------------------------------

		if parentLayout is not None:
			print 'add widget'
			if isinstance(self, (QtGui.QHBoxLayout, QtGui.QVBoxLayout)):
				parentLayout.addLayout(self)
			else:
				parentLayout.addWidget(self)
		if tip:
			print 'set tip'
			self.setToolTip(tip)
			self.setStatusTip(tip)

		if signals:
			if len(signals)==2 and not isinstance(signals[1], (list, tuple)):
				signals = [signals]
			for signal, slot in signals:
				sig = getattr(self, signal)
				sig.connect(slot)

		if kwargs.pop('darkScheme', None):
			import darkscheme
			darkscheme.applyScheme(self)

		for k,v in kwargs.items():
			if 'bound signal' in str(getattr(self, k, None)):
				signal = getattr(self, k)
				print '%s.%s.connect(%s)' % (self.__class__.__name__, k, v)
				signal.connect(v)
				continue

			K = k[0].upper() + k[1:]
			if not hasattr(self, k):
				if k in ('fixedWidth','fixedHeight','fixedSize'):
					# these only have setters
					pass
				elif not hasattr(self, 'is'+K):
					if k!='visible':
						raise AttributeError(k)

			if not hasattr(self, 'set'+K):
				raise AttributeError(k)

			func = getattr(self, 'set'+K)

			if isinstance(v, basestring):
				print "%s.%s('%s')" % (self.__class__.__name__, 'set'+K, v)
			else:
				print '%s.%s(%s)' % (self.__class__.__name__, 'set'+K, v)

			if isinstance(v, (list,tuple)):
				# Just stupidly attempt to call methods that may or may not take
				# a single tuple OR a list of ints (or similar) as argument
				try:
					func(v)
				except TypeError:
					func(*v)
			else:
				func(v)

	def __enter__(self):
		return self

	def __exit__(self, *x):
		pass

	def isVisibleEnough(self, minimumWidthHeight=40):
		if not self.isVisible():
			return False
		return not (self.width() < minimumWidthHeight or self.height() < minimumWidthHeight)



class _LayoutBase(Base):
	def addWidgets(self, *widgets):
		if len(widgets)==1 and isinstance(widgets[0], (list,tuple)):
			widgets = widgets[0]
		for w in widgets:
			self.addWidget(w)


class HBoxLayout(QtGui.QHBoxLayout, _LayoutBase):
	def __init__(self, parent=None, objectName='', **kwargs):
		QtGui.QHBoxLayout.__init__(self, parent)
		_LayoutBase.__init__(self, objectName='', **kwargs)

class VBoxLayout(QtGui.QVBoxLayout, _LayoutBase):
	def __init__(self, parent=None, objectName='', **kwargs):
		QtGui.QVBoxLayout.__init__(self, parent)
		_LayoutBase.__init__(self, objectName='', **kwargs)

class Widget(Base, QtGui.QWidget):
	def __init__(self, parent=None, objectName='', **kwargs):
		QtGui.QWidget.__init__(self, parent)
		Base.__init__(self, objectName=objectName, **kwargs)


class Combo(QtGui.QComboBox, Base):
	def __init__(self, parent,
	             items=None,
	             parentLayout=None,
	             tip='',
	             signals=None,
	             **kwargs):
		QtGui.QComboBox.__init__(self, parent)
		Base.__init__(self, parentLayout=parentLayout, tip=tip, signals=signals, **kwargs)

		#if currentIndexChanged:
		#	self.currentIndexChanged.connect(currentIndexChanged)

		if items:
			for item in items:
				self.addItem(item)


class PushButton(QtGui.QPushButton, Base):
	def __init__(self, parent, text='', **kwargs):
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

class RadioButton(QtGui.QRadioButton, Base):
	def __init__(self, parent, value=None, **kwargs):
		QtGui.QRadioButton.__init__(self, parent)
		kwargs['checked'] = value not in (None, False, 0)
		Base.__init__(self, **kwargs)

class TextBrowser(QtGui.QTextBrowser, Base):
	def __init__(self, parent, **kwargs):
		if 'value' in kwargs:
			raise qshot.ArgumentError("'value' must be passed as 'richText' or 'plainText'")
		QtGui.QSpinBox.__init__(self, parent)
		Base.__init__(self, **kwargs)

class DialogButtonBox(QtGui.QDialogButtonBox, Base):
	def __init__(self, parent,
	             standardButtons = (QtGui.QDialogButtonBox.Ok |  QtGui.QDialogButtonBox.Cancel),
	             **kwargs):
		QtGui.QDialogButtonBox.__init__(self, parent)
		kwargs['standardButtons'] = standardButtons
		Base.__init__(self, **kwargs)

