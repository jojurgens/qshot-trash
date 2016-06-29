import sys
from qshot.qt import QtGui, QtCore, Qt, _QtCore, set_windows_app_id
import qshot.qt.qthelpers as qth
import qshot.loggers as _loggers
import qshot.icons2 as qicons
import qshot.qt.tank.screen_grab as screen_grab
import qshot.ui.screengrab_dialog_ui

MAYA = 'maya' in sys.executable
_LOGNAME = _loggers.get_logname(__file__)


def CRASH(x):
	pass # print x

class ScreenGrabDialog(QtGui.QDialog):
	grabbedImages = QtCore.Signal(list)
	_saveFile = None
	def __init__(self, parent,
	             restrict_1_1 = False,
	             restrict_16_9 = False,
	             saveFile = True,
	             showTextEdit = False,
	             showAspectRationCheckBoxes=True):
		super(ScreenGrabDialog, self).__init__(parent)
		CRASH('ScreenGrabDialog 1')
		set_windows_app_id('ScreenGrab')
		self._images = []
		self._restrict_1_1  = restrict_1_1
		self._restrict_16_9 = restrict_16_9
		self.__class__._saveFile = saveFile

		self._gui = qshot.ui.screengrab_dialog_ui.Ui_Dialog()
		self._gui.setupUi(self)
		if not hasattr(self._gui, '_pyside_hack'):
			raise Exception(('self.buttonBox.accepted.connect(lambda: Dialog.accept())'
			                 'self.buttonBox.rejected.connect(lambda: Dialog.accept())'))
		if not showAspectRationCheckBoxes:
			for k, widget in self._gui.__dict__.items():
				if k.startswith('aspect_'):
					widget.hide()
		else:
			self._gui.aspect_help.hide()
		if not showTextEdit:
			self._gui.commit_message.hide()
			self._gui.commit_label.hide()
			self.resize(284, 226)
		else:
			self.resize(533, 226)

		# 16:9 (will reimplement free ratio, and add 1:1)
		#self._gui.screenGrabButton.setFixedSize(242, 132)
		qth.setValue2(self._gui.checkBox_saveFile, saveFile)
		def setSaveFile(*x):
			self.__class__._saveFile = self._gui.checkBox_saveFile.isChecked()
		self._gui.checkBox_saveFile.clicked.connect(setSaveFile)
		self._gui.screenGrabButton.enterKeyPressed.connect(self.accept)
		self._gui.screenGrabButton.grabbedImage.connect(self._onCapture)

	def capture(self):
		CRASH('ScreenGrabDialog.capture 1')
		self._gui.screenGrabButton.capture()
		CRASH('ScreenGrabDialog.capture 2')

	def _onCapture(self, filepath):
		CRASH('ScreenGrabDialog.capture 1')
		self._images.append(filepath)

	def accept(self):
		CRASH('ScreenGrabDialog.accept 1')
		self.grabbedImages.emit(self._images)
		CRASH('ScreenGrabDialog.accept 2')
		super(ScreenGrabDialog, self).accept()
		CRASH('ScreenGrabDialog.accept 3')

	def reject(self):
		CRASH('ScreenGrabDialog.reject 1')
		from qshot import Path
		for f in self._images:
			try:
				CRASH('ScreenGrabDialog.reject 2')
				Path(f).remove()
				CRASH('ScreenGrabDialog.reject 3')
			except Exception as err:
				print 'Error 349389:',repr(err)
		CRASH('ScreenGrabDialog.reject 4')
		super(ScreenGrabDialog, self).reject()

	def resizeEvent(self, event):
		print self.width(), self.height()


class SaveSnapShotDialog(ScreenGrabDialog):
	ok = QtCore.Signal(str, str, bool)
	__log = _loggers.register_logger(_LOGNAME+'.SaveSnapShotDialog')

	def __init__(self, parent,
	             restrict_1_1 = False,
	             restrict_16_9 = False,
	             hideParent = False,
	             message = '',
	             windowTitle = 'Save Snapshot'):
		self.__log.debug('')
		CRASH('SaveSnapShotDialog 1')
		super(SaveSnapShotDialog, self).__init__(parent,  restrict_1_1,
		                                         restrict_16_9, showTextEdit=True)
		CRASH('SaveSnapShotDialog 4')
		self._hideParent = hideParent
		self.setWindowTitle(windowTitle + ' [%s]' \
		                    % hex(id(self)).upper().replace('X', 'x'))
		self.setWindowIcon(qicons.actions.save_grey.QIcon)
		CRASH('SaveSnapShotDialog 5')

		self._gui.commit_message.setPlainText(message)
		CRASH('SaveSnapShotDialog 6')
		self._gui.commit_message.setFocus()
		CRASH('SaveSnapShotDialog 7')


	def grabImage(self):
		self.__log.debug('')
		CRASH('SaveSnapShotDialog.grabImage 1')
		if MAYA:
			import qshot.programs.maya.gui as mayagui
			CRASH('SaveSnapShotDialog.grabImage 1')
			self.pixmap = mayagui.grabWindow()
			CRASH('SaveSnapShotDialog.grabImage 2')
		else:
			CRASH('SaveSnapShotDialog.grabImage 3')
			winId = QtGui.QApplication.instance().desktop().winId()
			CRASH('SaveSnapShotDialog.grabImage 4')
			self.pixmap = QtGui.QPixmap.grabWindow(winId)
			CRASH('SaveSnapShotDialog.grabImage 5')
		self._gui.screenGrabButton.setImage(self.pixmap)


	def accept(self):
		self.__log.debug('')
		filepath = ''
		if self._images:
			CRASH('SaveSnapShotDialog.accept 1')
			self.grabbedImages.emit(self._images)
			CRASH('SaveSnapShotDialog.accept 2')
			filepath = str(self._images[-1])
			CRASH('SaveSnapShotDialog.accept 3')
			self.ok.emit(self._gui.commit_message.toPlainText(), self._images[-1],
			             self._gui.checkBox_saveFile.isChecked())
			CRASH('SaveSnapShotDialog.accept 4')
		elif self.pixmap:
			tempfile = Path().tempfile(suffix='.png')
			self.pixmap.save(tempfile, 'png')
			filepath = tempfile.str
			#tempfile.startfile()
			self.ok.emit(self._gui.commit_message.toPlainText(), filepath,
			             self._gui.checkBox_saveFile.isChecked())
		else:
			self.ok.emit(self._gui.commit_message.toPlainText(), '',
			             self._gui.checkBox_saveFile.isChecked())

		QtGui.QDialog.accept(self)


	def reject(self):
		self.__log.debug('')
		if self._hideParent:
			self.parent().setWindowOpacity(100)
		super(SaveSnapShotDialog, self).reject()

"""
import pymel.all as p
p.mel.source("S:/pipeline/qscripts/qScripts_beta/qscripts/apps/maya-packages/svn_integration/_dependencies.mel")
p.mel.source("S:/pipeline/qscripts/qScripts_beta/qscripts/apps/maya-packages/svn_integration/svnInit.mel")
p.mel.source("S:/pipeline/qscripts/qScripts_beta/qscripts/apps/maya-packages/svn_integration/svnSave.mel")

import qshot.apps.published.actions as ac
reload(ac)

def dialogCallback(files):
	print files[-1]

ac.showSnapshotDialog(None, "sdksjdkjskdjksdjk", dialogCallback)
"""


def showSnapshotDialog(parent, message='', callback=None):
	if MAYA and not parent:
		parent = mayaWindow()
	dlg = SaveSnapShotDialog(parent, restrict_16_9=True, message=message)
	dlg.grabImage()
	dlg.show()
	if callback:
		dlg.grabbedImages.connect(lambda x: callback(x))
	return dlg

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	w = showSnapshotDialog(None)
	qapp.exec_()