from qshot.qt import QtGui, QtCore, Qt

class _Base(object):
	def __init__(self,
	             value = None,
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
	             parentLayout = None,
	             **swallow):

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

		if parentLayout:
			parentLayout.addWidget(self)

		if value is not None:
			self.setValue(value)

	def set(self, func, value):
		if value is not None:
			func(value)

##	def _setup(self, **args):
##		pass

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
