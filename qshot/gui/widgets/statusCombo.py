from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.widgets.checkBoxCombo as checkBoxCombo

##steps = config_tasks.get_steps('Shot', 'solan')
##statuses = config_tasks.get_statuses('Shot', 'solan', 'comp')

import qshot.loggers2
_LOGNAME = qshot.loggers2.getLogName(__file__)

class IconLineEdit(QtGui.QLineEdit):
	clicked = QtCore.pyqtSignal()
	_log = qshot.loggers2.getLogger(_LOGNAME+'.IconLineEdit')

	def __init__(self, parent, statuses, separator):
		self._log.nag('')
		super(IconLineEdit, self).__init__(parent)
		self.values = statuses
		self.separator = separator
		self.showText = False
		self.WHY_DOESNT_FIRST_CLICK_WORK = ''
		self.MOUSE_WAS_JUST_PRESSED = False
		self.setFocusPolicy(Qt.NoFocus)

	def setEditText(self, x):
		self._log.debug(x)
		super(IconLineEdit, self).setEditText(x)

	def setText(self, text):
		self._log.nag(text)
		if hasattr(self, 'WHY_DOESNT_FIRST_CLICK_WORK'):
			self.WHY_DOESNT_FIRST_CLICK_WORK = text
		super(IconLineEdit, self).setText(text)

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
			statuses = [s.strip() for s in text.split(self.separator)]
			icons = []
			painter = QtGui.QPainter(self)
			i = 0

			icon_width = 18
			while self.width()<len(statuses)*icon_width:
				if icon_width == 1:
					break
				icon_width -= 1

			for s in statuses:
				if s:
					status = dict((d.code, d) for d in self.values if d).get(s)
					if status and status.icon:
						painter.drawPixmap((icon_width*i), 1, status.icon.getQPixmap())
						i += 1

	def mousePressEvent(self,event):
		'''If combo.singleClickExpand, opens the combo view the moment the user
		clicks the lineEdit.'''
		self._log.debug('')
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

	def mouseReleaseEvent(self,event):
		self._log.debug('')
		event.ignore()
		super(IconLineEdit, self).mouseReleaseEvent(event)

	def focusOutEvent(self,event):
		# what the hell is this good for
		self._log.debug('')
		self.showText = False # haahaha
		print 'IconLineEdit -  ignore focusOutEvent'
		return
		##super(IconLineEdit, self).focusOutEvent(event)


class IconCheckBoxCombo(checkBoxCombo.CheckBoxCombo):
	__debug = qshot.loggers2.getLogger(
	    'qshot.gui.widgets.IconCheckBoxCombo.widgets.IconCheckBoxCombo').debug

	def __init__(self, parent, values=None, objectName2018=''):
		self.DATA = []
		super(IconCheckBoxCombo, self).__init__(parent, values,
		                                        objectName2018=objectName2018)

		self.setEditable(True)
		self.setLineEdit(IconLineEdit(self, values, self.separator))
		self.lineEdit().clicked.connect(self.showPopup)

	def mouseReleaseEvent(self,event):
		print 'IconCheckBoxCombo mouseReleaseEvent'
		self._log.debug('')
		event.ignore()
		super(IconCheckBoxCombo, self).mouseReleaseEvent(event)

	def wheelEvent(self, event):
		'''Swallow scroll events'''
		self._log.debug('Swallow scroll')
		print 'Swallow scroll', self.view().isVisible()
		event.ignore()


class StepCombo(IconCheckBoxCombo):
	class Bobby:
		silly_billy = True
		def __init__(self, data):
			self.__dict__ = data
			#self.checkBox = False

		def __getitem__(self, key):
			return self.__dict__[key]
		def __getstate__(self):
			qshot.RAISE_HELL('Pickle Bobby')
			return self.code

	def populate(self, entity_type, project, playableOnly=True):
		import qshot.config.tasks as config_tasks
		steps = config_tasks.get_steps(entity_type, project, playable=playableOnly)
		steps = map(self.Bobby, [x.__dict__ for x in steps])
		self.DATA = steps
		self.addItems()
		self.lineEdit().values = steps
	_populateStepCombo = populate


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
	    '',
	    #'Nada',
	    #{'name':'Cheeseburger', 'icon': qicons.filetypes.wav},
		Entry('wav', 'Audio file', qicons.filetypes.wav),
		Entry('jpg', 'Jpeg Image', qicons.filetypes.jpg),
		Entry('ma',  'Maya Ascii', qicons.filetypes.ma),
		Entry('psd', 'Photoshop Image', qicons.filetypes.psd),
		Entry('py',  'Python Script', qicons.filetypes.py),
	    Entry('rar', 'Rar Archive', qicons.filetypes.rar),
	    Entry('avi', 'Video (avi)', qicons.filetypes.avi),
		Entry('mov', 'Quicktime Movie', qicons.filetypes.mov)]

	from qshot.qt.window import MainWindow
##	import config_tasks
##	steps = config_tasks.get_steps('Shot', 'solan')
##	statuses = config_tasks.get_statuses('Shot', 'solan', 'comp')


	class Demo(MainWindow):
		_app_id = ('x', 'y')
		def __init__(self, parent):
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
			# setting values still unspported when passing strings
			combo.setValues3(['ma', 'jpg'], True, False)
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
