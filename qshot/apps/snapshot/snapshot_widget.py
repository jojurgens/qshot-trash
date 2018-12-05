import time, sys
from qshot import Path
from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id
import qshot.qt.qthelpers as qth
import qshot.loggers as _loggers
import qshot.icons2 as qicons
import qshot.qt.tank.screen_grab as screen_grab
from qshot.apps.snapshot._debug import GlobalTimer

MAYA = 'maya' in sys.executable
_LOGNAME = _loggers.get_logname(__file__)


class ScreenGrabDialog(QtGui.QDialog): # inherited by SaveSnapShotDialog
	grabbedImages = QtCore.Signal(list)
	_saveFile = None
	__log = _loggers.register_logger(_LOGNAME+'.ScreenGrabDialog')
	def __init__(self, parent,
	             restrict_1_1 = False,
	             restrict_16_9 = False,
	             saveFile = True,
	             showTextEdit = False,
	             showAspectRatioCheckBoxes=True):
		self.__log.debug('')
		super(ScreenGrabDialog, self).__init__(parent)
		##__crashprint('qload_thumbnail', 'ScreenGrabDialog 1')
		set_windows_app_id('ScreenGrab')
		self._images = []
		self._restrict_1_1  = restrict_1_1
		self._restrict_16_9 = restrict_16_9
		self.__class__._saveFile = saveFile

		self.build(showAspectRatioCheckBoxes, showTextEdit, saveFile)

	def build(self, showAspectRatioCheckBoxes, showTextEdit, saveFile):
		import qshot.apps.snapshot.ui.snapshot_dialog_ui as ui # avoid circular import
		self._gui = ui.Ui_Dialog()
		self._gui.setupUi(self)
##		if not hasattr(self._gui, '_pyside_hack'):
##			raise Exception(('self.buttonBox.accepted.connect(lambda: Dialog.accept())'
##			                 'self.buttonBox.rejected.connect(lambda: Dialog.accept())'))
		if not showAspectRatioCheckBoxes:
			for k, widget in self._gui.__dict__.items():
				if k.startswith('aspect_'):
					widget.hide()

		if not showTextEdit:
			self._gui.commit_message.hide()
			self._gui.commit_label.hide()
			self.resize(284, 226)
		else:
			self.resize(533, 226)

		# 16:9 (will reimplement free ratio, and add 1:1)
		#self._gui.screenGrabButton.setFixedSize(242, 132)
##		qth.setValue2(self._gui.checkBox_saveFile, saveFile)
##		def setSaveFile(*x):
##			self.__class__._saveFile = self._gui.checkBox_saveFile.isChecked()
##		self._gui.checkBox_saveFile.clicked.connect(setSaveFile)
		self._gui.screenGrabButton.enterKeyPressed.connect(self.accept)
		self._gui.screenGrabButton.grabbedImage.connect(self._onCapture)
		self._gui.commit_message.enterKeyPressed.connect(self.accept)
		def showHelp():
			import webbrowser
			webbrowser.open_new_tab('https://sites.google.com/a/qvisten.no/qwiki/maya/qload-snapshot')
		self._gui.helpButton.clicked.connect(showHelp)
		self._gui.helpButton.setIcon(qicons.icons.questionmark.QIcon)
##	def capture(self):
##		##__crashprint('qload_thumbnail', 'ScreenGrabDialog.capture 1')
##		self.__log.debug('')
##		self._gui.screenGrabButton.capture()
##		##__crashprint('qload_thumbnail', 'ScreenGrabDialog.capture 2')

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
	# instanced by _SnapShot_Register_base._show_thumbnail_dialog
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
		import qshot.apps.published.actions as x; x._SnapShot_Register_base._show_thumbnail_dialog # IDE helper
		self._timer = GlobalTimer('SaveSnapShotDialog')
		self._screenGrab = screenGrab
		self._snapfile = None
		##__crashprint('qload_thumbnail', 'SaveSnapShotDialog 1')
		super(SaveSnapShotDialog, self).__init__(parent,  restrict_1_1,
		                                         restrict_16_9, showTextEdit=True)

		# Reroute the clicked > capture signal/slot through this class. Using
		# self._gui.screenGrabButton.capture() would have been enough, but I keep
		# forgetting how the screengrab widget works, so just making it possible
		# to set a breakpoint here
		# 2018-09-14: No idea what this is for, and if it's still needed
		try:
			self._gui.screenGrabButton.clicked.disconnect()
		except RuntimeError as err:
			self.__log.error(repr(err))
		self._gui.screenGrabButton.clicked.connect(self.buttonCapture)
		##self._gui.screenGrabButton.startGrab.connect(self.startButtonCapture)
		self._gui.screenGrabButton.endGrab.connect(self.endButtonCapture)

		##__crashprint('qload_thumbnail', 'SaveSnapShotDialog 4')
		self._hideParent = hideParent
		self.setWindowTitle(windowTitle)
		self.setWindowIcon(qicons.actions.save_grey.QIcon)
		##__crashprint('qload_thumbnail', 'SaveSnapShotDialog 5')

		self._gui.commit_message.setPlainText(message)
		##__crashprint('qload_thumbnail', 'SaveSnapShotDialog 6')
		self._gui.commit_message.setFocus()
		##__crashprint('qload_thumbnail', 'SaveSnapShotDialog 7')


	def buttonCapture(self):
		"""Show the SG screengrab widget."""
		self.setWindowOpacity(0)
		self.hide() # window opacity? Hide Maya stuff?

		aspect = ('1' if self._gui.aspect_1_1.isChecked()\
		          else ('16:9' if self._gui.aspect_16_9.isChecked() else ''))
		self._gui.screenGrabButton.capture(aspect)

##	def startButtonCapture(self):
##		# window opacity? Hide Maya stuff?
##		self.hide()
##
	def endButtonCapture(self):
		self.setWindowOpacity(100)
		self.show()

	def grabImage(self, step='', fancyScreenGrab=False):
		"""Default capture method: just grab a picture of the desktop or Maya
		ViewPort. This is not the same as the buttonCapture() method, which will
		show a semi-transparent widget with cross hairs overlayed over the desktop."""

		self.__log.debug('')
		##__crashprint('qload_thumbnail', 'SaveSnapShotDialog.grabImage 1')
		if MAYA: # todo: these different snap shot alternatives should be hooks or whatever
			if not fancyScreenGrab:
				# Just do a Qt grab of the main Maya window
				import qshot.programs.maya.gui as mayagui
				##__crashprint('qload_thumbnail', 'SaveSnapShotDialog.grabImage 1')
				self.pixmap = mayagui.grabWindow()
				##__crashprint('qload_thumbnail', 'SaveSnapShotDialog.grabImage 2')
			else:
				# Use playblast to create screengrab
				import qshot.apps.snapshot.screengrab as screengrab
				tm = time.time()
				self._snapfile = screengrab.screengrab(step=step)
				self.pixmap = QtGui.QPixmap(self._snapfile)
				self.__log.info('Made screengrab in {:.2f} seconds'.format(time.time()-tm))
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
		# DONT SAVE FUCKER, it's already been saved - I think
		# Used to be  self._gui.checkBox_saveFile.isChecked()
		SAVE_BEFORE_SNAPSHOT = False
		if self._images:
			# Not sure if this is ever called
			##__crashprint('qload_thumbnail', 'SaveSnapShotDialog.accept 1')
			self.grabbedImages.emit(self._images)
			##__crashprint('qload_thumbnail', 'SaveSnapShotDialog.accept 2')
			filepath = str(self._images[-1])
			##__crashprint('qload_thumbnail', 'SaveSnapShotDialog.accept 3')
			self.ok.emit(self._gui.commit_message.toPlainText(), self._images[-1],
			             SAVE_BEFORE_SNAPSHOT)
			##__crashprint('qload_thumbnail', 'SaveSnapShotDialog.accept 4')
		elif self._snapfile:
			# capture.snap() image has already been saved to file
			# Todo: Maybe just create QPixMap from clipboard
			self.ok.emit(self._gui.commit_message.toPlainText(),
			             self._snapfile, SAVE_BEFORE_SNAPSHOT)
##			             self._gui.checkBox_saveFile.isChecked())
		elif self.pixmap:
			# Shotgun screengrab only stores image as pixmap, so it needs to be saved first
			tempfile = Path().tempfile(suffix='.png')
			self.pixmap.save(tempfile, 'png')
			filepath = tempfile.str
			#tempfile.startfile()
			saveFile = False
			if hasattr(self._gui, 'checkBox_saveFile'):
				# This is kinda pointless, since we call snapshot AFTER saving in Maya
				saveFile = self._gui.checkBox_saveFile.isChecked()
			self.ok.emit(self._gui.commit_message.toPlainText(), filepath, saveFile)
		else:
			self.ok.emit(self._gui.commit_message.toPlainText(), '', saveFile)

		QtGui.QDialog.accept(self)


	def reject(self):
		self.__log.debug('')
		if self._hideParent and self.parent():
			self.parent().setWindowOpacity(100)
		super(SaveSnapShotDialog, self).reject()


class QTextEdit_w_KeyEvents(QtGui.QTextEdit):
	enterKeyPressed = QtCore.Signal()

	def keyPressEvent(self, event):
		if event.key() in (Qt.Key_Enter, Qt.Key_Return):
			if not QtGui.QApplication.keyboardModifiers() & Qt.ShiftModifier:
				self.enterKeyPressed.emit()
				return
		super(QTextEdit_w_KeyEvents, self).keyPressEvent(event)


class MainDialog(SaveSnapShotDialog): # instanced by SnapShot.show_thumbnail_dialog
	__log = _loggers.register_logger(_LOGNAME+'.SaveSnapShotDialog2')
	def __init__(self, parent,
	             restrict_1_1 = False,
	             restrict_16_9 = False,
	             hideParent = False,
	             message = '',
	             windowTitle = 'Save Snapshot',
	             maya_save_file = False,
	             screenGrab = False):
		self._maya_save_file = maya_save_file
		kwargs = locals().copy(); del(kwargs['self'], kwargs['maya_save_file'])

		# IDE helper:
		import qshot.apps.snapshot as x; x.SnapShot.show_thumbnail_dialog

		#super(MainDialog, self).__init__(*args, **kwargs)
		SaveSnapShotDialog.__init__(self, **kwargs) # super
		##if MAYA:
		##	# What up with PySide2?
		##	self._gui.buttonBox.accepted.connect(self.accept)
		##	self._gui.buttonBox.rejected.connect(self.reject)
		##else:
		self._gui.okButton.clicked.connect(lambda: self.accept())
		self._gui.cancelButton.clicked.connect(lambda: self.reject())
		#print 'Connected buttons to accept/reject'

		self._gui.bottomLabel.hide()
		self._gui.bottomLabel.hide()
		self._gui.progressBar.hide()
		self._gui.screengrabAspectRatioOptions.hide()
		#self._gui.widget_2.setStyleSheet('background-color:rgb(40,40,40)')

	def keyPressEvent(self, event): #QKeyEvent
		if event.key() == Qt.Key_Enter:
			self.__log.debug('Key_Enter pressed')

		# pass the event up the chain or we will eat the event
		super(MainDialog, self).keyPressEvent(event)

	def accept(self):
		# FIXME: This is almost EXACTLY the same as parent class' accept method
		self._timer = GlobalTimer('MainDialog')
		sourcefile = ''
		#print 'accept - images: {_images}, snapfile: {_snapfile}, pixmap: {pixmap}'.format(**self.__dict__)
		if self._images:
			self.__log.debug('images: %s' % ', '.join(self._images))
			# Not sure if this is ever called
			##__crashprint('qload_thumbnail', 'MainDialog.accept 1')
			self.grabbedImages.emit(self._images)
			##__crashprint('qload_thumbnail', 'MainDialog.accept 2')
			sourcefile = str(self._images[-1])
			##__crashprint('qload_thumbnail', 'MainDialog.accept 3')
			self.ok.emit(self._gui.commit_message.toPlainText(),
			             self._images[-1], self._maya_save_file)
			##__crashprint('qload_thumbnail', 'MainDialog.accept 4')
		elif self._snapfile:
			# capture.snap() image has already been saved to file
			# Todo: Maybe just create QPixMap from clipboard
			self.__log.debug('snapfile: %s' % self._snapfile)
			self.ok.emit(self._gui.commit_message.toPlainText(),
			             self._snapfile, self._maya_save_file)
		elif self.pixmap:
			# Shotgun screengrab only stores image as pixmap, so it needs to be saved first
			tempfile = Path().tempfile(suffix='.png')
			self.pixmap.save(tempfile, 'png')
			self._timer.log('Saved screengrab to %s' % tempfile)
			sourcefile = tempfile.str
			#tempfile.startfile()
			self.__log.debug('pixmap: %s' % sourcefile)
			self.ok.emit(self._gui.commit_message.toPlainText(), sourcefile, False)
		else:
			self.__log.debug('ok')
			self.ok.emit(self._gui.commit_message.toPlainText(), '', False)
		QtGui.QDialog.accept(self)

	def reject(self):
		if MAYA:
			# Save no matter what
			self.hide()
			self._timer.reset('all')
			if self._maya_save_file and p.sceneName():
				self.__log.info('Cancelled snapshot - saving file')
				self._timer.log('Cancelled snapshot - saving file')
				p.saveFile()
				self._timer.log('Saved '+p.sceneName()); self.__log.debug('Saved '+p.sceneName())
		#QtGui.QDialog.reject(self)
		super(MainDialog, self).reject()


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