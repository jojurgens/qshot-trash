__all__ = ['addWidgetToolTips', 'createSpacer', 'findTopParent', 'getComboValue',
           'getValue', 'makeAction', 'makeBrush', 'makeColor', 'setComboValue',
           'setTextColor', 'setTip', 'setValue', 'setValue2', 'setWidgetBackground',
           'showMessageBox']
import datetime as dt

from qshot.qt import QtCore, QtGui
import qshot.help
import qshot.loggers2
LOG = qshot.loggers2.getLogger('qshot.qt.qthelpers')

##def makeAction(parent, label, callback=None, callback_args=None, icon='', tooltip='', enabled=True,
##                checkable=False, checked=False, visible=True):
'''
# from spyder
def makeAction2(parent, text, shortcut=None, icon=None, tip=None,
                  toggled=None, triggered=None, data=None, menurole=None,
                  context=Qt.WindowShortcut, enabled=True):
	"""Create a QAction"""
	action = QAction(text, parent)
	if triggered is not None:
		parent.connect(action, SIGNAL("triggered()"), triggered)
	if toggled is not None:
		parent.connect(action, SIGNAL("toggled(bool)"), toggled)
		action.setCheckable(True)
	if icon is not None:
		if isinstance(icon, (str, unicode)):
			icon = get_icon(icon)
		action.setIcon(icon)
	if shortcut is not None:
		action.setShortcut(shortcut)
	if tip is not None:
		action.setToolTip(tip)
		action.setStatusTip(tip)
	if data is not None:
		action.setData(to_qvariant(data))
	if menurole is not None:
		action.setMenuRole(menurole)
	#TODO: Hard-code all shortcuts and choose context=Qt.WidgetShortcut
	# (this will avoid calling shortcuts from another dockwidget
	#  since the context thing doesn't work quite well with these widgets)
	action.setShortcutContext(context)
	action.setEnabled(enabled)
	return action
'''

def makeColor(arg):
	if isinstance(arg, (list,tuple)):
		return QtGui.QColor(*arg)
	elif isinstance(arg, basestring):
		return QtGui.QColor(arg)
	elif isinstance(arg, QtGui.QColor):
		return arg
	elif isinstance(arg, QtGui.QBrush):
		return arg.color()

def makeBrush(arg):
	return QtGui.QBrush(makColor(arg))

def makeAction(parent, label, callback=None, icon='', tooltip='', enabled=True,
               checkable=False, checked=False, visible=True, actionGroup=None,
               actionName = None, shortcut = '', shortcut_tooltip = True,
               objectName = ''):
	action = QtGui.QAction(parent)
	action._actionName = actionName
	action.setText(label)

	if callback:
		action.triggered[bool].connect(callback)

	if icon:
		if not isinstance(icon, QtGui.QIcon):
			qicon = QtGui.QIcon()
			qicon.addPixmap(QtGui.QPixmap(icon), QtGui.QIcon.Normal, QtGui.QIcon.Off)
			action.setIcon(qicon)
		else:
			action.setIcon(icon)

	if tooltip:
		if shortcut:
			tooltip = tooltip+'<br><font color=grey>%s</font>' % \
			    shortcut.replace('Ctrl', 'Control').replace('+', '-')
		action.setToolTip(tooltip)
		action.setStatusTip(tooltip)
	elif actionName and hasattr(qshot.help, actionName):
		action.setToolTip(getattr(qshot.help, actionName))
		action.setStatusTip(getattr(qshot.help, actionName))

	if not enabled:
		action.setDisabled(True)

	if checkable:
		action.blockSignals(True)
		action.setCheckable(True)
		if checked is None:
			checked = False
		if checked in ('true','True'):
			checked = True
		if checked in ('false','False'):
			checked = True
		action.setChecked(checked)
		action.blockSignals(False)

	if actionGroup:
		actionGroup.addAction(action)

	if shortcut:
		action.setShortcut(shortcut)

	if objectName:
		action.setObjectName(objectName)

	if parent:
		parent.addAction(action) # what if its just a widget
	return action

def createSpacer(parent, width, height, expanding):
	sizePolicy = (QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Expanding)[expanding]
	if isinstance(parent, QtGui.QToolBar):
		spacer = QtGui.QWidget(parent)
		spacer.setSizePolicy(sizePolicy, QtGui.QSizePolicy.Fixed)
		if parent:
			parent.addWidget(spacer)
	else:
		spacer = QtGui.QSpacerItem(width, height, sizePolicy)
		if parent:
			parent.addItem(spacer)
	return spacer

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

def getComboValue(combo):
	"""Returns the text of the currently selected combo menu item. This does *not*
	give us whatever is written in the combo's lineEdit (if any)."""
	import qshot.qt.widgets.checkBoxCombo2015 as cb
	if isinstance(combo, cb.CheckBoxCombo):
		return combo.getCheckedData()
	return combo.itemText(combo.currentIndex())

def getValue(widget, combo2=False):#, setGetHack=False):
	'''Returns the value of a form widget (QLineEdit, QSpinBox, QDoubleSpinBox, QPlainTextEdit.'''

	if hasattr(widget, 'getValue') \
	   and hasattr(widget, 'useGetValue') and widget.useGetValue:
		return widget.getValue()

	if hasattr(widget, 'getValue') and not isinstance(widget, QtGui.QSpinBox):
		if 'details_widgets.CompletionTextEdit' in str(widget):
			return widget.getValue()
		LOG.warn('qthelpers.getValue(): Widget %s already has a getValue method' % (str(widget)))

	if isinstance(widget, QtGui.QLineEdit):
		return unicode(widget.text())

	elif isinstance(widget, (QtGui.QSpinBox,
	                         QtGui.QDoubleSpinBox)):
		return widget.value()

	elif isinstance(widget, (QtGui.QPlainTextEdit,
	                         QtGui.QTextEdit)):
		return unicode(widget.toPlainText())

	elif isinstance(widget, QtGui.QTextBrowser):
		return unicode(widget.toPlainText())

	elif isinstance(widget, QtGui.QLabel):
		return unicode(widget.text())

	elif isinstance(widget, (QtGui.QDateEdit, QtGui.QDateTimeEdit)):
		return widget.date().toPyDate()

	elif isinstance(widget, (QtGui.QCalendarWidget,
	                         QtGui.QDateEdit)):
		return widget.selectedDate().toPyDate()

	elif isinstance(widget, QtGui.QComboBox):
		if combo2:
			return getComboValue(widget)
		## 2.3: 	if not widget.currentText():
		## 2.4: if widget.lineEdit() is None:
		#if widget.lineEdit() is None:
		#	print 'qthelpers.getValue(): combo has no lineEdit; currentText wont work'
		return widget.currentText()

	elif isinstance(widget, (QtGui.QRadioButton,
	                         QtGui.QCheckBox,
	                         QtGui.QPushButton)):
		return widget.isChecked()

	elif widget.__class__.__name__ == 'PathWidget': # qshot widgets
		return widget.text()
	elif hasattr(widget, 'getValue'):
		return widget.getValue()
	raise TypeError('qthelpers.getValue(): Unsupported widget type: ' + str(type(widget)).split("'")[1])


def setValue2(widget, value, blockSignals=True, useSetValueMethod=True):
	"""Same as ``setValue()``, but with ``blockSignals`` default False, and ``useSetValueMethod`` default True"""
	setValue(widget, value, blockSignals, useSetValueMethod)

def setValue(widget, value, blockSignals=False, useSetValueMethod=False):#, setGetHack=False):#, errors='strict'):
	'''Returns the value of a form widget (QLineEdit, QSpinBox, QDoubleSpinBox, QPlainTextEdit'''
	if (hasattr(widget, 'setValue') \
	    and not isinstance(widget, QtGui.QSpinBox)):
		if useSetValueMethod:
			return widget.setValue(value, blockSignals)
		else:
			LOG.warn('Widget %s already has a setValue method' % (str(widget)))

	if blockSignals and not isinstance(widget, QtGui.QComboBox):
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

	if isinstance(widget, (QtGui.QLineEdit,
	                       QtGui.QLabel)):
		if isinstance(value, dt.date):
			value = value.strftime('%Y-%m-%d')
		elif isinstance(value, dt.datetime):
			value = value.strftime('%Y-%m-%d %H:%M:%S')
		if hasattr(widget, 'setValue'):
			widget.setValue(to_str(value))
		else:
			widget.setText(to_str(value))

	elif isinstance(widget, (QtGui.QSpinBox, QtGui.QDoubleSpinBox)):
		widget.setValue(value)

	elif isinstance(widget, QtGui.QPlainTextEdit):
		widget.setPlainText(to_str(value))

	elif isinstance(widget, QtGui.QTextEdit):
		widget.setText(to_str(value))

	elif isinstance(widget, QtGui.QComboBox):
		setComboValue(widget, value, blockSignals)

	elif isinstance(widget, (QtGui.QCheckBox, QtGui.QRadioButton, QtGui.QPushButton)):
		if value is None:
			value = False
		widget.setChecked(value)

	elif isinstance(widget, QtGui.QDateEdit):
		#if value is None:
		#	widget.setDate(None)
		if not isinstance(value, (dt.date, dt.datetime, QtCore.QDateTime, QtCore.QDate)):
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

	if blockSignals and not isinstance(widget, QtGui.QComboBox):
		widget.blockSignals(signalsBlocked)

def setComboValue(widget, value, blockSignals, addMissing=None, skipMissing='NOT IMPLEMENTED'):
	"""Sets given value on combo.

	Will add given value to combo if it doesn't exist, as long as ``addMissing
	isn't ``False``. If it is ``None`` (default) the value will be inserted, but a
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
			if itemText==value:
				widget.setCurrentIndex(i)
				sat_value = True
				break
		if not sat_value and addMissing is not False:
			# Add given values to combo. This is really stupid and ought to be
			# removed. Just print a warning for now.
			if addMissing is None:
				LOG.info('qth.setComboValue - adding new value to %s: %s'
				         % ( widget.objectName(), value))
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

def findTopParent(widget):
	'''Recurse up the widget hierarchy until we find the top widget - NOT WINDOW'''
	papa = widget.parent()
	for i in range(100):
		try:
			granpa = papa.parent()
		except:
			LOG.warn('parent() method error: %s' % papa)
			granpa = papa.parent

		if isinstance(granpa, QtGui.QWidget) and not isinstance(granpa, QtGui.QMainWindow):
			papa = granpa
		else:
			return papa


def showMessageBox(widget, level, title='', message=''):
	if not title and not message:
		message = level
		level = 'error'
		title = 'Error'

	if level.lower() in ('critical','error'):
		box = QtGui.QMessageBox.critical
	elif 'warn' in level.lower():
		box = QtGui.QMessageBox.warning
	else:
		box = QtGui.QMessageBox.information
	box = box(widget, title, message)

def addWidgetToolTips(parentWidget):
	"""Add a tooltip to all children of ``parentWidget``, showing the objectName and
	path to widget."""
	try:
		# one fo those silly hacks, you know
		parentWidget.appx.gui.reload_stylesheet()
	except:
		pass
	def widgetShortName(w):
		return str(w)[1:].split(' ')[0]\
	           .replace('PyQt4.QtGui.','')\
	           .replace('PySide.QtGui.','')\
	           .replace('qshot.','')

	for w in parentWidget.findChildren(QtGui.QWidget):
		widgetType = str(w)[1:].split(' ')[0].replace('PyQt4.QtGui.','')
		objectName = w.objectName()

		daddies = []
		daddy = w
		i = 0
		while i < 20 and daddy is not None:
			daddy = daddy.parent()
			if daddy is not None:
				entry = ('{shortname}'
						   '<b> {objectName}</b'
				           ).format(shortname  = widgetShortName(daddy),
				                    objectName =  daddy.objectName() or '...')
				daddies.append(entry)
				i += 1

		tooltip = ('{shortname}'
		           '<b> {objectName}</b><br><br>'
		           ).format(shortname  = widgetShortName(w),
		                    objectName =  w.objectName() or '...')
		tooltip += '<br><br>'.join(daddies)
		w.setToolTip(tooltip)


def testGuiMargins(page):
	"""
	Build a dialog with spinboxes for changing the spacing and margins for
	each widget. This is set up to work with Qshot's page layout, but can easily
	be modified to work with other guis
	"""
	import qshot.qt.qtwidgets  as qtw1
	import qshot.qt.qtwidgets2 as qtw2
	widgets = {}
	pg = page.gui.page_layout

	for name, widget in pg.__dict__.items():
		if hasattr(widget, 'setContentsMargins'):
			widgets[name] = widget
	widgets['sidebarWidgetMainLayout'] = pg.sidebarParent.sidebarWidgetMainLayout
	widgets['PAGE'] = page.widget
	widgets['PAGE.widget'] = page.widget

	def spinBoxCallback(widget, index, value):
		margin = widget.contentsMargins()
		margins = [margin.left(), margin.top(), margin.right(), margin.bottom()]
		margins[index] = value
		widget.setContentsMargins(*margins)

	def setStyleSheet(widget, state):
		if state:
			widget.setStyleSheet('background:pink')
			for c in widget.children():
				if hasattr(c, 'setStyleSheet'):
					c.setStyleSheet('background:rgb(66,66,66)')
		else:
			widget.setStyleSheet('')
			for c in widget.children():
				if hasattr(c, 'setStyleSheet'):
					c.setStyleSheet('')

	dlg = QtGui.QDialog(page.widget)

	with qtw2.VBoxLayout(dlg) as lay:
		dlg.setLayout(lay)
		for name in sorted(widgets.keys()):
			widget = widgets[name]
			margin = widget.contentsMargins()
			margins = [margin.left(), margin.top(), margin.right(), margin.bottom()]

			with qtw2.HBoxLayout() as lay2:
				qtw2.Label(dlg, name, minimumWidth=120)
				if hasattr(widget, 'setStyleSheet'):
					qtw2.PushButton(dlg, '', fixedWidth=30, checkable=True,
					                clicked=lambda state, w=widget: setStyleSheet(w, state))

				# contentsmargins
				qtw2.Label(dlg, 'ltrb', fixedWidth=20, styleSheet='color:grey')
				for i in range(4):
					qtw2.SpinBox(dlg,
					             value=margins[i],
					             fixedWidth=35,
					             valueChanged=lambda v, i=i, w=widget: spinBoxCallback(w, i, v))
				# spacing
				qtw2.Label(dlg, 'sp:', fixedWidth=16, styleSheet='color:grey')
				if hasattr(widget, 'setSpacing'):
					qtw2.SpinBox(dlg,
						         value=widget.spacing(),
						         fixedWidth=30,
						         valueChanged = lambda v, i=i, w=widget: w.setSpacing(v))
				else:
					qtw2.SpinBox(dlg, fixedWidth=30, enabled=False)

	dlg.show()

def xyValues(thing):
	if isinstance(thing, QtCore.QRect):
		return (thing.x(), thing.y(), thing.width(), thing.height())
	elif isinstance(thing, (QtCore.QPoint, QtCore.QPointF)):
		return (thing.x(), thing.y())
	else:
		raise TypeError(str(thing))

def addObjectNames(instance):
	"""
	Adds objectName to all widgets bound to given Qt widget instance, using
	the attribute names on the parent instance. Ignores widgets that already
	have their objectname set.
	"""
	for name, widget in instance.__dict__.items():
		if isinstance(widget, dict):
			for k, v in widget.items():
				if hasattr(v, 'setObjectName') and not v.objectName():
					v.setObjectName(k)
					addObjectNames(v)
		elif hasattr(widget, 'setObjectName') and not widget.objectName():
			widget.setObjectName(name)
			addObjectNames(widget)

# dammit - can't get this to work
def findByAddress(parent, address=''):
	"""
	Brute force hack to find a widget under ``parent`` by its memory address
	- eg *0xa0db500*. This is to be able to identify stylesheet errors where Qt
	will just print *Could not parse stylesheet of widget 0xa0db500* or similar.

	This usually takes forever to run on a big gui, but at least it works more or less."""
	if not address:
		address, ok = QtGui.QInputDialog.getText(parent, 'Find Widget',
		                                         'Enter address:')
	address = address.lower()
	seen = []
	result = []
	#0xaf94280
	def searcher(startWidget):
		if not callable(startWidget.children):
			return
		for w in startWidget.children():#(QtGui.QWidget):
			if result:
				return
			if w in seen:
				continue
			#seen.append(w)
			if hasattr(w, 'objectName'):
				try:
					print w.objectName(), w
				except UnicodeEncodeError:
					print w
			else:
				print w

			widgetAddress = hex(id(w))[:-1]
			if widgetAddress.lower() == address:
				wohoo = '%s - %s (parent: %s)\n children: %s' % (w, w.objectName(), w.parent(), w.children())
				result.extend[w, wohoo]
				return
			try:
				children = w.children()
			except:
				children = []
			for c in children:
				if result:
					return
				#if c not in seen:
				searcher(c)
				#seen.append(c)

	def searcher2(startWidget):
		if not callable(startWidget.children):
			return
		for w in startWidget.findChildren(QtGui.QWidget):
			if result:
				return
			if w in seen:
				continue
			#seen.append(w)
			if getattr(w, 'styleSheet', None):
				print '\n------------------------------------------------------\n',w.styleSheet()
				if hasattr(w, 'objectName'):
					try:
						print w.objectName(), w
					except UnicodeEncodeError:
						print w
				else:
					print w

			widgetAddress = hex(id(w))[:-1]
			if widgetAddress.lower() == address:
				wohoo = '%s - %s (parent: %s)\n children: %s' % (w, w.objectName(), w.parent(), w.children())
				result.extend[w, wohoo]
				return
			try:
				children = w.findChildren(QtGui.QWidget)
			except:
				children = []
			for c in children:
				if result:
					return
				if c not in seen:
					searcher2(c)
					seen.append(c)

	for topWidget in QtGui.QApplication.topLevelWidgets():
		searcher(topWidget)
	if not result:
		for topWidget in QtGui.QApplication.topLevelWidgets():
			searcher2(topWidget)

	if result:
		QtGui.QMessageBox.information(parent, 'Found it', result[0][1],
		                              QtGui.QMessageBox.Ok)
		return result[1]
	else:
		QtGui.QMessageBox.information(parent, 'Meh', 'Nothing found',
		                              QtGui.QMessageBox.Ok)
	#0xdfb68f0

def assertParent(parent):
	if parent=='noparent':
		parent = None
	elif parent is None:
		raise RuntimeError('parent is None')
	elif not isinstance(parent, QtGui.QWidget):
		raise qshot.RAISE_HELL("parent isn't QWidget instance")
	return parent

def setPasteBuffer(command, force=False):
	if force or qshot.USERNAME in ('jo','joju'):
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(command)