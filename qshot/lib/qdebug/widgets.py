import qshot.qt.settings._demo

if __name__=='__main__':
	import sys
	sys.path.insert(0, '../')
	from qdebug import widgets
	foo = qshot.qt.settings._demo._demo()
	from qshot.qt.QtGui import QApplication
	QApplication.instance().exec_()
	sys.exit(0)

from .qsix import unicode
import os, sys
import logging

from . import _USE_QSHOT4

if _USE_QSHOT4:
	import qshot4 as qshot
	import qshot4.icons2 as qicons
	from qshot4.qt import QtGui, QtCore, Qt
	import qshot4.qt.qtwidgets as qtw
	import qshot4.qt.qtwidgets2 as qtw2
	import qshot4.qt.qthelpers as qth
	import qshot4.qt.window as qtwindow
	import qshot4.loggers as loggers
else:
	import qshot
	import qshot.icons2 as qicons
	from qshot.qt import QtGui, QtCore, Qt
	import qshot.qt.qtwidgets as qtw
	import qshot.qt.qtwidgets2 as qtw2
	import qshot.qt.qthelpers as qth
	import qshot.qt.window2 as qtwindow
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

	button = qtw2.PushButton(
		parent,
		icon=icons[what],
		flat=True,
		flatHover=True,
		fixedSize=(30, 16),
		tip=tips[what],
		parentLayout=parentLayout,
		clicked=lambda: signal[what](),
	)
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

def show_logwindow(addSocketHandler=False, setLevel=None):
	from _qshot_bootstrap import _DEPLOY_ROOT
	scriptpath = (
		os.path.normpath(_DEPLOY_ROOT + '/packages/logview/__main__.pyw')
		if _DEPLOY_ROOT else r"C:\qvisten_pipeline\qshot\packages\logview\__main__.pyw"
	)

	from qshot import loggers
	if addSocketHandler:
		loggers.addSocketHandler()
	if setLevel:
		loggers.getLogger('qshot').setLevel(loggers.DEBUG)

	print('Execute ' + scriptpath)
	os.startfile(scriptpath)

def show_logmenu(parent=None):
	from  qshot import loggers
	menu = loggers.logLevelMenu(parent)
	pos= QtGui.QCursor.pos()
	menu.move(QtCore.QPoint(pos.x()-130, pos.y()-10))
	menu.exec_()

def build_debugbar(parent, app=None):
	class DebugBar(QtGui.QFrame):
		def __init__(self, parent, app):
			super(DebugBar, self).__init__(parent)
			if app:
				self.app18 = qshot.connect_app2018(self, app)

			with qtw2.HBoxLayout(margins=0) as self.buttonLayout:
				self.buttonLayout.addItem(
				    QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Fixed)
				)
				build_reload_button(self, self.buttonLayout)
				build_wing_button(self, self.buttonLayout)
				build_logwindow_button(self, self.buttonLayout)
				build_tooltip_button(self, self.buttonLayout)
				build_exception_button(self, self.buttonLayout)

				if app:
					qtw2.PushButton(
						self, fixedSize=(20, 29), flat=True,
						icon=qicons.actions.save_grey,
						clicked=self.app18.preferences2018.save_preferences,
					)
	return DebugBar(parent, app)

def showTracebackDialog(parent,
                        exception = None,
                        raise_exception = True,
                        title = '',
                        message = '',
                        width = 700,
                        height = 350,
                        exec_ = False):
	"""
	Show a big and scary dialog to the user displaying a complete traceback and the
	exception text. Then re-raise the actual exception if `raise_exception` is True.
	"""
	# todo: Show a slightly more friendly gui, with traceback text hidden by default.
	exception = exception or sys.exc_info()[1]
	if not message:
		message = unicode('%s: %s' % (exception.__class__.__name__,
		                              unicode(exception)))

	text = format_traceback(exception)
	dlg = TracebackDialog(
	    parent,
	    title = title or exception.__class__.__name__,
	    message = message,
	    detailsText = '\n'.join(text)
	)
	dlg.resize(width, height)
	if exec_:
		dlg.exec_()
	else:
		dlg.show()

	if raise_exception:
		error_handling.raise_exception(exception)
	if not exec_:
		return dlg


class TracebackDialog(QtGui.QDialog):
	clicked = QtCore.pyqtSignal(str)

	def __init__(
	         self, parent,
	         title = 'Error',
	         message = "I'm Angry Now",
	         detailsText = '',
	         buttons = None,
	         showOk = True,
	         showYes = False,
	         showCancel = True,
	         showDialog = True,
	         courier = False
	    ):
		import qshot.icons2 as qicons2
		from qshot.gui.ui.angry_error_ui import Ui_Form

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
		if courier:
			# Not working?
			font = QtGui.QFont()
			font.setFamily("Courier New")
			self.gui.plainTextEdit.setFont(font)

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
	                         ('Alt+W', wing),
	                         ('Alt+L', lambda *x: show_logmenu(parent))]:
		action = QtGui.QAction(parent)
		action.setShortcut(hotkey)
		action.triggered.connect(callback)
		parent.addAction(action)


def _demo():
	def _foo():
		_bar()
	def _bar():
		_abc()
	def _abc():
		_xyz()
	def _xyz():
		MISERABLE_FAILURE()

	qapp = QtGui.QApplication([])
	widget = QtGui.QWidget()
	try:
		_foo()
	except Exception as err:
		import traceback
		tb = traceback.extract_stack()
		print([x for x in tb])
		dlg = showTracebackDialog(widget, err, raise_exception=False)
	qapp.exec_()


