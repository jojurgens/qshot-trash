try:
	from qshot.qt import QtCore, QtGui
except:
	from PySide import QtCore, QtGui

def makeAction(parent, label, callback=None, icon='', tooltip='', enabled=True,
                checkable=False, checked=False, visible=True):
	action = QtGui.QAction(parent)

	action.setText(label)

	if callback:
		action.triggered.connect(callback)

	if icon:
		if not isinstance(icon, QtGui.QIcon):
			qicon = QtGui.QIcon()
			qicon.addPixmap(QtGui.QPixmap(icon), QtGui.QIcon.Normal, QtGui.QIcon.Off)
			action.setIcon(qicon)
		else:
			action.setIcon(icon)

	if tooltip:
		action.setToolTip(tooltip)
		action.setStatusTip(tooltip)

	if not enabled:
		action.setDisabled(True)

	action.blockSignals(True)
	action.setCheckable(checkable)
	action.setChecked(checked)
	action.blockSignals(False)

	parent.addAction(action)
	return action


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
	or roll your own (html format, eg *#FFFFD7*).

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

def setTip(widget, tip):
	widget.setToolTip(tip)
	widget.setStatusTip(tip)


def getValue(widget):
	'''Returns the value of a form widget (QLineEdit, QSpinBox, QDoubleSpinBox, QPlainTextEdit'''
	#combobox->itemData(combobox->currentIndex())
	try:
		QSTRING = QtCore.QString
	except:
		QSTRING = basestring # pyside

	if isinstance(widget, QtGui.QLineEdit):
		return unicode(widget.text())

	elif isinstance(widget, (QtGui.QSpinBox, QtGui.QDoubleSpinBox)):
		return widget.value()

	elif isinstance(widget, QtGui.QPlainTextEdit):
		return unicode(widget.toPlainText())

	elif isinstance(widget, QtGui.QTextBrowser):
		return unicode(widget.toPlainText())

	elif isinstance(widget, QtGui.QLabel):
		return unicode(widget.text())

	elif isinstance(widget, QtGui.QDateTimeEdit):
		return widget.date()

	elif isinstance(widget, QtGui.QComboBox):
		value = widget.currentText()
		if isinstance(value, QSTRING):
			return unicode(value)
		else:
			# can ComboBox values be in float?
			return value
	elif isinstance(widget, (QtGui.QRadioButton, QtGui.QCheckBox)):
		return widget.isChecked()
	raise TypeError('Unsupported widget type: ' + str(type(widget)).split("'")[1])



def setValue(widget, value, blockSignals=False):
	'''Returns the value of a form widget (QLineEdit, QSpinBox, QDoubleSpinBox, QPlainTextEdit'''
	if blockSignals:
		widget.blockSignals(True)

	if isinstance(widget, QtGui.QLineEdit):
		if isinstance(value, (int, float)):
			value = str(value)
		widget.setText(value)

	elif isinstance(widget, (QtGui.QSpinBox, QtGui.QDoubleSpinBox)):
		widget.setValue(value)

	elif isinstance(widget, QtGui.QPlainTextEdit):
		if value is not None:
			widget.setPlainText(value)

	elif isinstance(widget, QtGui.QLabel):
		widget.setText(value)

	elif isinstance(widget, QtGui.QComboBox):
		if isinstance(value, int):
			widget.setCurrentIndex(value)
		else:
			comboItems = [widget.itemText(i) for i in range(widget.count())]
			for i, itemText in enumerate(comboItems):
				if itemText==value:
					widget.setCurrentIndex(i)

	elif isinstance(widget, (QtGui.QCheckBox, QtGui.QRadioButton)):
		if value is None:
			value = False
		widget.setChecked(value)

	elif isinstance(widget, QtGui.QDateEdit):
		#from datetime import
		import datetime as dt
		#if value is None:
		#	widget.setDate(None)
		if not isinstance(value, (dt.date, dt.datetime, QtCore.QDateTime, QtCore.QDate)):
			raise TypeError('Value must be instance of datetime, QDateTime or QDate')

		# hack this shit for now (qshot sidebar)
		#year, month, date = int(value[:4]), int(value[5:7]), int(value[8:10])
		#datetime.strptime('Jun 1 2005  1:33PM', '%b %d %Y %I:%M%p')

		#widget.setDate(QtCore.QDate(value))
		#widget.setDateTime(QtCore.QDateTime(value))

		widget.setDate(QtCore.QDate(value))
		widget.setDateTime(QtCore.QDateTime(value))
		#widget.setDate(QtCore.QDate(year, month, date))

	else:

		if blockSignals:
			widget.blockSignals(False)
		raise TypeError('Unsupported widget type: ' + str(type(widget)).split("'")[1].split("'")[0])

	if blockSignals:
		widget.blockSignals(False)
