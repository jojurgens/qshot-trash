from __future__ import print_function

__version__ = '2.2'

import os, time, sys, time
import subprocess

# ------------------------------------------------------------------------------
if __name__=='__main__':
	# set sys.path
	import imp, os, sys
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(imp, startup)
# ------------------------------------------------------------------------------

_OLD_DEMO_SHIT = False
RESOURCES = os.path.dirname(__file__) + '/resources/'

if __name__=='__main__':
	from _init_qt import _show_splashscreen
	_splash_path = RESOURCES + 'cameraBig.jpg' # 1639-giant-camera-400-262-640x419.jpg'
	if os.path.exists(_splash_path):
		QAPP, SPLASHSCREN = _show_splashscreen(_splash_path)
	else:
		from qshot.qt import QtGui
		QAPP = QtGui.QApplication([])


tm = time.time()
import qshot
from qshot import Path, api
import qshot.loggers2 as loggers

if __name__=='__main__':
	loggers.getLogger('qshot', loggers.INFO)
	loggers.getLogger('qshot.sm', loggers.DEBUG)
	LOG = loggers.getLogger(loggers.getLogName(__file__), loggers.DEBUG)

	#loggers.addSocketHandler(_qshotloggger)
	loggers.addSocketHandler()

	LOG.critical('CLEAR_LOG')
	LOG.info('info')
	LOG.debug('debug')
	LOG.nag('nag')

from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons2
import qshot.sm.qtake.takebox as takebox
import qshot.sm.qtake.slateform as slateform
import qshot.sm.qtake.ui.windowlayout_ui as windowlayout_ui
import qshot.sm.takepaths as paths
import qshot.sm.qtake.app as qtake_app
import qshot.programs.dragon.config as dragon_config

SPLASHSCREEN = None

class CreateTakeError(Exception):
	pass

RESOURCES = os.path.dirname(__file__) + '/resources/'


if __name__=='__main__':
	LOG.debug('imported modules: in {:.2f} seconds'.format(time.time()-tm))


class QTakeWindow(QtGui.QMainWindow):
	slateUpdatedSignal = QtCore.pyqtSignal(dict)
	takesUpdatedSignal = QtCore.pyqtSignal(list)
	takeCreatedSignal = QtCore.pyqtSignal(dict)

	take_created = QtCore.pyqtSignal(object)
	take_saved = QtCore.pyqtSignal(object)
	shoot_approved = QtCore.pyqtSignal()
	shoot_finished = QtCore.pyqtSignal()
	_log = loggers.getLogger(__name__+'.QTakeWindow')

	def __init__(self, parent, slate,
				 showDialogs=True, lazy=False):
		super(QTakeWindow, self).__init__(parent)
		self._log.info('Init QTakeWindow')
		set_windows_app_id('Qtake')
		self.DICT = self.__dict__
		self.app = qtake_app.Qtake(slate)
		self.popupMsg = None

		self._enableTestShoot = False
		self._showDialogs = showDialogs

		if not lazy:
			self._build()

		self.setWindowTitle('QTake %s' % __version__)
		self.setWindowIcon(qicons2.launcher.camera.getQIcon())
		if slate:
			self.setSlate(slate)

	def _build(self):
		self._log.debug('')
		self.gui = windowlayout_ui.Ui_MainWindow()
		self.gui.setupUi(self)

		import qshot.lib.debug
		dbg = qshot.lib.debug.build_debugbar(self)
		self.gui.horizontalLayout_4.addWidget(dbg)

		self.form = slateform.SlateForm(self)
		self.gui.slateBoxLayout.addWidget(self.form)

		self.form.slateUpdatedSignal.connect(self.saveSlateData)
		self.form.shootFrameSignal.connect(self.createMockFrameCommand)
		self.form.setSlateStatusSignal.connect(self.setSlateStatus)
		self.form.refreshPaths.connect(self.setPaths)

		self.takeBox = takebox.TakeWidget(self)
		self.gui.takeBoxLayout.addWidget(self.takeBox)

		self.takeBox.createTakeSignal.connect(self.createTakeCommand)
		self.takeBox.setTakeStatusSignal.connect(self.setTakeStatus)
		self.takeBox.openDirSignal.connect(self.openDirCommand)
		self.takeBox.launchDragonSignal.connect(self.launchDragonCommand)
		self.takeBox.takeSelectedSignal.connect(self.setPaths)

		self.gui.showPathsButton.clicked.connect(self.showPathsDialog)
		self.gui.copyPathButton.clicked.connect(lambda: self.copyPath(self.gui.f_path_2.text()))

		self.gui.moveToLocalButton.setIcon(qicons2.actions.move_files.QIcon)
		self.gui.moveToGdriveButton.setIcon(qicons2.logos.google_blue.QIcon)

		self.gui.moveToLocalButton.clicked.connect(
		    lambda: self.app.move_slate('local', self, self.setSlate))
		self.gui.moveToGdriveButton.clicked.connect(
		    lambda: self.app.move_slate('gdrive', self, self.setSlate))

	def setSlate(self, slate):
		self._log.info('Set slate %s' % qshot._entity_hash(slate, include_projectname=False))
		self.slate = slate

		self.form._setSlateFormValues(self.slate)
		takes = self.app.fetch_takes(map_entity=False)
		self.takeBox.setTakes(takes)
		self.gui.label_code.setText(self.slate['code'])
		self.gui.label_name.setText(self.slate['name'] or '')
		self.gui.label_name.setMinimumWidth(450)
		self.setPaths()

	def setPaths(self):
		location = self.form.gui.w_location.currentText()
		takes = self.takeBox.selectedTakes()
		if takes:
			layer, takenum = takes[0]
		else:
			layer, takenum = '', 666
		paths = self.app._get_slate_paths(layer=layer, takenum=takenum,
		                                  oslo = location=='Oslo')
		if takes:
			self.gui.f_path_2.setText(paths.take_dir)
		else:
			self.gui.f_path_2.setText(paths.scene_dir)
		self._setMoveButtonsStatus()

	#def restoreWindowSettings(self): #228b saveSlateData restore settings
	#	self._log.debug('')
	#	settings = super(QTakeWindow, self).restoreWindowSettings()
	#	if self.form.current_take:
	#		return
	#	settings.beginGroup('guiValues')
	#	for k in ('animator', 'aperture', 'camera', 'camera_assistant',
	#			  'iso', 'lens', 'lighting_camera', 'shutter'):
	#		value = settings.value(k, None)
	#		if value:
	#			widget = getattr(self.form.gui, 'f_'+k)
	#			qth.setValue(widget, value, True)
    #
	#def settingsWrite(self):
	#	self._log.debug('')
	#	settings = super(QTakeWindow, self).settingsWrite()
	#	settings.beginGroup('guiValues')
	#	#228b save restore settings
	#	values = self.form._getSlateFormValues()
	#	for k in ('animator', 'aperture', 'camera', 'camera_assistant',
	#			  'iso', 'lens', 'lighting_camera', 'shutter'):
	#		settings.setValue(k, values[k])
	#	settings.endGroup()

	def createTakeCommand(self, layers_takenums, xml_version):
		self._log.debug('QTake window create take command: %s %s' % (layers_takenums, xml_version))
		results = []
		take = None
		for layer, takenum in layers_takenums:
			try:
				take = self.app.create_take(layer, takenum, xml_version=xml_version)
				results.append('Created %s' % take['code'])
			except qtake_app.QtakeError as err:
				#QtGui.QMessageBox.critical(self, 'Error', str(err), QtGui.QMessageBox.Ok)
				take = None
				results.append('Could not create %s_%s_t%s . %s'
							   % (self.slate['code'], layer, takenum, str(err)))
		QtGui.QMessageBox.information(self, 'Create Take', '\n'.join(results))

		takes = self.app.fetch_takes(map_entity=False)
		self.takeBox.setTakes(takes)
		if take:
			self.takeCreatedSignal.emit(take)

	def openDirCommand(self, layers_takenums):
		for t in self.app.fetch_takes(map_entity=False):
			if (t['layer'], t['takenum']) in layers_takenums:
				result = self.app.open_takedir(t)

	def launchDragonCommand(self, layers_takenums):
		self._log.debug('QTake window launch take %s' % layers_takenums)
		path = ''
		#if layers_takenums:
		layer, takenum = layers_takenums[0]
		takes = self.app.fetch_takes(map_entity=False)
		for t in self.app.fetch_takes(map_entity=False):
			if (t['layer'], t['takenum']) == layers_takenums[0]:
				path = self.app._get_slate_paths(t['layer'], t['takenum']).take_dir
		if path:
			import qshot.entities.take.page.take_actions as ac
			ac.dragon_launch(self, path)
		else:
			QtGui.QMessageBox.information(self, 'Nope, sorry', 'Could not figure out what take to open')

	def createMockFrameCommand(self):
		if not self._enableTestShoot:
			ask = QtGui.QMessageBox.question(self, 'Testy',
											 'Do you want to enable creating test frames?',
											 QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
											 QtGui.QMessageBox.Yes)
			if ask == QtGui.QMessageBox.No:
				return False
			else:
				self._enableTestShoot = True

		self._log.debug('')
		selectedTakes = self.takeBox.treeWidget.selectedData()
		#layers_takenums = self.takeBox.selectedTakes()
		if len(selectedTakes)!=1:
			QtGui.QMessageBox.warning(self, 'Error', 'Select a single take')
			return

		self.setCursor(QtCore.Qt.BusyCursor)

		self.form.click.play()
		try:
			self.app.create_mock_frame(selectedTakes[0]['layer'], selectedTakes[0]['takenum'])
		except qtake_app.QtakeError as err:
			QtGui.QMessageBox.warning(self, 'Error', str(err))

		self.setCursor(QtCore.Qt.ArrowCursor)

	def saveSlateData(self, values):
		if self.form._setting_initial_values:
			return
		if not self.slate:
			return
		self._log.debug(unicode(values))
		values.update({'entity_type': 'Slate', 'id': self.slate['id']})

		changes = self.app.update_slate(**values)

		if changes:
			self.slateUpdatedSignal.emit(changes)

			if 'moved' in changes or 'local_shoot' in changes:
				self.setPaths()

	def setSlateStatus(self, status):
		self._log.debug('Set slate status: %s' % status)
		self.saveSlateData({'status': status})

	def setTakeStatus(self, status, takes):
		self._log.debug('Set status to %s on %i take(s)' % (status, len(takes)))
		changes = self.app.set_take_status(status, takes)
		takes = self.app.fetch_takes(map_entity=False)
		self.takeBox.setTakes(takes)
		self.takesUpdatedSignal.emit(changes)

	def copyPath(self, text):
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(text)
		import qshot.qt.gpl.message
		if self.popupMsg is None:
			self.popupMsg = qshot.qt.gpl.message.PopupMessageWidget(self)
		self.popupMsg.showMessage('Copied path', timeout=1000)

	def showPathsDialog(self):
		import qshot.gui.misc
		table = self.app.paths_table()
		dialog = qshot.gui.misc.showTextDialog(self, 'Paths', str(table),
											   width=1200, height=700)
		dialog.exec_()

	#def finish_shoot(self, *x):
	#	self._log.debug('')
	#	reload(take_commands)
	#	take_commands.FinishShoot(self.args['shot_id'], widget=self)
	#	self.take_apr_fin.emit('apr/fin')

	#def show_proper_error(self, err):
	#	message = ('An error has ocurred. The original error message was:<br><br>'
	#			   '<font color=yellow><b>%s</b></font><br><br>'
	#			   'Please note that the take <i>may</i> have been created on disk, <br>'
	#			   'but submitting it to the database failed. If so, you can go on<br>'
	#			   'shooting, but please alert Jo immediately.<br><br>'
	#			   '\nIn either case, please email the complete message below to jo@qvisten.no')\
	#		% str(err)
	#	from qshot.lib.error_reporting import stacktrace
	#	trace = stacktrace(err)
	#	print('\n'.join(trace))
    #
	#	import qshot.qt.window as qtwin
	#	self.errorMessage = qtwin.MessageDialog(self,
	#											title='Qtake Error',
	#											message = message,
	#											message2 = '',
	#											text='\n'.join(trace),
	#											exitOnClose = False,
	#											showDetails=True,
	#											showYes = False, showCancel=False, showOk=True)
	#	self.errorMessage.show()

	def showEvent(self, event):
		if SPLASHSCREEN:
			SPLASHSCREEN.hide()
			SPLASHSCREEN.deleteLater()
		super(QTakeWindow, self).showEvent(event)

	def _setMoveButtonsStatus(self):
		self.gui.moveToGdriveButton.setEnabled(self.slate['local_shoot'])
		self.gui.moveToLocalButton.setEnabled(not self.slate['local_shoot'])




class AngryBobby(QtGui.QDialog):
	clicked = QtCore.pyqtSignal(str)

	def update(self, title, message, more_text):
		self.setWindowTitle(title)
		self.gui.message.setText(message)
		if more_text:
			self.gui.plainTextEdit.setPlainText(more_text)
		else:
			self.gui.plainTextEdit.setPlainText('')

	def __init__(self, parent,
				 title = 'Error',
				 message = "I'm Angry Now",
				 more_text = '',
				 buttons = None,
				 showOk = True,
				 showYes = False,
				 showCancel = True,
				 showDialog = True
				 ):
		# hack - window was changed from property to method
		if callable(parent):
			parent = parent()
		super(AngryBobby, self).__init__(parent)
		self.setWindowModality(QtCore.Qt.ApplicationModal)
		self.resultText = ''
		self.resultCodes = {
			'Ok': QtGui.QDialogButtonBox.Ok,
			'Cancel': QtGui.QDialogButtonBox.Cancel,
			'Yes': QtGui.QDialogButtonBox.Yes,
		}

		from qshot.ui.angry_error_ui import Ui_Form
		self.gui = Ui_Form()
		self.gui.setupUi(self)
		#self.gui.message.setTextInteractionFlags(Qt.TextSelectableByMouse)
		import qshot.icons2 as qicons2
		self.gui.unicorn.setPixmap(qicons2.icons.rails_unicorn.getQPixmap())
		self.setWindowIcon(qicons2.icons.rails_unicorn.getQIcon())
		self.update(title, message, more_text)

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

	def update(self, title, message, more_text):
		self.setWindowTitle(title)
		self.gui.message.setText(message)
		if more_text:
			self.gui.plainTextEdit.setPlainText(more_text)
		else:
			self.gui.plainTextEdit.setPlainText('')

	def onClicked(self, what):
		self.resultText = what
		self.close()

	def copyMessage(self):
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(self.gui.plainTextEdit.toPlainText())

import qshot.qt.process_dialog as process_dialog
class MoveSlateWidget(process_dialog.ProcessWidget):
	closeMe = QtCore.Signal()
	def __init__(self, parent, flags):
		self._flags = flags
		super(MoveSlateWidget, self).__init__(parent)

	def buildWidget(self, showStartButton=True, simplified=False):
		super(MoveSlateWidget, self).buildWidget(showStartButton, simplified)

		self.warnLabel = QtGui.QLabel(
		    'Please do not close this window, Qtake or Qshot while files are being moved')
		self.warnLabel.setStyleSheet('color:yellow')
		self.verticalLayout.insertWidget(0, self.warnLabel)

	def run(self):
		self._startRun = time.time()
		self.output.setPlainText('C:/Windows/System32/Robocopy.exe '+' '.join(self._flags))
		self.process.start('C:/Windows/System32/Robocopy.exe', self._flags)

	def _addLine(self, widget, text, html=False):
##		print(text)
##		print('-'*100)
		if str(text).strip().startswith('0%'):
			return
		super(MoveSlateWidget, self)._addLine(widget, text, html)

	def commandDone(self, exitCode):
		self.finished.emit()
		self.warnLabel.setText('Done. You can close this window now.')
		self.warnLabel.setStyleSheet('color:lightgreen')

		msg = "Move Slate done (%i seconds)" % (time.time()-self._startRun)
		QtGui.QMessageBox.information(self, 'PartyTime', msg)


if __name__=='__main__':
	SLATE = {
	    '_thumbnail': u"{'filmstrip_sizes': '320', 't-rev': '3.0.1c', 'thumbnail_created_at': '2020-09-22 15:32:05.360000', 'thumbnail_sizes': '64,128,240,320,512,720', 'f-rev': '3.0.1c', 'filmstrip_path': 'S:/pipeline/qshot_storage2/thumbnails/kardemommeby/Version/172000/172162/q077.0_s000.6_filmstrip_%i.jpg', 'ext': 'png', 'filmstrip_framenums': [3001, 3003, 3005, 3007, 3009, 3011, 3013, 3015, 3017, 3019, 3021], 'source': 'N:/kardemommeby/feature/output/cache_anim/q077.0/shots/q077.0_s000.6/v001/preview/q077.0_s000.6_cache_anim_v001.%05d.png', 'source_in': 3001L, 'filmstrip_gapsize': 2, 'thumbnail_sourceframe': 3011, 'filmstrip_created_at': '2020-09-22 15:32:05.360000', 'thumbnail_path': 'S:/pipeline/qshot_storage2/thumbnails/kardemommeby/Version/172000/172162/q077.0_s000.6_thumbnail_%i.jpg', 'source_out': 3021L, 'filmstrip_frames': 11}",
		'code': 'slate_1404',
		'entity_type': 'Slate',
	    'id': 2490,
	    'name': 'q666.0_s008.0',
	    'project_id': 1008L,
	    'projectname': 'kardemommeby',
		'status': 'wtg',
		'moved': False,
		'local_shoot': True
	}
##	SLATE.update({
##	    'focal_length': 35.0,
##	    'focus_dist': 123.456,
##	    'lens': 'LENS',
##		'smlightsetup_id': 1,
##		'smunitsetup_id': None,
##	    'lighting_camera': 'DOP',
##	    'machine': 'MACHINE',
##		'rotate': 1,
##		'camera': 'CAM',
##		'aperture': 'AP',
##		'camera_assistant': 'CAMASS',
##		'animator': 'ANIM',
##		'unit': -1
##	})
	SLATE.update({
##	    'focal_length': None,
##	    'focus_dist': None,
##	    'lens': '',
##		'smlightsetup_id': None,
##		'smunitsetup_id': None,
##	    'lighting_camera': '',
##	    'machine': '',
##		'rotate': 0,
##		'camera': '',
##		'aperture': '',
##		'camera_assistant': '',
##		'animator': 'ANIM',
##		'unit': -1
	})
	from qshot.qt.style import applyQshotStyle

	window = QTakeWindow(parent=None, slate=SLATE)
	applyQshotStyle(window)
	if SPLASHSCREEN:
		SPLASHSCREEN.hide()
	window.show()
	sys.exit(QAPP.exec_())
