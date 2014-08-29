from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.widgets.checkBoxCombo as checkBoxCombo

import qshot.config_tasks
##steps = qshot.config_tasks.get_steps('Shot', 'solan')
##statuses = qshot.config_tasks.get_statuses('Shot', 'solan', 'comp')

import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)

class IconLineEdit(QtGui.QLineEdit):
	clicked = QtCore.pyqtSignal()

	__debug = qshot.loggers.register_logger(_LOGNAME+'.IconLineEdit').debug

	def __init__(self, parent, statuses, separator):
		self.__debug('')
		super(IconLineEdit, self).__init__(parent)
		self.values = statuses
		self.separator = separator
		self.showText = False
		self.WHY_DOESNT_FIRST_CLICK_WORK = ''
		self.MOUSE_WAS_JUST_PRESSED = False
		self.setFocusPolicy(Qt.NoFocus)


	def setEditText(self, x):
		self.__debug(x)
		super(IconLineEdit, self).setEditText(x)

	def setText(self, text):
		self.__debug(text)
		if hasattr(self, 'WHY_DOESNT_FIRST_CLICK_WORK'):
			self.WHY_DOESNT_FIRST_CLICK_WORK = text
		super(IconLineEdit, self).setText(text)

##	def mousePressEvent(self, event):
##		self.__debug('')
##		self.clicked.emit()
##		return super(ComboView, self).mouseReleaseEvent(event)


	def paintEvent(self, event=None):
		#prinxt 'lineEdit paintEvent', self.text()
		if self.showText:
			# only call super if we WANT to show the text, and NOT the icons
			super(IconLineEdit, self).paintEvent(event)
		else:
			text = self.text()
			if not text:
				if hasattr(self, 'WHY_DOESNT_FIRST_CLICK_WORK'):
					text = self.WHY_DOESNT_FIRST_CLICK_WORK
			statuses = [s.strip() for s in text.split(' ')]
			icons = []
			painter = QtGui.QPainter(self)
			i = 0

			icon_width = 18
			while self.width()<len(statuses)*icon_width:
				if icon_width == 1:
					break
				icon_width -= 1

			for s in statuses:
				status = dict((d.code, d) for d in self.values if d).get(s)
				if status and status.icon:
					painter.drawPixmap((icon_width*i), 1, status.icon.getQPixmap())
					i += 1


	def mousePressEvent(self,event):
		'''If combo.singleClickExpand, opens the combo view the moment the user
		clicks the lineEdit.'''
		self.__debug('')
		self.showText = True
		self.clicked.emit()
		self.MOUSE_WAS_JUST_PRESSED = True

		# Cheap hack to avoid having the view close again immediately if
		# Qt.UI_AnimateCombo is False
		self.timer = QtCore.QTimer()
		def ShitBANG(*x):
			#print 'IconLineEdit - STOP MOUSE_WAS_JUST_PRESSED'
			self.MOUSE_WAS_JUST_PRESSED = False
		self.timer = QtCore.QTimer.singleShot(100, ShitBANG)
		super(IconLineEdit, self).mousePressEvent(event)

##	def event(self,event):
##		prinxt 'event', event.type()
##		return super(IconLineEdit, self).event(event)

	def mouseReleaseEvent(self,event):
		self.__debug('')
		event.ignore()
		super(IconLineEdit, self).mouseReleaseEvent(event)


	def focusOutEvent(self,event):
		# what the hell is this good for
		self.__debug('')
		self.showText = False # haahaha
		print 'IconLineEdit -  ignore focusOutEvent'
		return
		super(IconLineEdit, self).focusOutEvent(event)


class IconCheckBoxCombo(checkBoxCombo.CheckBoxCombo):
	__debug = qshot.loggers.register_logger(
	    'qshot.gui.widgets.IconCheckBoxCombo.widgets.IconCheckBoxCombo').debug

	def mouseReleaseEvent(self,event):
		print 'IconCheckBoxCombo mouseReleaseEvent'
		self.__debug('')
		event.ignore()
		super(IconCheckBoxCombo, self).mouseReleaseEvent(event)


	def wheelEvent(self, event):
		'''Swallow scroll events'''
		self.__debug('Swallow scroll')
		print 'Swallow scroll', self.view().isVisible()
		event.ignore()


	def __init__(self, parent, values):
		#statuses.insert(0, None)
		self.DATA = []
		super(IconCheckBoxCombo, self).__init__(parent, values)

		self.setEditable(True)
		self.setLineEdit(IconLineEdit(self, values, self.separator))
		# if SINGLE CLICK
		self.lineEdit().clicked.connect(self.showPopup)
##
####	def onClicked(self, index, caller=''):
####		super(IconCheckBoxCombo, self).onClicked(index, caller)
####		self.__debug('(after super)')
####		#self.lineEdit().repaint()
##
####	def setCurrentIndex(self, index):
####		super(IconCheckBoxCombo, self).setCurrentIndex(index)
####		self.__debug('(after super)')
####		if index==0:
####			self.finishedEditing.emit([])
##
##	def focusOutEvent(self,event):
##		self.__debug('')
##		#self.finishedEditing.emit(self.CHECKED)
##		super(IconCheckBoxCombo, self).focusOutEvent(event)
##
####	def setCheckState(self, values):
####		super(IconCheckBoxCombo, self).setCheckState(values)
####		self.__debug('(after super)')
######		if not values:
######			self.finishedEditing.emit([])
##
####	def setCurrentIndex(self, index):
####		super(IconCheckBoxCombo, self).setCurrentIndex(index)
####		self.__debug('(after super)')
####		if index==0:
####			self.finishedEditing.emit([])
##
####
####	def setEditText(self, text):
####		'''Sets editText and updates the checkState of combo items'''
####		self.__debug(text)
####		sep = self.separator
####
####		# The combo has Status.name, but we want to set Status.code as the final value
####		# When user selects the combo view's text, the name is passed here,
####		# whereas code is passed when selecting a checkbox
####		# Dirty hack, I know
####		if text in self.values_by_name:
####			text = self.values_by_name[text].code
####		text = text.replace(sep+sep, sep) # avoid double
####		text = sep.join(sorted(set(text.split(self.separator))))
####		#prinxt text
####		#self.__debug(text)
####		#super(IconCheckBoxCombo, self).setEditText(text.replace(sep+sep, sep))
####		self.texts.append(text)
####		self.lineEdit().setText(text)



##	def on_changed(self, idx):
##		if idx == 0:
##			self.__debug("emit changed('')")
##			self.changed.emit('')
##		else:
##			self.__debug('emit changed(%s)' % self.values[idx].code)
##			self.changed.emit(self.values[idx].code)
##
##	def get_value(self, code=True):
##		self.__debug('') # who got here
##		status = self.values[self.currentIndex()]
##		if status==('',''):
##			return ''
##		return (status.name, status.code)[code]
##
##	def set_value(self, value, blockSignals=False):
##		self.blockSignals(blockSignals)
##		if not value:
##			qth.setValue(self, '')
##		else:
##			name = [x for x in self.values if (x!=('','') and x.name==value)]
##			code = [x for x in self.values if (x!=('','') and x.code==value)]
##			if name:
##				qth.setValue(self, name[0].name)
##			elif code:
##				qth.setValue(self, code[0].name)
##			else:
##				raise ValueError(value)
##		if blockSignals:
##			self.blockSignals(False)
##
##
##	def get_valuex(self, code=True, name=False):
##		self.__debug('')
##		if code and name:
##			raise ValueError('code and name')
##		status = self.values[self.currentIndex()]
##		if status == ('',''):
##			return None
##		if code or name:
##			return (status.name, status.code)[code]
##		return status


#def setup_status_combo(parent):




def demo():
	import qshot.icons2 as qicons
	['aiff', 'avi', 'csv', 'document', 'excel', 'exr', 'folder', 'folders',
	 'jpg', 'ma', 'mb', 'mov', 'nk', 'png', 'psd', 'py', 'pyc', 'rar', 'tga',
	 'tif', 'tree', 'wav', 'xls']



	class Entry(object):
		def __init__(self, code, name, icon):
			self.code = code
			self.name = name
			self.icon = icon

		def __getitem__(self, key):
			return self.__dict__[key]

		def __repr__(self):
			return "Entry(code='{code}', name='{name}')".format(**self.__dict__)


	ICONS = [
		Entry('wav', 'Audio file', qicons.filetypes.wav),
		Entry('jpg', 'Jpeg Image', qicons.filetypes.jpg),
		Entry('ma',  'Maya Ascii', qicons.filetypes.ma),
		Entry('psd', 'Photoshop Image', qicons.filetypes.psd),
		Entry('py',  'Python Script', qicons.filetypes.py),
	    Entry('rar', 'Rar Archive', qicons.filetypes.rar),
	    Entry('avi', 'Video (avi)', qicons.filetypes.avi),
		Entry('mov', 'Quicktime Movie', qicons.filetypes.mov)]

	from qshot.qgrid._dependencies.window3 import MainWindow
##	import qshot.config_tasks
##	steps = qshot.config_tasks.get_steps('Shot', 'solan')
##	statuses = qshot.config_tasks.get_statuses('Shot', 'solan', 'comp')


	class Demo(MainWindow):
		_app_id = ('x', 'y')
		def __init__(self, parent=None):
			super(Demo, self).__init__(parent)

		def setupUi(self, parent):
			widget = QtGui.QWidget()
			self.setCentralWidget(widget)

			verticalLayout = QtGui.QVBoxLayout(self)

			label1 = QtGui.QLabel('current value: ')
			verticalLayout.addWidget(label1)

			label2 = QtGui.QLabel('final value: ')
			verticalLayout.addWidget(label2)

			combo = IconCheckBoxCombo(widget, ICONS)
			#combo.setChecked(['baboon', 'aardvark'])
			verticalLayout.addWidget(combo)
			verticalLayout.addWidget(QtGui.QPushButton('anal'))

			def onFinished(values):
				#prinxt 'onFinished', values
				label2.setText('final value: ' + ', '.join([v.code for v in values]))

			def onCheckStateChanged(values):
				#prinxt 'onCheckStateChanged', values
				label1.setText('current value: ' + ', '.join([v.code for v in values]))

			combo.finishedEditing.connect(onFinished)
			combo.checkStateChanged.connect(onCheckStateChanged)

			#
			widget.setLayout(verticalLayout)
	Demo.launch(dark=True)

if __name__ == "__main__":
	demo()