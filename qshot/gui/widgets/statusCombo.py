"""
`qshot.qt.widgets.checkboxCombo.CheckBoxCombo`
is only used by
`qshot.gui.widgets.statusCombo.IconCheckBoxCombo`.
But `IconCheckBoxCombo` is used by...
 * `qshot.entities.assetfile.page.assetfile_toolbar.GalleryStatusCombo`
 * `qshot.apps.taskstatus.gui.ToolBar`
 * `qshot.gui.sidebar.sidebar_taskfilters.StatusCombo`
 * `qshot.entities.version.page.version_toolbar.ToolBar.addStepCombo()`

Meanwhile, `qshot.qt.widgets.checkBoxCombo2015.CheckBoxCombo2015` is used by
 * candidate_toolbar
 * `qshot.gui.sidebar.sidebar_comborow.ClearableComboWidget`

ClearableComboWidget is used by shot sidebar and a bunch of sidebars that inherit from this.

This is all quite a mess, which we WILL clean up in due time - I promise
"""

from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.widgets.checkBoxCombo as checkBoxCombo

import qshot.loggers2
_LOGNAME = qshot.loggers2.getLogName(__file__)

class IconLineEdit(QtGui.QLineEdit):
	clicked = QtCore.pyqtSignal()
	_log = qshot.loggers2.getLogger(_LOGNAME+'.IconLineEdit')

	def __init__(self, parent, values, objectName2018, separator=' ',
	             showText=True, showCode=False):
		"""
		{'objectName2018': '/lineEdit', 'parent': None, 'separator': ' ', 'showText': True,
		'values': ['',
		             {'code': 'wav', 'name': 'Audio file', 'icon': Icon(u'c:\\qvisten_pipeline\\qshot-dev\\icons\\fileicons\\ext\\wav.png')},
		             {'code': 'jpg', 'name': 'Jpeg Image', 'icon': Icon(u'c:\\qvisten_pipeline\\qshot-dev\\icons\\fileicons\\ext\\jpg.png')},
		             {'code': 'ma', 'name': 'Maya Ascii', 'icon': Icon(u'c:\\qvisten_pipeline\\qshot-dev\\icons\\fileicons\\ext\\ma.png')},
		             {'code': 'psd', 'name': 'Photoshop Image', 'icon': Icon(u'c:\\qvisten_pipeline\\qshot-dev\\icons\\fileicons\\ext\\psd.png')}
					 ]}

		"""
		self._log.nag('')
		super(IconLineEdit, self).__init__(parent)
		self.values = values
		self.separator = separator
		self.showText = showText
		self.showCode = showCode
		self.WHY_DOESNT_FIRST_CLICK_WORK = ''
		self.MOUSE_WAS_JUST_PRESSED = False
		self.setFocusPolicy(Qt.NoFocus)
		self.setObjectName(objectName2018)

	def setEditText(self, x):
		self._log.debug(x)
		super(IconLineEdit, self).setEditText(x)

	def setText(self, text):
		self._log.nag(text)
		if hasattr(self, 'WHY_DOESNT_FIRST_CLICK_WORK'):
			self.WHY_DOESNT_FIRST_CLICK_WORK = text
		super(IconLineEdit, self).setText(text)

	def paintEvent(self, event=None):
		if self.showText or not self.values:
			# Only call super if we WANT to show the text, and NOT the icons
			super(IconLineEdit, self).paintEvent(event)
			return
		text = self.text()
		if not text and getattr(self, 'WHY_DOESNT_FIRST_CLICK_WORK'):
			text = self.WHY_DOESNT_FIRST_CLICK_WORK
		textList = [s.strip() for s in text.split(self.separator) if s.strip()]
		icons = []
		painter = QtGui.QPainter(self)
		i = 0

		icon_width = 18
		while self.width()<len(textList)*icon_width:
			if icon_width == 1:
				break
			icon_width -= 1

		paintingIcon = False
		entries = dict((d['code'], d) for d in self.values if d)

		for s in textList:
			entry = entries.get(s)
			if entry and entry['icon']:
				painter.drawPixmap(2 + (icon_width*i), 1, entry['icon'].getQPixmap())
				paintingIcon = True
				i += 1

		if self.showText and len(textList)==1:
			if self.showCode:
				displayText = text
			else:
				displayText = entries.get(text, {}).get('name')
				if not displayText:
					displayText = text
			xPos = icon_width + 2 if paintingIcon else 0
			painter.drawText(QtCore.QRect(2 + xPos, 1, 222,222),
			                 Qt.AlignLeft|Qt.AlignTop,  displayText)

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
		self.showText = False # huh?


class IconCheckBoxCombo(checkBoxCombo.CheckBoxCombo):
	__debug = qshot.loggers2.getLogger(__name__+'.IconCheckBoxCombo').debug

	def __init__(self, parent, values=None, objectName2018='', separator=None,
	             showText=True, showCode=False):
		self.DATA = []
		super(IconCheckBoxCombo, self).__init__(parent, values, separator,
		                                        objectName2018=objectName2018)
		self.setEditable(True)
		if not separator is None:
			self.separator = separator
		self.setLineEdit(IconLineEdit(self, values, objectName2018+'/lineEdit',
		                              self.separator, showText, showCode))
		self.lineEdit().clicked.connect(self.showPopup)

	def mouseReleaseEvent(self,event):
		event.ignore()
		super(IconCheckBoxCombo, self).mouseReleaseEvent(event)

	def wheelEvent(self, event):
		'''Swallow scroll events'''
		event.ignore()


class StepCombo(IconCheckBoxCombo):
	def populate(self, entity_type, project, playableOnly=True, blockSignals=False):
		import qshot.config.tasks as config_tasks
		steps = config_tasks.get_steps(entity_type, project, playable=playableOnly)
		self._addCheckableComboItems(steps, blockSignals=blockSignals)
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
		{'code': 'wav', 'name': 'Audio file',      'icon': qicons.filetypes.wav},
		{'code': 'jpg', 'name': 'Jpeg Image',      'icon': qicons.filetypes.jpg},
		{'code': 'ma',  'name': 'Maya Ascii',      'icon': qicons.filetypes.ma},
		{'code': 'psd', 'name': 'Photoshop Image', 'icon': qicons.filetypes.psd},
		{'code': 'py',  'name': 'Python Script',   'icon': qicons.filetypes.py},
	    {'code': 'rar', 'name': 'Rar Archive',     'icon': qicons.filetypes.rar},
	    {'code': 'avi', 'name': 'Video (avi}',     'icon': qicons.filetypes.avi},
		{'code': 'mov', 'name': 'Quicktime Movie', 'icon': qicons.filetypes.mov}]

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
			combo._setCheckboxComboValues(['ma', 'jpg'], True, False)
			verticalLayout.addWidget(combo)
			verticalLayout.addWidget(QtGui.QPushButton('anal'))

			def onFinished(values):
				label2.setText('final value: ' + ', '.join([x['code'] for x in values]))

			def onCheckStateChanged(values):
				#label1.setText('current value: ' + ', '.join([v['code'] for v in values]))
				label1.setText('current value: ' + ', '.join(values))

			combo.finishedEditing.connect(onFinished)
			combo.checkStateChanged.connect(onCheckStateChanged)

			#
			widget.setLayout(verticalLayout)
	Demo.launch(dark=True)

if __name__ == "__main__":
	#from qshot.icons2 import Icon
	#app = QtGui.QApplication([])
	#args = {'objectName2018': '/lineEdit', 'parent': None,
	#        'values': ['',
	#                     {'code': 'wav', 'name': 'Audio file', 'icon': Icon('c:/qvisten_pipeline/qshot-dev/icons/fileicons/ext/wav.png')},
	#                     {'code': 'jpg', 'name': 'Jpeg Image', 'icon': Icon('c:/qvisten_pipeline/qshot-dev/icons/fileicons/ext/jpg.png')},
	#                     {'code': 'ma', 'name': 'Maya Ascii', 'icon': Icon('c:/qvisten_pipeline/qshot-dev/icons/fileicons/ext/ma.png')},
	#                     {'code': 'psd', 'name': 'Photoshop Image', 'icon': Icon('c:/qvisten_pipeline/qshot-dev/icons/fileicons/ext/psd.png')}
	#                     ]}
	#line = IconLineEdit(**args)
	#line.setText('Audio file')
	#line.show()
	#combo =
	#app.exec_()
	demo()
