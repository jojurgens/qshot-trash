# This stuff is being moved from Qshot, but is not in use yet
from __future__ import print_function, absolute_import
import os, sys

from . import _IN_QSHOT
from qshot.qsix import unicode

if 'maya' in sys.executable.lower() and not _IN_QSHOT:
	import qshot35 as qshot
	import qshot35.icons2 as qicons
	from qshot35.qt import QtGui, QtCore, Qt
	import qshot35.qt.qtwidgets as qtw
	import qshot35.qt.qtwidgets2 as qtw2
	import qshot35.qt.qthelpers as qth
	import qshot35.qt.window as qtwin
	import qshot35.loggers as loggers
else:
	import qshot
	import qshot.icons2 as qicons
	from qshot.qt import QtGui, QtCore, Qt
	import qshot.qt.qtwidgets as qtw
	import qshot.qt.qtwidgets2 as qtw2
	import qshot.qt.qthelpers as qth
	import qshot.qt.window as qtwin
	from qshot import loggers

from . import error_handling
from . import format_traceback
from . import helpers

def build_debug_button(what, parent, parentLayout):
	"""
	Create Qt buttons that can be added to any gui for Wing debug, reloading
	scripts and showing the log window."""
	if qshot._PY3:
		refresh = None
	else:
		from .refresh import refresh

	def raiseException(*x):
		raise OverflowError('Oh my GODD!')

	def _icon(filename):
		icondir = os.path.dirname(__file__) + '/icons/'
		icon = QtGui.QIcon()
		pixmap = QtGui.QPixmap(icondir+filename)
		icon.addPixmap(pixmap)
		return icon

	tips = {
		'wing': 'Connect to WingIde',
		'reload': ('Reload all scripts that have been changed since this program was started. '
				   'Please note that this quite often will not work, and may cause '
				   'errors that will require a restart'),
		'log': 'Show LogWindow. Logging must be enabled in qshot.logging',
		'tooltips': 'Debug: Show names of all gui widget as tooltips',
		'exception': 'Debug: Raise an exception, to test Rollbar integration'
	}
	icons = {
		'wing': _icon('WingIDE.png'),
		'reload': _icon('reload.png'),
		'log': _icon('logging.png'),
		'tooltips': qicons.icons.info_12.QIcon,
		'exception': qicons.icons.bug.QIcon
	}
	signal = {
		'wing': helpers.wing,
		'reload': refresh,
		'log': show_logwindow,
		'tooltips': lambda: qth.addWidgetToolTips(parent),
		'exception': raiseException
	}

	button = qtw.FlatHoverButt2(parent, icon=icons[what],
								flat=True, fixedSize=(30, 16),
								tip = tips[what],
								parentLayout = parentLayout,
								clicked = lambda: signal[what]())
	return button
makeDebugButton = build_debug_button

def build_reload_button(parent, parentLayout=None):
    return makeDebugButton('reload', parent, parentLayout)
makeReloadButton = build_reload_button

def build_wing_button(parent, parentLayout=None):
    return makeDebugButton('wing', parent, parentLayout)
makeWingButton = build_wing_button

def build_tooltip_button(parent, parentLayout):
	return makeDebugButton('tooltips', parent, parentLayout)
makeTooltipButton = build_tooltip_button

def build_logwindow_button(parent, parentLayout=None):
    return makeDebugButton('log', parent, parentLayout)
makeLogWindowButton = build_logwindow_button

def build_exception_button(parent, parentLayout=None):
	return build_debug_button('exception', parent, parentLayout)

def show_logwindow():
	try:
		import qshot_deploy
	except ImportError:
		sys.path.insert(0, r'C:\qvisten_pipeline\qshot') # fuck it
		import qshot_deploy
		sys.path.pop(0)
	os.startfile(qshot_deploy.SYS_PATH['logview'] + '/__main__.pyw')

def build_debugbar(parent, app=None):
	class DebugBar(QtGui.QFrame):
		def __init__(self, parent, app):
			super(DebugBar, self).__init__(parent)
			if app:
				self.app18 = qshot.connect_app2018(self, app)

			with qtw2.HBoxLayout(margins=0) as self.buttonLayout:
				##try:
				##	self.setLayout(self.buttonLayout)
				##except Exception as err:
				##	# Seems this only results in a warning in PyQt4, while it
				##   # raises an exception in PySide2
				##	print(repr(err)+'#93w092h')
				self.buttonLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
				                                            QtGui.QSizePolicy.Fixed))
				build_reload_button(self, self.buttonLayout)
				build_wing_button(self, self.buttonLayout)
				build_logwindow_button(self, self.buttonLayout)
				build_tooltip_button(self, self.buttonLayout)
				build_exception_button(self, self.buttonLayout)

				if app:
					qtw2.PushButton(self, fixedSize=(20,29), flat = True,
					                icon = qicons.actions.save_grey,
					                clicked = self.app18.preferences2018.save_preferences)
	return DebugBar(parent, app)

def showTracebackDialog(parent,
                        exception = None,
                        raise_exception = True,
                        title = '',
                        message = ''):
	"""
	Show a big and scary dialog to the user displaying a complete traceback
	and the exception text. Then re-raise the actual exception.
	"""
	# todo: Show a slightly more friendly gui, with traceback text hidden by default.
	exception = exception or sys.exc_info()[1]
	if not message:
		message = unicode('%s: %s' % (exception.__class__.__name__,
		                              unicode(exception)))

	text = format_traceback(exception)
	dlg = TracebackDialog(parent,
	                      title = title or exception.__class__.__name__,
	                      message = message,
	                      detailsText = '\n'.join(text)
	                      )
	dlg.resize(700, 350)
	dlg.show()

	if raise_exception:
		error_handling.raise_exception(exception)
	return dlg


class TracebackDialog(QtGui.QDialog):
	clicked = QtCore.pyqtSignal(str)

	def __init__(self, parent,
				 title = 'Error',
				 message = "I'm Angry Now",
				 detailsText = '',
				 buttons = None,
				 showOk = True,
				 showYes = False,
				 showCancel = True,
				 showDialog = True
				 ):
		import qshot.icons2 as qicons2
		from qshot.ui.angry_error_ui import Ui_Form

		if callable(parent):
			parent = parent()
		super(TracebackDialog, self).__init__(parent)

		self.setWindowModality(QtCore.Qt.ApplicationModal)
		self.resultText = ''
		self.resultCodes = {
			'Ok': QtGui.QDialogButtonBox.Ok,
			'Cancel': QtGui.QDialogButtonBox.Cancel,
			'Yes': QtGui.QDialogButtonBox.Yes,
		}

		self.gui = Ui_Form()
		self.gui.setupUi(self)
		self.gui.unicorn.setPixmap(qicons2.icons.rails_unicorn.getQPixmap())
		self.setWindowIcon(qicons2.icons.rails_unicorn.getQIcon())
		self.update(title, message, detailsText)

		if showOk and showCancel:
			self.gui.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel|QtGui.QDialogButtonBox.Ok)
		elif showYes and showCancel:
			self.gui.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel|QtGui.QDialogButtonBox.Yes)
		else:
			if showOk:
				self.gui.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Ok)
			elif showCancel:
				self.gui.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel)
			else:
				self.gui.buttonBox.hide()
			self.gui.buttonBox.setMaximumWidth(75)

		self.buttons = {}
		if buttons:
			layout = self.gui.buttonArea.layout()
			buttons.reverse()
			for label in buttons:
				self.buttons[label] = QtGui.QPushButton(label)
				self.gui.buttonArea.layout().insertWidget(1, self.buttons[label])
				self.buttons[label].clicked.connect(lambda *x: self.onClicked(label))
		if showDialog:
			self.show()

		self.gui.buttonBox.rejected.connect(lambda *x: self.onClicked('Cancel'))
		self.gui.buttonBox.accepted.connect(lambda *x: self.onClicked('OK'))
		self.gui.copyMessageButton.clicked.connect(self.copyMessage)

	def update(self, title, message, detailsText):
		self.setWindowTitle(title)
		self.gui.message.setText(message)
		if detailsText:
			self.gui.plainTextEdit.setPlainText(detailsText)
		else:
			self.gui.plainTextEdit.setPlainText('')

	def onClicked(self, what):
		self.resultText = what
		self.close()

	def copyMessage(self):
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(self.gui.plainTextEdit.toPlainText())


def make_debug_hotkeys(parent):
	from . import refresh, wing
	from qshot.qt import QtGui
	for hotkey, callback in [('Alt+R', refresh),
							 ('Alt+W', wing)]:
		action = QtGui.QAction(parent)
		action.setShortcut(hotkey)
		action.triggered.connect(callback)
		parent.addAction(action)


if __name__=='__main__':
	def foo():
		bar()
	def bar():
		abc()
	def abc():
		xyz()
	def xyz():
		this_will_fail_miserably()

	qapp = QtGui.QApplication([])
	widget = QtGui.QWidget()
	try:
		foo()
	except Exception as err:
		import traceback
		tb = traceback.extract_stack()
		print([x for x in tb])
		showTracebackDialog(widget, err, raise_exception=False)

	qapp.exec_()

