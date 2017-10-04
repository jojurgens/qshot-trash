


if qshot.QT_VERSION in ('PyQt5', 'PySide2'):
	import _qt5_monkeypatch
else:
	_qt5_monkeypatch = None

def isQtInstance(obj, names):
	if isinstance(names, basestring):
		names = [names]
	result = False
	for name in names:
		if isinstance(obj, getattr(QtGui, name)):
			result = True
			break
		if _qt5_monkeypatch\
		   and isinstance(obj, getattr(_qt5_monkeypatch, name)):
			result = True
			break
	return result


def getValue(widget, combo2=False):#, setGetHack=False):
	'''Returns the value of a form widget (QLineEdit, QSpinBox, QDoubleSpinBox, QPlainTextEdit.'''

	if hasattr(widget, 'getValue') \
	   and hasattr(widget, 'useGetValue') and widget.useGetValue:
		return widget.getValue()

	if hasattr(widget, 'getValue') and not isinstance(widget, QtGui.QSpinBox):
		if 'details_widgets.CompletionTextEdit' in str(widget):
			return widget.getValue()
		print 'WARNING - qthelpers.getValue(): Widget %s already has a getValue method' % (str(widget))

	if isQtInstance(widget, 'QLineEdit'):
		return unicode(widget.text())

	elif isQtInstance(widget, ('QSpinBox', 'QDoubleSpinBox')):
		return widget.value()

	elif isQtInstance(widget, ('QPlainTextEdit', 'QTextEdit')):
		return unicode(widget.toPlainText())

	elif isQtInstance(widget, 'QTextBrowser'):
		return unicode(widget.toPlainText())

	elif isQtInstance(widget, 'QLabel'):
		return unicode(widget.text())

	elif isQtInstance(widget, 'QDateTimeEdit'):
		return widget.date()

	elif isQtInstance(widget, 'QCalendarWidget'):
		return widget.selectedDate().toPyDate()

	elif isQtInstance(widget, 'QComboBox'):
		if combo2:
			return getComboValue(widget)
		## 2.3: 	if not widget.currentText():
		## 2.4: if widget.lineEdit() is None:
		#if widget.lineEdit() is None:
		#	print 'qthelpers.getValue(): combo has no lineEdit; currentText wont work'
		return widget.currentText()


	elif isQtInstance(widget, ('QRadioButton',
	                           'QCheckBox',
	                           'QPushButton')):
		return widget.isChecked()

	elif widget.__class__.__name__ == 'PathWidget': # qshot widgets
		return widget.text()
	elif hasattr(widget, 'getValue'):
		return widget.getValue()
	raise TypeError('qthelpers.getValue(): Unsupported widget type: ' + str(type(widget)).split("'")[1])


def setValue2(widget, value, blockSignals=True, useSetValueMethod=True):
	setValue(widget, value, blockSignals, useSetValueMethod)

def setValue(widget, value, blockSignals=False, useSetValueMethod=False):#, setGetHack=False):#, errors='strict'):
	'''Returns the value of a form widget (QLineEdit, QSpinBox, QDoubleSpinBox, QPlainTextEdit'''
	if hasattr(widget, 'setValue') \
	   and not isQtInstance(widget, 'QSpinBox'):
		if useSetValueMethod:
			return widget.setValue(value, blockSignals)
		else:
			print '                          Warning: Widget %s already has a setValue method' % (str(widget))

	if blockSignals and not isQtInstance(widget, 'QComboBox'):
		signalsBlocked = widget.signalsBlocked()
		widget.blockSignals(True)

##		if setGetHack:
##			return widget.setValue(value, blockSignals=blockSignals)

	def to_str(value):
		if isinstance(value, (int, float, long)):
			value = unicode(value)
		if value is None:
			value = ''
		return value

	if isQtInstance(widget, ('QLineEdit', 'QLabel')):
		widget.setText(to_str(value))

	elif isQtInstance(widget, ('QSpinBox', 'QDoubleSpinBox')):
		widget.setValue(value)

	elif isQtInstance(widget, 'QPlainTextEdit'):
		widget.setPlainText(to_str(value))

	elif isQtInstance(widget, 'QTextEdit'):
		widget.setText(to_str(value))

	elif isQtInstance(widget, 'QComboBox'):
		setComboValue(widget, value, blockSignals)

	elif isQtInstance(widget, ('QCheckBox', 'QRadioButton', 'QPushButton')):
		if value is None:
			value = False
		widget.setChecked(value)

	elif isQtInstance(widget, 'QDateEdit'):
		import datetime as dt
		#if value is None:
		#	widget.setDate(None)
		if not isQtInstance(value, (dt.date, dt.datetime)) \
		   and not isQtInstance(value, ('QDateTime', 'QDate')):
			if blockSignals:
				widget.blockSignals(signalsBlocked)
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
			widget.blockSignals(signalsBlocked)
		raise TypeError('Unsupported widget type: ' + str(type(widget)).split("'")[1].split("'")[0])

	if blockSignals and not isQtInstance(widget, 'QComboBox'):
		widget.blockSignals(signalsBlocked)

def setComboValue(widget, value, blockSignals, addMissing=None, skipMissing='NOT IMPLEMENTED'):
	"""Sets given value on combo.

	Will add given value to combo if it doesn't exist, as long as ``addMissing
	isn't ``False``. If it si ``None`` (default) the value will be inserted, but a
	warning is printed"""
	if blockSignals:
		signalsBlocked = widget.signalsBlocked()
		widget.blockSignals(True)
	if isinstance(value, int):
		widget.setCurrentIndex(value)
	else:
		sat_value = False
		comboItems = [widget.itemText(i) for i in range(widget.count())]
		for i, itemText in enumerate(comboItems):
			#if itemText in ('styggen','fisken','fjong bavian'):
			#	print "'%s', '%s' - %s" % (itemText, value, itemText==value),
			if itemText==value: # itemText in ('styggen','fisken','fjong bavian')
				widget.setCurrentIndex(i)
				sat_value = True
				#if itemText in ('styggen','fisken','fjong bavian'):
				#	print 'YEAH'
				break
			#if itemText in ('styggen','fisken','fjong bavian'):
			#	print
		if not sat_value and addMissing is not False:
			# Add given values to combo. This is really stupid and ought to be
			# removed. Just print a warning for now.
##			if addMissing is None:
##				print 'qth.setComboValue - adding new value', widget.objectName(), value
			if not comboItems:
				widget.insertItem(0, '')
				widget.insertItem(1, value)
				widget.setCurrentIndex(1)
			else:
				widget.insertItem(len(comboItems), value)
				widget.setCurrentIndex(len(comboItems))
	if blockSignals:
		widget.blockSignals(signalsBlocked)
##				# given value doesnt exist in combo. Set it in the lineEdit
##				# if combo is editable
##				if widget.isEditable():
##					#widget.insert(value)
##					#widget.lineEdit().setText(value)
##					widget.insert(value)
##				else:
##					if errors=='ignore':
##						raise ValueError("Cannot set value '%s' on combo"%value)
