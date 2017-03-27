try:
	from qshot.qt import QtCore, QtGui
except:
	from PySide import QtCore, QtGui

def setTextColor(widget, color):# helpers
	'''Set text color (QPalette) on widget.
	Call with ``setColor(None)`` to restore default.'''
	pal = QtGui.QPalette(widget.palette())
	if color is None:
		color = QtGui.QPalette.windowText(pal).color()
	else:
		color = QtGui.QColor(color)
	pal.setColor(QtGui.QPalette.Text, color) # replace Text w Base to set bg color, for example
	widget.setPalette(pal)

def setWidgetBackground(widget, warn=False, highlight=False, color=''):# helpers
	'''Set background color on widget. Red for warning; yellow for highlight -
	or roll yout own color (html formatted, eg *#FFFFD7*).

	Call with ``setColor(False, False)`` to restore default.'''
	"""
	If gui is inside Maya, sets slightly different colors to match the dark color scheme.
	"""
	color = ''
	#if warn:
	if color:
		widget.setStyleSheet('background-color: #'+color)
	if highlight:
		#color = 'maya' in sys.executable.lower() and
		widget.setStyleSheet('background-color: #FFFFD7')
	elif warn:
		widget.setStyleSheet('background-color: #FF9797')
	else:
		widget.setStyleSheet('')

##	pal = QtGui.QPalette(widget.palette())
##	pal.setColor(QtGui.QPalette.Text, QtGui.QColor(color)) # replace Text w Base to set bg color, for example
##	widget.setPalette(pal)



def getValue(widget):
	'''Returns the value of a form widget (QLineEdit, QSpinBox, QDoubleSpinBox, QPlainTextEdit'''
	if isinstance(widget, QtGui.QLineEdit):
		return widget.text()
	elif isinstance(widget, (QtGui.QSpinBox, QtGui.QDoubleSpinBox)):
		return widget.value()
	elif isinstance(widget, QtGui.QPlainTextEdit):
		return widget.toPlainText()
	elif isinstance(widget, QtGui.QComboBox):
		return widget.currentText()
	elif isinstance(widget, QtGui.QRadioButton):
		return widget.isChecked()
	raise TypeError('Unsupported widget type: ' + str(type(str)).split("'")[1].split("'")[0])

def setValue(widget, value, blockSignals=False):
	'''Returns the value of a form widget (QLineEdit, QSpinBox, QDoubleSpinBox, QPlainTextEdit'''
	if blockSignals:
		widget.blockSignals(True)

	if isinstance(widget, QtGui.QLineEdit):
		widget.setText(value)
	elif isinstance(widget, (QtGui.QSpinBox, QtGui.QDoubleSpinBox)):
		widget.setProperty("value", value)
	elif isinstance(widget, QtGui.QPlainTextEdit):
		widget.documentTitle()
	elif isinstance(widget, QtGui.QComboBox):
		widget.currentText()
	elif isinstance(widget, QtGui.QRadioButton):
		widget.isChecked()
	else:
		if blockSignals:
			widget.blockSignals(False)
		raise TypeError('Unsupported widget type: ' + str(type(str)).split("'")[1].split("'")[0])

	if blockSignals:
		widget.blockSignals(False)
