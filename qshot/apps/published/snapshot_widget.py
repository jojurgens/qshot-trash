import sys
from qshot import Path
from qshot.qt import QtGui, QtCore, Qt,  set_windows_app_id
import qshot.qt.qthelpers as qth
import qshot.loggers as _loggers
import qshot.icons2 as qicons
import qshot.qt.tank.screen_grab as screen_grab
import qshot.ui.screengrab_dialog_ui
##__crashprint = qshot.crashprint

MAYA = 'maya' in sys.executable
_LOGNAME = _loggers.get_logname(__file__)



class ScreenGrabDialog(QtGui.QDialog):
	grabbedImages = QtCore.Signal(list)
	_saveFile = None
	__log = _loggers.register_logger(_LOGNAME+'.ScreenGrabDialog')
	def __init__(self, parent,
	             restrict_1_1 = False,
	             restrict_16_9 = False,
	             saveFile = True,
	             showTextEdit = False,
	             showAspectRationCheckBoxes=True):
		self.__log.debug('')
		super(ScreenGrabDialog, self).__init__(parent)
		##__crashprint('qload_thumbnail', 'ScreenGrabDialog 1')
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
		##__crashprint('qload_thumbnail', 'ScreenGrabDialog.capture 1')
		self.__log.debug('')
		self._gui.screenGrabButton.capture()
		##__crashprint('qload_thumbnail', 'ScreenGrabDialog.capture 2')

	def _onCapture(self, filepath):
		##__crashprint('qload_thumbnail', 'ScreenGrabDialog.capture 1')
		self.__log.debug('')
		self._images.append(filepath)

	def accept(self):
		##__crashprint('qload_thumbnail', 'ScreenGrabDialog.accept 1')
		self.__log.debug('')
		self.grabbedImages.emit(self._images)
		##__crashprint('qload_thumbnail', 'ScreenGrabDialog.accept 2')
		super(ScreenGrabDialog, self).accept()
		##__crashprint('qload_thumbnail', 'ScreenGrabDialog.accept 3')

	def reject(self):
		##__crashprint('qload_thumbnail', 'ScreenGrabDialog.reject 1')
		self.__log.debug('')
		for f in self._images:
			try:
				##__crashprint('qload_thumbnail', 'ScreenGrabDialog.reject 2')
				Path(f).remove()
				##__crashprint('qload_thumbnail', 'ScreenGrabDialog.reject 3')
			except Exception as err:
				print 'Error 349389:',repr(err)
		##__crashprint('qload_thumbnail', 'ScreenGrabDialog.reject 4')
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
	             windowTitle = 'Save Snapshot',
	             screenGrab = False):
		self.__log.debug('')
		self._screenGrab = screenGrab
		self._snapfile = None
		##__crashprint('qload_thumbnail', 'SaveSnapShotDialog 1')
		super(SaveSnapShotDialog, self).__init__(parent,  restrict_1_1,
		                                         restrict_16_9, showTextEdit=True)
		##__crashprint('qload_thumbnail', 'SaveSnapShotDialog 4')
		self._hideParent = hideParent
		self.setWindowTitle(windowTitle + ' [%s]' \
		                    % hex(id(self)).upper().replace('X', 'x'))
		self.setWindowIcon(qicons.actions.save_grey.QIcon)
		##__crashprint('qload_thumbnail', 'SaveSnapShotDialog 5')

		self._gui.commit_message.setPlainText(message)
		##__crashprint('qload_thumbnail', 'SaveSnapShotDialog 6')
		self._gui.commit_message.setFocus()
		##__crashprint('qload_thumbnail', 'SaveSnapShotDialog 7')


	def grabImage(self, step='', screengrab=False):
		self.__log.debug('')
		##__crashprint('qload_thumbnail', 'SaveSnapShotDialog.grabImage 1')
		if MAYA:
			if screengrab:
				import qshot.programs.maya.gui as mayagui
				##__crashprint('qload_thumbnail', 'SaveSnapShotDialog.grabImage 1')
				self.pixmap = mayagui.grabWindow()
				##__crashprint('qload_thumbnail', 'SaveSnapShotDialog.grabImage 2')
			else:
				import publish_scratch
				reload(publish_scratch)
				self._snapfile = publish_scratch.snap(step)
				self.pixmap = QtGui.QPixmap(self._snapfile)
		else:
			##__crashprint('qload_thumbnail', 'SaveSnapShotDialog.grabImage 3')
			winId = QtGui.QApplication.instance().desktop().winId()
			##__crashprint('qload_thumbnail', 'SaveSnapShotDialog.grabImage 4')
			self.pixmap = QtGui.QPixmap.grabWindow(winId)
			##__crashprint('qload_thumbnail', 'SaveSnapShotDialog.grabImage 5')
		self._gui.screenGrabButton.setImage(self.pixmap)


	def accept(self):
		self.__log.debug('')
		filepath = ''
		if self._images:
			# Not sure if this is ever called
			##__crashprint('qload_thumbnail', 'SaveSnapShotDialog.accept 1')
			self.grabbedImages.emit(self._images)
			##__crashprint('qload_thumbnail', 'SaveSnapShotDialog.accept 2')
			filepath = str(self._images[-1])
			##__crashprint('qload_thumbnail', 'SaveSnapShotDialog.accept 3')
			self.ok.emit(self._gui.commit_message.toPlainText(), self._images[-1],
			             self._gui.checkBox_saveFile.isChecked())
			##__crashprint('qload_thumbnail', 'SaveSnapShotDialog.accept 4')
		elif self._snapfile:
			# capture.snap() image has already been saved to file
			# Todo: Maybe just create QPixMap from clipboard
			self.ok.emit(self._gui.commit_message.toPlainText(),
			             self._snapfile,
			             self._gui.checkBox_saveFile.isChecked())
		elif self.pixmap:
			# Shotgun screengrab only stores image as pixmap, so it needs to be saved first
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
		if self._hideParent and self.parent():
			self.parent().setWindowOpacity(100)
		super(SaveSnapShotDialog, self).reject()

"""
import pymel.all as p
p.mel.source("S:/pipeline/qscripts/qScripts_beta/qscripts/apps/maya-packages/svn_integration/_dependencies.mel")
p.mel.source("S:/pipeline/qscripts/qScripts_beta/qscripts/apps/maya-packages/svn_integration/svnInit.mel")
p.mel.source("S:/pipeline/qscripts/qScripts_beta/qscripts/apps/maya-packages/svn_integration/svnSave.mel")

import qshot.apps.published.actions as ac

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