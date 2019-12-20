import time, sys
from qpath import Path
from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id
import qshot.loggers2 as _loggers
import qshot.icons2 as qicons
from qshot.apps.snapshot._debug import GlobalTimer

MAYA = 'maya' in sys.executable


class ScreenGrabDialog(QtGui.QDialog): # inherited by SaveSnapShotDialog
	grabbedImages = QtCore.Signal(list)
	_log = _loggers.getLogger(__name__+'.ScreenGrabDialog')
	def __init__(self, parent,
	             restrict_1_1 = False,
	             restrict_16_9 = False,
	             showTextEdit = False,
	             showAspectRatioCheckBoxes=True):
		self._log.debug('')
		super(ScreenGrabDialog, self).__init__(parent)
		set_windows_app_id('ScreenGrab')
		self._images = []
		self._restrict_1_1  = restrict_1_1
		self._restrict_16_9 = restrict_16_9

		self.build(showAspectRatioCheckBoxes, showTextEdit)

	def build(self, showAspectRatioCheckBoxes, showTextEdit):
		import qshot.apps.snapshot.ui.snapshot_dialog_ui as ui # avoid circular import
		self._gui = ui.Ui_Dialog()
		self._gui.setupUi(self)

		if not showAspectRatioCheckBoxes:
			for k, widget in self._gui.__dict__.items():
				if k.startswith('aspect_'):
					widget.hide()

		if not showTextEdit:
			self._gui.commit_message.hide()
			self._gui.commit_label.hide()
			self.resize(284, 226)
		else:
			self.resize(533, 325)

		# 16:9 (will reimplement free ratio, and add 1:1)
		self._gui.screenGrabButton.enterKeyPressed.connect(self.accept)
		self._gui.screenGrabButton.grabbedImage.connect(self._onCapture)
		self._gui.commit_message.enterKeyPressed.connect(self.accept)

		self._gui.buttonBox.accepted.connect(self.accept)
		self._gui.buttonBox.rejected.connect(self.reject)

		def showHelp():
			import webbrowser
			webbrowser.open_new_tab('https://sites.google.com/a/qvisten.no/qwiki/maya/qload-snapshot')
		if hasattr(self._gui, 'helpButton'):
			self._gui.helpButton.clicked.connect(showHelp)
			self._gui.helpButton.setIcon(qicons.icons.questionmark.QIcon)

	def _onCapture(self, filepath):
		self._log.debug('')
		self._images.append(filepath)

	def accept(self):
		self._log.debug('')
		self.grabbedImages.emit(self._images)
		super(ScreenGrabDialog, self).accept()

	def reject(self):
		self._log.debug('')
		for f in self._images:
			try:
				Path(f).remove()
			except Exception as err:
				print 'Error 349389:',repr(err)
		super(ScreenGrabDialog, self).reject()

	def resizeEvent(self, event):
		print self.width(), self.height()


class SaveSnapShotDialog(ScreenGrabDialog):
	# instanced by _SnapShot_Register_base._show_thumbnail_dialog
	ok = QtCore.Signal(str, str, bool)
	_log = _loggers.getLogger(__name__+'.SaveSnapShotDialog')

	def __init__(self, parent,
	             restrict_1_1 = False,
	             restrict_16_9 = False,
	             hideParent = False,
	             message = '',
	             windowTitle = 'Save Snapshot',
	             screenGrab = False):
		self._log.debug('')
		import qshot.apps.published.actions as x; x._SnapShot_Register_base._show_thumbnail_dialog # IDE helper
		self._timer = GlobalTimer('SaveSnapShotDialog')
		self._screenGrab = screenGrab
		self._snapfile = None
		super(SaveSnapShotDialog, self).__init__(parent,  restrict_1_1,
		                                         restrict_16_9, showTextEdit=True)

		# Reroute the clicked > capture signal/slot through this class. Using
		# self._gui.screenGrabButton.capture() would have been enough, but I keep
		# forgetting how the screengrab widget works, so just making it possible
		# to set a breakpoint here
		# 2018-09-14: No idea what this is for, and if it's still needed
		try:
			self._gui.screenGrabButton.clicked.disconnect()
		except Exception as err:
			self._log.error(repr(err))
		self._gui.screenGrabButton.clicked.connect(self.buttonCapture)
		self._gui.screenGrabButton.endGrab.connect(self.endButtonCapture)

		self._hideParent = hideParent
		self.setWindowTitle(windowTitle)
		self.setWindowIcon(qicons.actions.save_grey.QIcon)

		self._gui.commit_message.setPlainText(message)
		self._gui.commit_message.setFocus()

	def buttonCapture(self):
		"""Show the SG screengrab widget."""
		self.setWindowOpacity(0)
		self.hide() # window opacity? Hide Maya stuff?

		aspect = ('1' if self._gui.aspect_1_1.isChecked()\
		          else ('16:9' if self._gui.aspect_16_9.isChecked() else ''))
		self._gui.screenGrabButton.capture(aspect)

	def endButtonCapture(self):
		self.setWindowOpacity(100)
		self.show()

	def grabImage(self, step='', fancyScreenGrab=False):
		"""Default capture method: just grab a picture of the desktop or Maya
		ViewPort. This is not the same as the buttonCapture() method, which will
		show a semi-transparent widget with cross hairs overlayed over the desktop."""

		self._log.debug('')
		if MAYA: # todo: these different snap shot alternatives should be hooks or whatever
			if not fancyScreenGrab:
				# Just do a Qt grab of the main Maya window
				import qshot.programs.maya.gui as mayagui
				self.pixmap = mayagui.grabWindow()
			else:
				# Use playblast to create screengrab
				import qshot.apps.snapshot.screengrab as screengrab
				tm = time.time()
				self._snapfile = screengrab.screengrab(step=step)
				self.pixmap = QtGui.QPixmap(self._snapfile)
				self._log.info('Made screengrab in {:.2f} seconds'.format(time.time()-tm))
		else:
			winId = QtGui.QApplication.instance().desktop().winId()
			self.pixmap = QtGui.QPixmap.grabWindow(winId)
		self._gui.screenGrabButton.setImage(self.pixmap)

	def accept(self):
		self._log.debug('')
		filepath = ''
		# We used to have a Save option for use in Maya here, but this usually
		# only gets called AFTER save.
		SAVE_BEFORE_SNAPSHOT = False
		if self._images:
			# Not sure if this is ever called
			self.grabbedImages.emit(self._images)
			filepath = str(self._images[-1])
			self.ok.emit(self._gui.commit_message.toPlainText(), self._images[-1],
			             SAVE_BEFORE_SNAPSHOT)
		elif self._snapfile:
			# capture.snap() image has already been saved to file
			# Todo: Maybe just create QPixMap from clipboard
			self.ok.emit(self._gui.commit_message.toPlainText(),
			             self._snapfile, SAVE_BEFORE_SNAPSHOT)
		elif self.pixmap:
			# Shotgun screengrab only stores image as pixmap, so it needs to be saved first
			tempfile = Path().tempfile(suffix='.png')
			self.pixmap.save(tempfile, 'png')
			self.ok.emit(self._gui.commit_message.toPlainText(), str(filepath), False)
		else:
			self.ok.emit(self._gui.commit_message.toPlainText(), '', False)
		QtGui.QDialog.accept(self)

	def reject(self):
		self._log.debug('')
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
	_log = _loggers.getLogger(__name__+'.SaveSnapShotDialog2')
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
		import qshot.apps.snapshot as x; x.SnapShot.show_thumbnail_dialog # IDE helper:
		SaveSnapShotDialog.__init__(self, **kwargs)

		self._gui.bottomLabel.hide()
		self._gui.bottomLabel.hide()
		self._gui.progressBar.hide()
		self._gui.screengrabAspectRatioOptions.hide()

	def keyPressEvent(self, event): #QKeyEvent
		if event.key() == Qt.Key_Enter:
			self._log.debug('Key_Enter pressed')
		super(MainDialog, self).keyPressEvent(event)

	def accept(self):
		# FIXME: This is almost EXACTLY the same as parent class' accept method
		self._timer = GlobalTimer('MainDialog')
		#print 'accept - images: {_images}, snapfile: {_snapfile}, pixmap: {pixmap}'.format(**self.__dict__)
		if self._images:
			self._log.debug('images: %s' % ', '.join(self._images))
			# Not sure if this is ever called
			self.grabbedImages.emit(self._images)
			self.ok.emit(self._gui.commit_message.toPlainText(),
			             self._images[-1], self._maya_save_file)

		elif self._snapfile:
			# capture.snap() image has already been saved to file
			# Todo: Maybe just create QPixMap from clipboard
			self._log.debug('snapfile: %s' % self._snapfile)
			self.ok.emit(self._gui.commit_message.toPlainText(),
			             self._snapfile, self._maya_save_file)

		elif self.pixmap:
			# Shotgun screengrab only stores image as pixmap, so it needs to be saved first
			tempfile = Path().tempfile(suffix='.png')
			self.pixmap.save(tempfile, 'png')
			self._timer.log('Saved screengrab to %s' % tempfile)
			sourcefile = tempfile.str
			self._log.debug('pixmap: %s' % sourcefile)
			self.ok.emit(self._gui.commit_message.toPlainText(), sourcefile, False)

		else:
			self._log.debug('ok')
			self.ok.emit(self._gui.commit_message.toPlainText(), '', False)

		QtGui.QDialog.accept(self)

	def reject(self):
		if MAYA:
			# Save Maya file no matter what - presing cancel in gui only cancels the snapshot operation itself.
			#  this ashumes that this is only used while saving files in Maya, which might be stupid...
			self.hide()
			self._timer.reset('all')
			if self._maya_save_file and p.sceneName():
				self._log.info('Cancelled snapshot - saving file')
				self._timer.log('Cancelled snapshot - saving file')
				p.saveFile()
				self._timer.log('Saved '+p.sceneName()); self._log.debug('Saved '+p.sceneName())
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