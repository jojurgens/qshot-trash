__version__ = '2.0-beta1'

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
import qshot.programs.dragon.config as dragon_config

SPLASHSCREEN = None

class CreateTakeError(Exception):
	pass

RESOURCES = os.path.dirname(__file__) + '/resources/'


if __name__=='__main__':
	LOG.debug('imported modules: in {:.2f} seconds'.format(time.time()-tm))


class QTakeWindow(QtGui.QMainWindow):
	slateUpdateSignal = QtCore.pyqtSignal(dict)
	take_created = QtCore.pyqtSignal(object)
	take_saved = QtCore.pyqtSignal(object)
	shoot_approved = QtCore.pyqtSignal()
	shoot_finished = QtCore.pyqtSignal()
	_log = loggers.getLogger(__name__+'.QTakeWindow')

	def __init__(self, parent, slate, shots, takes,
				 showDialogs=True, lazy=False):
		if 'QshotWindow' not in str(parent):
			qshot._BREAKPOINT
		super(QTakeWindow, self).__init__(parent)
		set_windows_app_id('Qtake')

		self._showDialogs = showDialogs
		self.slate, self.shots, self.takes = slate, shots, takes

		self.DICT = self.__dict__

		if not lazy:
			self.build()

		self.setWindowTitle('QTake %s' % __version__)
		self.setWindowIcon(qicons2.launcher.camera.getQIcon())

	def build(self):
		self._log.debug('')
		self.gui = windowlayout_ui.Ui_MainWindow()
		self.gui.setupUi(self)
		import qshot.lib.debug
		dbg = qshot.lib.debug.build_debugbar(self)
		self.gui.horizontalLayout_4.addWidget(dbg)

		self.form = slateform.SlateForm(self)
		self.form.slateUpdatedSignal.connect(self.saveSlateData)
		self.form.shootFrameSignal.connect(self.createMockFrame)
		self.form.setSlateStatusSignal.connect(self.set_status)
		self.form.set_values_from_shot(self.slate)

		self.gui.slateBoxLayout.addWidget(self.form)

		self.takeBox = takebox.TakeWidget(self)
		self.gui.takeBoxLayout.addWidget(self.takeBox)
		self.gui.label_shotname.setText(self.slate['code'])

		self.takeBox.createTakeSignal.connect(self._createTakeCommand)

		self.takeBox.setTakes(self.takes)

	def showEvent(self, event):
		if SPLASHSCREEN:
			SPLASHSCREEN.hide()
			SPLASHSCREEN.deleteLater()
		super(QTakeWindow, self).showEvent(event)

	def restoreWindowSettings(self): #228b saveSlateData restore settings
		settings = super(QTakeWindow, self).restoreWindowSettings()
		if self.form.current_take:
			return
		settings.beginGroup('guiValues')
		for k in ('animator', 'aperture', 'camera', 'camera_assistant',
				  'iso', 'lens', 'lighting_camera', 'shutter'):
			value = settings.value(k, None)
			if value:
				widget = getattr(self.form.gui, 'f_'+k)
				qth.setValue(widget, value, True)

	def settingsWrite(self):
		self._log.debug('')
		settings = super(QTakeWindow, self).settingsWrite()
		settings.beginGroup('guiValues')
		#228b save restore settings
		values = self.form.get_values()
		for k in ('animator', 'aperture', 'camera', 'camera_assistant',
				  'iso', 'lens', 'lighting_camera', 'shutter'):
			settings.setValue(k, values[k])
		settings.endGroup()

	def __load():pass

	def __commands(): pass
	"""
	def open_dir(self):
		self._log.debug('')
		if not self.form.current_take:# 1.0.3 - use current_take, not path field
			QtGui.QMessageBox.warning(self.form.gui.centralwidget,
									  'Error', 'No take loaded',
									  QtGui.QMessageBox.Ok)
			return
		try:
			paths = self.get_paths()#form.gui.f_path.text()
			paths['take_dir'].startfile()
		except Exception as err:
			err = QtGui.QMessageBox.warning(self.form.gui.centralwidget,
											'Error', str(err),
											QtGui.QMessageBox.Ok)

	def _createTakeCommand(self, layers_takenums):
		for layer, takenum in layers:
			self.createTake(layer, takenum)


	def createTake(self, layer, takenum, create_db=True, create_files=True):
		self._log.info('Create take %s %i' % (layer, takenum))
		# TODO: Extract this to a separate script/method

		paths = self.get_paths()

		# test database connection here, BUT MAKE IT WORK ANYWAY!!!
		if paths['xml'].exists():
			# 1.0.4 DANGER: Test both local and server, or database
			AngryBobby(self, message='Take already exists', showCancel=False)
			# todo: Maybe we should still make sure it's registered in database
			return

		##if 'q666' not in self.args['seqname'] and self.args['projectname'] != qshot.KARDEMOMMEBY:
		##	# Stupid SubShot hack - no time to deal with this properly
		##	if not self._validate_xsheet(paths['xsheet']):# and :
		##		return


			# 2.3.7
			def do_create():
				import qshot.programs.dragon.create_take as create
				args = dict(
					arg1     = self.args['projectname'],
					seqname  = self.args['seqname'],
					shotname = self.args['shotname'],
					layer    = self.form.gui.f_layer.currentText(),
					takenum  = self.form.gui.f_takenum.value(),

					lens     = self.form.get('lens'),
					camera   = self.form.get('camera'),
					comment  = self.form.get('comment'),
					aperture = self.form.get('aperture'),
					shutter  = self.form.get('shutter'),
					iso      = self.form.get('iso'),

					animator         = self.form.get('animator'),
					lighting_camera  = self.form.get('lighting_camera'),
					camera_assistant = self.form.get('camera_assistant'),

					create_files = create_files,
					paths        = paths,
					copy_xsheet  = paths['xsheet'].exists(),
					local_shoot  = local_shoot,
					error_callback=_on_error
				)
				new_take = create.create_take_db(**args)
				return new_take

			try:
				new_take = do_create()
			except Exception as err:
				self.show_proper_error(err)
				err.message = err.__class__.__name__ + ': ' + err.message
				# raise original exception, for proper logging and such
				raise CreateTakeError, err, sys.exc_info()[2]
				return

			if not new_take:
				return

			self.take_created.emit(new_take)
			self.form.set_edit_mode('edit', reload_takes=True,
									select_take=new_take)
			if self._showDialogs:
				QtGui.QMessageBox.information(self, 'Happy', 'Take created')

			if self.form.gui.cb_auto_launch.isChecked():
				self.form.dragon_launch('take')

	def createMockFrame(self):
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
		self.setCursor(QtCore.Qt.BusyCursor)

		paths = self.get_paths()

		if not paths['take_dir'].exists():
			AngryBobby(self, 'Oh dear lord',
					   'Create the take first, you mongrel',
					   showCancel=False)
			return

		self.form.click.play()
		dcommands.create_mock_frame(paths)
		self.setCursor(QtCore.Qt.ArrowCursor)

	def saveSlateData(self, values=None):
		if self.form._setting_initial_values:
			return
		if not self.slate:
			return
		self._log.debug('')
		slate = api.find_one('Slate', id=self.slate['id'], map_entity=True)
		gui = self.form.gui

		if not values:
			args = dict(
				lens     = qth.getValue(gui.f_lens),
				camera   = qth.getValue(gui.f_camera),
				#iso      = qth.getValue(gui.f_iso),
				aperture = qth.getValue(gui.f_aperture),
				#comment  = qth.getValue(gui.f_comment),
				animator = qth.getValue(gui.f_animator),
				machine  = qth.getValue(gui.f_machine),
				unit     = qth.getValue(gui.f_unit),
				light_setup = qth.getValue(gui.f_light_setup),
				lighting_camera  = qth.getValue(gui.f_lighting_camera),
				camera_assistant = qth.getValue(gui.f_camera_assistant))

		changes = {}
		for k in sorted(args.keys()):
			guiValue, dbValue = args[k], slate[k]
			if k=='unit':
				guiValue = int(guiValue) or None

			if (dbValue != guiValue
			    and not (guiValue in ('', None) and dbValue in ('', None))
				and not (guiValue==0 and dbValue is None)):
				print("Change %s from '%s' to '%s'" % (k, dbValue, guiValue))
				changes[k] = guiValue
				slate.setattr(k, guiValue)

		if changes:
			changes.update({'entity_type': 'Slate', 'id': slate.id})
			slate.commit()
			self.slateUpdateSignal.emit(changes)

	def setSlateStatus(self, status):
		self.saveSlateData({'status': status})


	def finish_shoot(self, *x):
		reload(take_commands)
		take_commands.FinishShoot(self.args['shot_id'], widget=self)
		self.take_apr_fin.emit('apr/fin')

	def show_proper_error(self, err):
		message = ('An error has ocurred. The original error message was:<br><br>'
				   '<font color=yellow><b>%s</b></font><br><br>'
				   'Please note that the take <i>may</i> have been created on disk, <br>'
				   'but submitting it to the database failed. If so, you can go on<br>'
				   'shooting, but please alert Jo immediately.<br><br>'
				   '\nIn either case, please email the complete message below to jo@qvisten.no')\
			% str(err)
		from qshot.lib.error_reporting import stacktrace
		trace = stacktrace(err)
		print '\n'.join(trace)

		import qshot.qt.window as qtwin
		self.errorMessage = qtwin.MessageDialog(self,
												title='Qtake Error',
												message = message,
												message2 = '',
												text='\n'.join(trace),
												exitOnClose = False,
												showDetails=True,
												showYes = False, showCancel=False, showOk=True)
		self.errorMessage.show()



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
		assert parent is not None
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


if __name__=='__main__':
	SHOTS = [
	    {'ID': {'code': u'q077.0_s000.6',
	            'id': 47395L,
	            'projectname': u'kardemommeby',
	            'type': 'Shot'},
	    '_thumbnail': u"{'filmstrip_sizes': '320', 't-rev': '3.0.1c', 'f-rev': '3.0.1c', 'thumbnail_sizes': '64,128,240,320,512,720', 'thumbnail_created_at': '2020-09-22 15:32:05.360000', 'filmstrip_path': u'S:/pipeline/qshot_storage2/thumbnails/kardemommeby/Version/172000/172162/q077.0_s000.6_filmstrip_%i.jpg', 'source_in': 3001L, 'filmstrip_framenums': [3001, 3003, 3005, 3007, 3009, 3011, 3013, 3015, 3017, 3019, 3021], 'source': u'N:/kardemommeby/feature/output/cache_anim/q077.0/shots/q077.0_s000.6/v001/preview/q077.0_s000.6_cache_anim_v001.%05d.png', 'ext': 'png', 'filmstrip_gapsize': 2, 'thumbnail_sourceframe': 3011, 'filmstrip_created_at': '2020-09-22 15:32:05.360000', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/kardemommeby/Version/172000/172162/q077.0_s000.6_thumbnail_%i.jpg', 'source_out': 3021L, 'filmstrip_frames': 11}",
	    'code': u'q077.0_s000.6',
	    u'project_id': 1008L,
	    'projectname': u'kardemommeby',
	    'seqname': u'q077.0',
	    'sequence_id': 3683L,
}]
	SLATE = {
	    '_thumbnail': u"{'filmstrip_sizes': '320', 't-rev': '3.0.1c', 'thumbnail_created_at': '2020-09-22 15:32:05.360000', 'thumbnail_sizes': '64,128,240,320,512,720', 'f-rev': '3.0.1c', 'filmstrip_path': u'S:/pipeline/qshot_storage2/thumbnails/kardemommeby/Version/172000/172162/q077.0_s000.6_filmstrip_%i.jpg', 'ext': 'png', 'filmstrip_framenums': [3001, 3003, 3005, 3007, 3009, 3011, 3013, 3015, 3017, 3019, 3021], 'source': u'N:/kardemommeby/feature/output/cache_anim/q077.0/shots/q077.0_s000.6/v001/preview/q077.0_s000.6_cache_anim_v001.%05d.png', 'source_in': 3001L, 'filmstrip_gapsize': 2, 'thumbnail_sourceframe': 3011, 'filmstrip_created_at': '2020-09-22 15:32:05.360000', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/kardemommeby/Version/172000/172162/q077.0_s000.6_thumbnail_%i.jpg', 'source_out': 3021L, 'filmstrip_frames': 11}",
	    'animator': 'JuggelBobo',
	    'aperture': 0.75,
	    'assetnames': u'',
	    'camera': u'NisseBalle',
	    'camera_assistant': u'',
	    'code': u'slate_1321',
	    'focal_length': 35.0,
	    'focus_dist': 0.0,
	    'id': 1321L,
	    'lens': u'',
	    'light_setup': u'',
	    'lighting_camera': u'',
	    'moco': False,
	    'name': u'q077.0_s000.6',
	    'optitrack': False,
	    u'project_id': 1008L,
	    'projectname': u'kardemommeby',
	    'time_of_day': u'Dramatic Evening',
	    'unit': u'',
	}

	from qshot.qt.style import applyQshotStyle

	window = QTakeWindow(parent=None, slate=SLATE, shots=SHOTS, takes=None)
	applyQshotStyle(window)
	if SPLASHSCREEN:
		SPLASHSCREEN.hide()
	window.show()
	sys.exit(QAPP.exec_())
