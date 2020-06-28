#!/usr/bin/python
# -*- coding: utf-8-*-

"""BUGS:
resolve_takedata_from_path Fails when more than 10 takes
folder takename: q121.0_s349.0_anim2-t2
    db takename: q121.0_s349.0_anim2_t2

http://en.wikipedia.org/wiki/Kernel_panic
http://en.wikipedia.org/wiki/Sleeping_barber_problem
http://en.wikipedia.org/wiki/Cigarette_smokers_problem
http://en.wikipedia.org/wiki/Dining_philosophers_problem
http://en.wikipedia.org/wiki/Lock_convoy
http://en.wikipedia.org/wiki/Thundering_herd_problem
"""

VERSION = '1.1.4'
# ------------------------------------------------------------------------------
# set sys.path
import imp, os, sys
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

DEMO = False
import subprocess
from socket import gethostname
import qshot
from qshot import Path
import qshot.api.shot as api_shot
import qshot.programs.dragon.config as dconfig
from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id
import qshot.entities.shot.page.shot_actions as shot_actions

class CreateTakeError(Exception):
	pass

SPLASHSCREEN = None
LOCAL_SHOOT = True # 1.1
STATUS_REFACTOR = False

if __name__=='__main__':
	app = QtGui.QApplication([])

	if not SPLASHSCREEN:
		try:
			from random import randint
			files = Path(Path(__file__).parent, 'resources').files('*.jpg')
			img = files[randint(0, len(files)-1)]
			_splash_pix = QtGui.QPixmap(img)
			SPLASHSCREEN = QtGui.QSplashScreen(_splash_pix)
			SPLASHSCREEN.showMessage('Qtake %s'%VERSION, QtCore.Qt.AlignTop|QtCore.Qt.AlignLeft,
						             QtCore.Qt.black)
			SPLASHSCREEN.show()
		except:
			pass
import time
tm = time.time()

import qshot
import qshot.config as CONFIG
import qshot.api._base as api
import qshot.qt.window2 as window2
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons2
RESOURCES = os.path.dirname(__file__) + '/resources/'

import qconfig.environment as qenv
IMGCK = qenv.getenv('imagemagick') + '/convert.exe'
COMMAND = IMGCK + (' -background {0} -fill blue -font Arial'
                   ' -size 1056x704  -pointsize 120 -gravity center'
                   r' label:{1}  {2}')
here = Path(__file__).parent
CALLBACK = here + '/dragon_callback.py'
LOGVIEW = qshot.ROOT_EXTERNAL + '/logview/logview2.pyw'

import qshot.config_tasks as config_tasks
from qshot.ui.sm.create_take_ui import Ui_MainWindow
import qshot.programs.dragon.paths as paths
import qshot.programs.dragon.commands as take_commands
import qshot.programs.dragon.config as dragon_config
import qshot.sm.gui.shotform_config as details_config

IGNORE_AUDIO_DEBUG_HACKALOOBA = True
import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)

print 'imported modules: ', round(time.time()-tm, 3)

class CreateTakeGui(window2.MainWindow):
	take_created = QtCore.pyqtSignal(object)
	take_saved = QtCore.pyqtSignal(object)
	shoot_approved = QtCore.pyqtSignal()
	shoot_finished = QtCore.pyqtSignal()
	__debug = loggers.register_logger(_LOGNAME+'.CreateTakeGui').debug

	def __init__(self,
		         parent=None,
		         projectname  = '',
		         seqname      = '',
		         shotname     = '',
		         shot_id      = None,
		         shot_length  = None,
		         shot_seconds = None,
		         length_with_handles = None,
		         animator     = '',
		         lighting_camera = '',
		         thumbnail    = None,
		         load_take = None,
		         lazy = False,

		         # unittest hacks
		         _show_messageboxes = True):
		if 'QshotWindow' not in str(parent):
			parent
		super(CreateTakeGui, self).__init__(parent, app_id=('qshot', 'CreateTakeGui'))
		set_windows_app_id('Qtake')
		self.__debug('CLEAR_LOGVIEW!')
		self._enableTestShoot = False

		self.DICT = self.__dict__

		# okay, just do it here. We dont wanna have to query database and all that
		# in order to use dragon.cuts,get_cutlist()
		if not length_with_handles and shot_length:
			length_with_handles  = shot_length + 20

		self.args = locals().copy()

		del(self.args['self'], self.args['lazy'], self.args['load_take'], self.args['length_with_handles'])

		self.takes = None
		self.lengths = {
			'shot_no_handles': shot_length,
			'length_with_handles': length_with_handles
		}
		if not lazy:
			self.build()
		self.setWindowTitle('Qtake %s (Qshot %s' % (VERSION, qshot.__version__))
		self.setWindowIcon(qicons2.film.camera.getQIcon())

		# a bit hacky, but hey
		if load_take:
##			# just fetch that cocksucker take from the db over again
##			from qshot.sql.model import Take
##			load_take = Take.find_one(Take.id==load_take['id'])
##			print 'FIND TAKE', load_take, load_take.comment
			self.form.set_edit_mode('edit', reload_takes=True, select_take=load_take)
		else:
			self.form.set_edit_mode('create')


	def build(self):
		self.__debug('')
		self.form = Form(self)
		self.form.signal_save.connect(self.save)
		self.form.signal_shoot_frame.connect(self.fakeShoot)
		self.form.signal_set_status.connect(self.set_status)
		self.form.set_values_from_shot(**self.args)

	def showEvent(self, event):
		if SPLASHSCREEN:
			SPLASHSCREEN.hide()
			SPLASHSCREEN.deleteLater()
		super(CreateTakeGui, self).showEvent(event)

	def restoreWindowSettings(self): #228b save restore settings
		settings = super(CreateTakeGui, self).restoreWindowSettings()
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
		self.__debug('')
		settings = super(CreateTakeGui, self).settingsWrite()
		settings.beginGroup('guiValues')
		#228b save restore settings
		values = self.form.get_values()
		for k in ('animator', 'aperture', 'camera', 'camera_assistant',
				  'iso', 'lens', 'lighting_camera', 'shutter'):
			settings.setValue(k, values[k])
		settings.endGroup()


	def __load():pass

	def GET_SHOTSHIT(self):
		try:
			projectname = self.CURRENT_SHOT['projectname']
			seqname     = self.CURRENT_SHOT['seqname']
			shotname    = self.CURRENT_SHOT['shotname']
		except:
			projectname = self.args['projectname']
			seqname     = self.args['seqname']
			shotname    = self.args['shotname']
		return projectname, seqname, shotname


	def fetch_takes(self):
		self.__debug('')
		from qshot.sql.model import Take
		projectname, seqname, shotname = self.GET_SHOTSHIT()

		self.takes = Take.find(Take.projectname==projectname,
				               Take.shotname==shotname)
		return self.takes


	def get_paths(self, local_shoot=None):
		self.__debug('')
		if not LOCAL_SHOOT: # 1.0.4
			local_shoot = False
		elif local_shoot is None:
			local_shoot = self.is_local_shoot()
		projectname, seqname, shotname = self.GET_SHOTSHIT()
		return paths.get_paths(projectname, seqname, shotname,
				               self.form.gui.f_layer.currentText(),
				               self.form.gui.f_takenum.value(),
				               local_shoot = local_shoot,
		                       get_audio = True)

	# 1.0.3
	def is_local_shoot(self):
		if not LOCAL_SHOOT:
			return False
		if self.form.current_take:
			return self.form.current_take['local_shoot'] and not self.form.current_take['moved']
		else:
			if not LOCAL_SHOOT: # 1.1
				print 'Warning: Local shoot is disabled'
				return False
			return self.form.gui.cb_local_shoot.isChecked()


	def load_take(self):
		self.form.set_edit_mode(edit, reload_takes=True, select_take=load_take)

	def __commands(): pass

	def open_dir(self):
		self.__debug('')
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

	def copy_path(self):
		self.__debug('')
		self.__debug(self, x)
		paths = self.get_paths()
		root = paths['root']
		if not root.exists():
			QtGui.QMessageBox.warning(self.form.gui.centralwidget,
						              'Missing Folder', '%s does not exist.' % root,
						              QtGui.QMessageBox.Ok)
##		root = Path(paths['root'])
##			return
##			reply = QtGui.QMessageBox.question(self,
##		                        'Missing Folder', '%s does not exist. Do you want to create it now?'%root,
##		                        QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
##		                        QtGui.QMessageBox.No)
##		if reply==QtGui.QMessageBox.Yes
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(str(paths['root']).replace('/','\\'))


	def create_take(self, create_db=True, create_files=True):
		self.__debug('')
		if CONFIG.devoptions.CREATE_TAKE_REFACTOR:
			import qshot.sm.take.create_take as create
		else:
			import qshot.programs.dragon.create_take as create

		paths = self.get_paths()

		# test database connection here, BUT MAKE IT WORK ANYWAY!!!
		if paths['xml'].exists():
			# 1.0.4 DANGER: Test both local and server, or database
			AngryBobby(self, message='Take already exists', showCancel=False)
			# todo: Maybe we should still make sure it's registered in database
			return

		local_shoot = self.is_local_shoot()# 1.0.4

		if not local_shoot and LOCAL_SHOOT: # 1.0.3
			reply = QtGui.QMessageBox.question(self, 'Creating take on server',
			                                   ('Local shoot is off. Are you sure you want to\n'
			                                   'create a take on the server?'),
			                                   QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
			                                   QtGui.QMessageBox.No)
			if reply == QtGui.QMessageBox.No:
				return

		if 'q666' not in self.args['seqname'] and self.args['projectname'] != qshot.KARDEMOMMEBY:
			# Stupid SubShot hack - no time to dfeal with this properly
			if not self._validate_xsheet(paths['xsheet']):# and :
				return

		if not self.form.gui.f_layer.currentText():
			QtGui.QMessageBox.warning(self, 'Error', 'Please select layer',
						              QtGui.QMessageBox.Ok)
			return

		if 1: # try except
			def _on_error(message):
				return AngryBobby(self, 'Create Take Error', message, showCancel=False)

			# 2.3.7
			def do_create():
				new_take = create.create_take_db(
					self.args['projectname'],
					self.args['seqname'],
					self.args['shotname'],
					layer        = self.form.gui.f_layer.currentText(),
					takenum      = self.form.gui.f_takenum.value(),

					# 1.3.4
					animator         = self.form.get('animator'),
					lighting_camera  = self.form.get('lighting_camera'),
					camera_assistant = self.form.get('camera_assistant'),

					lens             = self.form.get('lens'),
					camera           = self.form.get('camera'),
					comment          = self.form.get('comment'),
					aperture         = self.form.get('aperture'),
					shutter          = self.form.get('shutter'),
					iso              = self.form.get('iso'),

					create_files = create_files,
					paths        = paths,
					copy_xsheet  = paths['xsheet'].exists(),
					local_shoot  = local_shoot, # 1.1

					error_callback=_on_error)
				return new_take

			try:
				new_take = do_create()
			except Exception as err:
				self.show_proper_error(err)
				err.message = err.__class__.__name__ + ': ' + err.message
				# raise original exception, for proper logging and such
				raise CreateTakeError, err, sys.exc_info()[2]
				return
				# /2.3.7

			if not new_take:
				return

			self.take_created.emit(new_take)
			self.form.set_edit_mode('edit', reload_takes=True,
						            select_take=new_take)
			if self.args['_show_messageboxes']:
				self.showInformation('Happy', 'Take created')

			if self.form.gui.cb_auto_launch.isChecked():
				self.form.dragon_launch('take')

	def keyPressEvent(self, event):
		try:
			takename = self.form.current_take.code
		except:
			takename = ''
		keyPress = QtCore.QEvent.KeyPress
		if event.type() == QtCore.QEvent.KeyPress\
		   and event.key() == Qt.Key_Enter\
		   and ('qshot-dev' in __file__\
				or 'q666.6' in takename):
			self.shoot()
		elif event.modifiers() & Qt.ControlModifier:
			if event.key()==Qt.Key_W:
				self.close()

		super(CreateTakeGui, self).keyPressEvent(event)


	def _validate_xsheet(self, xsheet_path):
		if not self.args['_show_messageboxes']:
			return True
		self.__debug('')
		# todo: also check audio
		if not xsheet_path.exists():
			message =(
				"Could not find any X-Sheet take in the expected location:\n%s"
				"\n\nIf you create the take, you'll have to create any required "
				"X-Sheet data in the actual animation take."
				"\n\nAre you sure you want to continue?") % xsheet_path

			ask = QtGui.QMessageBox.question(self, 'Missing Xsheet',
						                     message,
						                     QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
						                     QtGui.QMessageBox.Yes)
			if ask == QtGui.QMessageBox.No:
				return False
		return True


	def fakeShoot(self):
		if not self._enableTestShoot:
			ask = QtGui.QMessageBox.question(self, 'Testy',
						                     'Do you want to enable creating test frames?',
						                     QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
						                     QtGui.QMessageBox.Yes)
			if ask == QtGui.QMessageBox.No:
				return False
			else:
				self._enableTestShoot = True

		self.__debug('')
		import qshot.lib.qpath.qpath as qpath
		reload(qpath)
		self.setCursor(QtCore.Qt.BusyCursor)

		paths = self.get_paths()

		if not paths['take_dir'].exists():
			AngryBobby(self, 'Oh dear lord',
					   'Create the take first, you mongrel',
					   showCancel=False)
			return

		self.form.click.play()
		shoot_test_frame(paths)

##		# auto refresh qshot's take data
##		if self.form.gui.shoot_frames_refreshCheckBox.isChecked():
##			self.form.scan_scene()
##			self.take_saved.emit(self.form.current_take)

		self.setCursor(QtCore.Qt.ArrowCursor)

	def set_status(self, status):
		if status in ('omt','rej'):
			import qshot.api.take as api_take
			take = self.form.current_take
			if not take:
				QtGui.QMessageBox.information(self, 'Error',
								              'Please select a take first',
								              QtGui.QMessageBox.Ok)
				return
			api_take.update(take, status = status)
			self.take_saved.emit(take)
		elif status=='apr':
			take_commands.ApproveShoot(self.CURRENT_SHOT, widget=self)
			self.shoot_approved.emit()
		elif status=='fin':
			take_commands.FinishShoot(self.CURRENT_SHOT, widget=self)
			self.shoot_finished.emit()

	def save(self):
		if self.form._setting_initial_values:
			return
		if not self.form.current_take:
			#QtGui.QMessageBox.critical(self, 'Error', 'No take loaded',
			#				  QtGui.QMessageBox.Ok)
			return
		self.__debug('')
##			AngryBobby(self, message=("Something isn't working.\n"
##			                          "Please tell Jo that error 82912 ocurred"))

		take = self.form.current_take
		gui = self.form.gui

		status = gui.f_status.getValue()
		if status:
			take_commands.set_take_status(take, status, widget=self)
			status = status.code

		args = dict(
			lens     = qth.getValue(gui.f_lens),
			camera   = qth.getValue(gui.f_camera),
			shutter  = qth.getValue(gui.f_shutter),
			iso      = qth.getValue(gui.f_iso),
			aperture = qth.getValue(gui.f_aperture),
			comment  = qth.getValue(gui.f_comment),
			animator = qth.getValue(gui.f_animator),
			lighting_camera  = qth.getValue(gui.f_lighting_camera),
			camera_assistant = qth.getValue(gui.f_camera_assistant))
		import qshot.api.take as api_take
		api_take.update(take, commit=True, **args)
		self.take_saved.emit(take)

	def finish_shoot(self, *x):
		reload(take_commands)
		take_commands.FinishShoot(self.args['shot_id'], widget=self)
		self.take_apr_fin.emit('apr/fin')

	# 2.3.7
	def show_proper_error(self, err):
		if str(err).startswith('edit_in and/or edit_out not set'):
			message = ('Some shots in sequence %s are missing\nframe numbers '
					   ' in the Edit In/Out fields.\nPlease fix this.')\
				% err.SEQNAME
			QtGui.QMessageBox.warning(self, 'Qtake Error', message,
						              QtGui.QMessageBox.Ok)
			return
		message = ('An error has ocurred. The original error message was:<br><br>'
				   '<font color=yellow><b>%s</b></font><br><br>'
				   'Please note that the take <i>may</i> have been created on disk, <br>'
				   'but submitting it to the database failed. If so, you can go on<br>'
				   'shooting, but please alert Jo immediately.<br><br>'
				   '\nIn either case, please email the complete message below to jo@qvisten.no')\
			% str(err)
		from qshot.lib.error_handling import stacktrace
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
		# /2.3.7



import qshot.sm.gui.shotform as shotform
class Form(QtCore.QObject, shotform._FormBase):
	signal_shoot_frame = QtCore	.pyqtSignal()
	signal_save = QtCore.pyqtSignal()
	signal_set_status = QtCore.pyqtSignal(str)

	__debug = loggers.register_logger(_LOGNAME+'.CreateTakeGui').debug

	def __init__(self, daddy):
		self.__debug('')
		super(Form, self).__init__(daddy)
		self.DICT = self.__dict__
		self.form = self
		self.DADDY = daddy
		self._setting_initial_values = False
		self.takes = None
		self.current_take = None
		self.shotCompleter = None

		self._build()
		self._connect_slots()


	def _build(self):
		self.__debug('')
		self.gui = Ui_MainWindow()
		self.gui.setupUi(self.DADDY)
		self.gui.b_approve.hide()

		if not DEMO:
			for k in ('shoot_frames_label1', 'shoot_frames_label2', 'shoot_frames_spinBox'):
				if hasattr(self.gui, k):
					getattr(self.gui, k).hide()

##		statuses = config_tasks.get_statuses('Take', self.DADDY.args['projectname'])
##		#statuses = config_tasks.get_statuses('Task', self.DADDY.args['projectname'], 'shoot')
##		self.gui.f_status.addItems(statuses)

		self.gui.f_animator.view().setMinimumWidth(100)
		self.gui.f_animator.view().setMinimumHeight(125)
		self.gui.f_aperture.view().setMinimumHeight(320)
		self.gui.f_shutter.view().setMinimumHeight(550)
		self.gui.f_lens.view().setMinimumHeight(525)
		self.gui.f_camera.view().setMinimumHeight(330)
		self.gui.f_camera.view().setMinimumWidth(120)

		self._fill_combos()

		# hide deprecated/demo stuff
		if not DEMO:
			for k in ('b_open_in_qshot', 'b_play', 'shoot_frames_refreshCheckBox',
					  'shoot_frames_thumbnailCheckBox',
					  'f_take_id','f_shot_id', 'shoot_frames_spinBox'):
				if hasattr(self.gui, k):
					getattr(self.gui, k).hide()

		for k in ('b_copy_path', 'b_sync_server', 'shotStatusLabel',
				  'b_refresh_qshot', 'f_status'):
			if hasattr(self.gui, k):
				getattr(self.gui, k).hide()

		if not LOCAL_SHOOT:
			self.gui.label_local_shoot.setText('Path')
			self.gui.label_local_shoot.setMinimumWidth(35)
			self.gui.label_server_shoot.hide()
			self.gui.f_path_server.hide()
			self.gui.l_main_layer.hide() # 1.1
			self.gui.f_main_layer.hide()
			self.gui.cb_local_shoot.setDisabled(True)
			self.gui.l_local_shoot.setDisabled(True)


		self.statusButtons = {
			'rej': self.gui.b_reject,
			'omt': self.gui.b_omit,
			'apr': self.gui.b_approve,
			'fin': self.gui.b_finish_shot
		}
		if not STATUS_REFACTOR:
			for b in self.statusButtons.values():
				b.setCheckable(False)


	def _fill_combos(self):
		#cameras = dragon_config.get_cameras()
		cameras = [
			'Canon 7D Mk2',
			'Canon 7D MgLantern',
			'Canon 90D',
			'Canon 77D',
			'Canon EOS-R',
			'Nikon Z50',
			'Sony A6600',
			'Olympus'
		]
		lenses = dragon_config.get_lenses()

		self.gui.f_shutter.addItem('')
		for x in dragon_config.SHUTTER:
			self.gui.f_shutter.addItem(x)

		self.gui.f_camera.addItem('')
		for x in cameras:
			self.gui.f_camera.addItem(x)
		self.gui.f_lens.addItem('')
		for x in lenses:
			self.gui.f_lens.addItem(x)

		self.gui.f_animator.addItem('')
		for x in details_config.get_animators(self.DADDY.args['projectname']):
			self.gui.f_animator.addItem(x)

		self.gui.f_camera_assistant.clear()
		self.gui.f_camera_assistant.addItem('')
		self.gui.f_camera_assistant.addItem('Maren')
		self.gui.f_camera_assistant.addItem('Nicolai')
		self.gui.f_camera_assistant.addItem('Maren/Nicolaiuts')

	def clear(self, *x): # not in use
		if self.gui.mode_edit.isChecked():
			ask = QtGui.QMessageBox.question(self.gui.centralwidget, 'Are you sure?',
						                     ('This will remove all entered data from this take in Qshot.\n'
						                      'Are you sure you want to continue?'),
						                     QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
						                     QtGui.QMessageBox.No)
			if ask == QtGui.QMessageBox.No:
				return

		for k,w in self.gui.__dict__.items():
			if k.startswith('f_') and isinstance(w, QtGui.QComboBox)\
			   and k != 'f_layer':
				w.setCurrentIndex(0)
		self.gui.f_comment.setValue('')

	if STATUS_REFACTOR:
		def _statusButton_setChecked(self, what, state):
			self.statusButtons[what].blockSignals(True)
			self.statusButtons[what].setChecked(state)
			self.statusButtons[what].blockSignals(False)

		def _on_statusButton_clicked(self, what):
			if not self.current_take and what in ('apr','rej'):
				self._statusButton_setChecked(what, False)
				QtGui.QMessageBox.information(self.gui.centralwidget, 'Error',
								              'Please select a take first',
								              QtGui.QMessageBox.Ok)
				return
			self._on_statusButton_clicked.emit(what)

		def set_status_buttons(self, what):
			shot, take, shoot_task = self.DADDY.CURRENT_SHOT, self.current_take
			shoot_task = [t for t in shot.tasks if t.step=='shoot']

			self._statusButton_setChecked('omt', take and take.status=='omt')
			self._statusButton_setChecked('rej', take and take.status=='rej')
			self._statusButton_setChecked('apr', shoot_task and shoot_task[0].status=='apr')
			self._statusButton_setChecked('fin', shoot_task and shoot_task[0].status=='fin')


	def _connect_slots(self):
		self.__debug('')
##		self.gui.b_open_dir.clicked[bool].connect(self.DADDY.open_dir)
##		self.gui.b_copy_path.clicked[bool].connect(self.DADDY.copy_path)
		#self.gui.button_publish_take.connect(self.publish_take)
		if STATUS_REFACTOR:
			self.gui.b_reject.clicked.connect(     lambda *x: self._on_statusButton_clicked('rej'))
			self.gui.b_omit.clicked.connect(       lambda *x: self._on_statusButton_clicked('omt'))
			self.gui.b_approve.clicked.connect(    lambda *x: self._on_statusButton_clicked('apr'))
			self.gui.b_finish_shot.clicked.connect(lambda *x: self._on_statusButton_clicked('fin'))
		else:
			self.gui.b_reject.clicked.connect(     lambda *x: self.signal_set_status.emit('rej'))
			self.gui.b_omit.clicked.connect(       lambda *x: self.signal_set_status.emit('omt'))
			self.gui.b_approve.clicked.connect(    lambda *x: self.signal_set_status.emit('apr'))
			self.gui.b_finish_shot.clicked.connect(lambda *x: self.signal_set_status.emit('fin'))

##		def daf(*x):
##			self.DADDY.create_take(create_db=True, create_files=True)
		self.gui.b_create.clicked[bool].connect(
		    lambda *x: self.DADDY.create_take(create_db=True, create_files=True))
##		self.gui.b_refresh_qshot.clicked[bool].connect(lambda x: self.scan_scene())

##		self.gui.actionShow_LogWindow.triggered[bool].connect(lambda *x: os.startfile(LOGVIEW))
##		self.gui.actionShow_CutList.triggered[bool].connect(
##		    lambda x: show_cuts(self.gui.widget,
##		                        self.gui.label_shotname.text()))

		self._signalProxies = []
		for combo in ('f_animator', 'f_lighting_camera', 'f_camera_assistant',
				      'f_lens', 'f_camera', 'f_aperture', 'f_shutter', 'f_iso'):
			widget = getattr(self.gui, combo)
			# todo: Handle currentIndexChanged and textChanged signals together
			widget.currentIndexChanged.connect(lambda *x: self.signal_save.emit())
			def oh_but_for_fucks_sake(*x):
				self.signal_save.emit()
			import qshot.qt.delayedSignalProxy
			delayedSignal = qshot.qt.delayedSignalProxy.SignalProxy(
				widget.lineEdit().textEdited,
				delay=0.9,
				slot=oh_but_for_fucks_sake)
			self._signalProxies.append(delayedSignal)

			#import qshot.qt.delayedSignalProxy
			#widget.lineEdit().textChanged.connect(lambda *x: self.signal_save.emit())

##		self.gui.f_status.signal_combo_changed.connect(lambda *x: self.signal_save.emit())

		self.gui.f_layer.currentIndexChanged.connect(self.set_path)
		self.gui.f_layer.lineEdit().textChanged.connect(self.set_path)
		self.gui.f_layer.currentIndexChanged[str].connect(self.set_layer)
		self.gui.f_takenum.valueChanged.connect(self.set_path)
		self.gui.cb_local_shoot.clicked.connect(self.set_path) # 1.0.3

		self.gui.mode_create.clicked.connect(
			lambda x: self.set_edit_mode('create'))

		self.gui.mode_edit.clicked.connect(
			lambda x: self.set_edit_mode('edit'))

		self.gui.take_combo.currentIndexChanged.connect(
			lambda num: self._set_take_from_combo(num))

		self.gui.button_select_shot.clicked.connect(
			lambda *x: self.show_shot_completer())

		self.gui.cb_local_shoot.clicked[bool].connect(
			self._on_localshoot_button_clicked) # 1.0.3

		self.click = Click(self)
		self.gui.button_shoot.clicked[bool].connect(
						lambda *x: self.signal_shoot_frame.emit())

##		self.gui.f_comment.valueChanged.connect(
##		    lambda *x: self.set_dirty(True))
		def comment_lost_focus(*x):
			if self.gui.f_comment.hasChanged():
				self.signal_save.emit()
		self.gui.f_comment.looseFocus.connect(comment_lost_focus)

		self.gui.b_dragon.clicked.connect(self.dragon_launch)
		self.gui.b_open_dir.clicked.connect(self.DADDY.open_dir)
		self.gui.cb_force_launch.clicked[bool].connect(self.set_force_launch)

	def dragon_launch(self, what, kill_dragon=None):
		if not what:
			if not self.current_take:
				what = 'Shot'

		if what=='Shot':
			path = self.DADDY.get_paths()['scene_dir']
		else:
			path = self.DADDY.get_paths()['take_dir']

		if not path.exists():
			QtGui.QMessageBox.warning(self.gui.centralwidget, 'Error',
									  'Cannot find %s.\nMaybe the take hasnt been created yet?'%path,
									  QtGui.QMessageBox.Ok)
		else:
			if kill_dragon is None:
				kill_dragon = self.gui.cb_force_launch.isChecked()

			dragon_running = 'Dragonframe.exe' in subprocess.check_output('TASKLIST')
			if dragon_running:
				if kill_dragon:
					shot_actions.kill_dragonframe()
				else:
					QtGui.QMessageBox.warning(self.gui.centralwidget, 'DragonFrame already running',
											  ("Cannot launch a take in DragonFrame as long as it is already running."
											   " You can choose to kill it before launching the next take by enabling 'Force Launch'."),
											  QtGui.QMessageBox.Ok)
					return

			version = self.form.gui.combo_dragonframe_version.currentText()
			if version=='DragonFrame 4':
				subprocess.Popen(r'"C:\Program Files\DZED\Dragonframe 4\Dragonframe.exe" "%s"' % path)
			else:
				subprocess.Popen(r'"C:\Program Files (x86)\DZED\Dragonframe\Dragonframe.exe" "%s"' % path)

	def set_force_launch(self, state):
		if state:
			reply = QtGui.QMessageBox.question(self.gui.centralwidget,
											   'DragonSlayer',
											   ('Are you sure you want to enable killing DragonFrame in order to launch takes more quickly?'
												' DragomnFrame auto saves every minute, so this is usually safe'),
											   QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
											   QtGui.QMessageBox.No)
			if reply==QtGui.QMessageBox.No:
				self.gui.cb_force_launch.blockSignals(True)
				self.gui.cb_force_launch.setChecked(False)
				return

	def _handle_commands(self, what):
		self.__debug('')
		print 'LENGTH IS DEPRECATED' # breakpoint 2015-09-02
##		lengths = self.DADDY.lengths
##		if what=='set_length_default':
##			if 'anim' in self.get('layer'):
##				self.gui.f_length.setValue(lengths['length_with_handles'])
##			else:
##				self.gui.f_length.setValue(1)
##		elif what=='set_length_shot_no_handles':
##			self.gui.f_length.setValue(lengths['shot_no_handles'])
##		elif what=='set_length_shot':
##			self.gui.f_length.setValue(lengths['length_with_handles'])


	def show_shot_completer(self):
		self.__debug('')
		if not self.shotCompleter:
			import qshot.qt.omnibar.omnibar_shots as omshots

			loader = omshots.DataLoader()
			sm = self.shotCompleter = omshots.ShotOmnibar(self.DADDY, loader)

			sm.setMaximumSize(QtCore.QSize(200,25))
			sm.setMinimumSize(QtCore.QSize(200,25))
			sm._view.setMinimumWidth(250)
			sm._view.setMaximumHeight(250)
			print 'Built shotCompleter', sm
		self.shotCompleter.show()
		self.shotCompleter.raise_()
		self.shotCompleter.setFocus()
		self.shotCompleter.somethingSelected.connect(self._omnibar_shot_selected)
		point = QtGui.QCursor.pos()
		self.shotCompleter.move(point.x()-10, point.y()+10)

	def _omnibar_shot_selected(self, x):
		if not x:
			return
		self.shotCompleter.hide()
		self.__debug('_omnibar_shot_selected > call load_shot')
		ARGS = take_commands.extract_args_from_shot(x)
		self.set_values_from_shot(**ARGS)
##			text = parent.text().split(' ')
##			text.append(x['code'])
##			text = ' '.join(sorted(set(text)))
##			parent.setText(text)


	def load_takes_in_combo(self, *x):
		self.__debug('')
		# todo: Move all of this up and just use signals
		# there are lots of other places where we may load the takes from
		self.takes = self.DADDY.fetch_takes()
		if not self.takes:
			# force set to create mode if currently in edit mode
			self.set_edit_mode('create')

		self.gui.take_combo.blockSignals(True)
		self.gui.take_combo.clear()
		self.gui.take_combo.addItem('')
		for t in self.takes:
			self.gui.take_combo.addItem(t.code)
		self.gui.take_combo.blockSignals(False)


	def set_values_from_shot(self, shotname='', animator='', lighting_camera='',
		                     camera_assistant='', status='', thumbnail='',
		                     shot_length=0, shot_seconds='', shot_id=None,
		                     **kwargs):
		self.DADDY.CURRENT_SHOT = locals().copy()
		self.DADDY.CURRENT_SHOT['code'] = shotname # hacky ugly shit
		self.DADDY.CURRENT_SHOT['projectname'] = 'solan3'
		if not shot_id:
			shot_id
		self.DADDY.CURRENT_SHOT['id'] = shot_id
		del(self.DADDY.CURRENT_SHOT['self'], self.DADDY.CURRENT_SHOT['kwargs'])
		self.DADDY.CURRENT_SHOT.update(kwargs)

		self.__debug('')
		self._setting_initial_values = True
		self.gui.label_shotname.setText(shotname)

##		qth.setValue(self.gui.f_status, status, True)
		qth.setValue(self.gui.f_animator, animator, True)
		qth.setValue(self.gui.f_lighting_camera, lighting_camera, True)
		qth.setValue(self.gui.f_camera_assistant, camera_assistant, True)
		qth.setValue(self.gui.f_layer, '', True)

		if thumbnail:
			self.gui.button_shoot.setSource(thumbnail['thumbnail'],
						                    thumbnail['filmstrip'])
		else:
			self.gui.button_shoot.setIcon(
				qicons2.Icon(qshot.storage(what='placeholders')+"/IndianHeadTestPattern16x9.png").getQIcon())

		self.set_dirty(False)
		self.gui.label_layer_take.setText('No Take Loaded')
		self.gui.label_layer_take.setStyleSheet('color:grey')

		if shot_length and shot_seconds:
			self.gui.label_length.setText('%i frames/%s' % (shot_length, shot_seconds))

		self.set_path()
		self.load_takes_in_combo()
		self._setting_initial_values = False

		if STATUS_REFACTOR:
			self.set_status_buttons('omt')
			self.set_status_buttons('rej')
			self.set_status_buttons('apr')
			self.set_status_buttons('fin')



	def _set_take_from_combo(self, num):
		self.__debug('')
		self._setting_initial_values = True
		if num==0:
			qth.setValue(self.gui.f_layer, '', True)
			#self.clear()
			return
		take = self.takes[num-1]
		self.current_take = take
		if take.thumbnail:
			self.gui.button_shoot.setSource(take.thumbnail['thumbnail'],
						                    take.thumbnail['filmstrip'])
		else:
			icon =  qicons2.Icon(qshot.storage(what='placeholders')+"/IndianHeadTestPattern16x9.png").getQIcon()
			self.gui.button_shoot.setIcon(icon)

		for k in ('layer', 'takenum', 'animator', 'lighting_camera',
				  'camera_assistant', 'lens', 'camera', 'aperture',
				  'shutter', 'iso', 'comment'):
			print k,
			self.set_widget_value_qtake(k, take[k], True)
		self.set_widget_value_qtake('take_id', take['id'])

		longest_length = (take.length_full,take.length_real)[take.length_real>take.length_full]
##		self.set_widget_value_qtake('length', longest_length)
##		self.gui.f_status.setValue(take['status'])

		self.gui.label_layer_take.setText('%s, take %s' % (self.current_take['layer'],
				                                           self.current_take['takenum']))
		self._setting_initial_values = False
		if not take.created:
			QtGui.QMessageBox.warning(self.gui.widget, 'Planned Take',
						              ('The selected take is planned, but does not exist on disk.\n'
						               'Creating planned takes does not work yet.'),
						              QtGui.QMessageBox.Ok)
		self.set_path()

		self.set_local_shoot(take['local_shoot']) # 1.0.3

		if STATUS_REFACTOR:
			self.set_status_buttons('omt')
			self.set_status_buttons('rej')



	def get_values(self):
		self.__debug('')
		values = {}
		for k, widget in self.gui.__dict__.items():
			if k.startswith('f_'):
				if hasattr(widget, 'getValue'):
					values[k[2:]] = widget.getValue()
				else:
					values[k[2:]] = qth.getValue(widget)
		return values


	def get(self, key, default=-666):
		self.__debug('')
		values = self.get_values()
		if key not in values and default==-666:
			raise KeyError('%s #9398'%key)
		return values.get(key, default)


	def set_layer(self, what):
		pass


	def _on_widget_lost_focus(self, widget, value):
		"""Called when ``looseFocus`` is emitted by the EditWidgets.
		This fires off ``save``."""
		self.__debug('')
		if not self._dirty:
			return
		key = widget.objectName()[2:]

		if widget._defaultValue in (None, '') and value in (None,''):
			return
		if widget._defaultValue != value:
			self.signal_save.emit()
		if hasattr(widget, 'setDirty'):
			widget.setDirty(False)


	def set_dirty(self, state, caller=''):
		self.__debug('')
		if self.gui.mode_create.isChecked():
			state = False
		self._dirty = state


	def set_path(self, *x):
		self.__debug('')
		try:
			paths_local  = self.DADDY.get_paths(local_shoot=True)
			paths_server = self.DADDY.get_paths(local_shoot=False)
			self.gui.f_path.setText(paths_local['take_dir'])
			self.gui.f_path_server.setText(paths_server['take_dir'])
		except Exception as err:
			if 'qshot-dev' in __file__:
				err.message = err.__class__.__name__ + ': ' + err.message
				raise CreateTakeError, err, sys.exc_info()[2]
			else:
				self.gui.f_path.setText(repr(err))

	# 1.1
	def set_local_shoot(self, state):
		if not LOCAL_SHOOT:
			return
		if not state:
			self.gui.cb_local_shoot.setChecked(False)
		else:
			self.gui.cb_local_shoot.setChecked(True)
		self._on_localshoot_button_clicked(state)

	# 1.0.3
	def _on_localshoot_button_clicked(self, state, force=False):
		if not LOCAL_SHOOT:
			return
##		if self.current_take and not False:
##			QtGui.QMessageBox.critical(self.gui.centralwidget,
##			                           'Sorry, too late for that',
##			                           'Cannot change this after a take has been created',
##			                           QtGui.QMessageBox.Ok)
##		if not state:
##			self.gui.b_sync_server.hide()
##		else:
##			self.gui.b_sync_server.show()
		QtGui.QApplication.processEvents() # ok


	def set_edit_mode(self, mode, reload_takes=True, select_take=None):
		self.__debug(str(mode))
		if hasattr(self, 'HACKFUCK'):
			return
		gui = self.gui
##		if mode=='edit' and not select_take:
##			gui.form.setDisabled(True)
##			gui.groupBox_2.setDisabled(True)
##		else:
##			gui.form.setEnabled(True)
##			gui.groupBox_2.setEnabled  (True)

		if mode=='edit':
			#228b
			#self.gui.shotStatusLabel.setEnabled(True)
			#self.gui.f_status.setEnabled(True)

			self.gui.cb_local_shoot.setEnabled(False) # 1.0.3
			self.HACKFUCK = True
			self.gui.mode_edit.setChecked(True)
			self.gui.mode_edit.clicked.emit(True)
			del(self.HACKFUCK)
			self.gui.b_create.setStyleSheet(BUTTON_STYLESHEET['disabled'])
##			self.gui.b_copy_path.setStyleSheet(BUTTON_STYLESHEET['grey'])
##			self.gui.b_open_dir.setStyleSheet(BUTTON_STYLESHEET['grey'])
##			self.gui.b_refresh_qshot.setStyleSheet(BUTTON_STYLESHEET['grey'])
			self.gui.label_layer_take.setStyleSheet('')
		else:
			#228b
##			self.gui.shotStatusLabel.setEnabled(False)
##			self.gui.f_status.setEnabled(False)
##			qth.setValue(self.gui.f_status, 0, True)

			self.gui.cb_local_shoot.setEnabled(True) # 1.0.3
			self.set_local_shoot(True) # 1.0.3
			self.HACKFUCK = True
			self.current_take = None # oh dagg
			if select_take:
				qth.setValue(self.gui.f_take_id, select_take['id'])
			else:
				qth.setValue(self.gui.f_take_id, None)

			self.gui.mode_create.setChecked(True)
			try:
				self.gui.mode_create.clicked.emit(True)
			except:
				pass
			del(self.HACKFUCK)
			self.gui.b_create.setStyleSheet(BUTTON_STYLESHEET['blue'])
##			self.gui.button_finish_take.setStyleSheet(BUTTON_STYLESHEET['disabled'])
##			self.gui.b_open_dir.setStyleSheet(BUTTON_STYLESHEET['disabled'])
##			self.gui.b_refresh_qshot.setStyleSheet(BUTTON_STYLESHEET['disabled'])
			self.gui.label_layer_take.setText('No Take Loaded')
			self.gui.label_layer_take.setStyleSheet('color:grey')

		if dragon_config.DRAGON_SET_APERTURE:
			self.gui.f_aperture.setDisabled(mode=='edit')

		for k in 'f_layer f_takenum'.split(' '): #  f_shutter f_iso # PUSH DOWN
			widget = getattr(self.gui, k)
			widget.setDisabled(mode=='edit')

		self.gui.take_combo.setEnabled(mode=='edit')

		if reload_takes and mode=='edit':
			self.load_takes_in_combo()
		if select_take:
			#if isinstance(select_take, dict):
			#	select_take = select_take['code']
			qth.setValue(self.gui.take_combo, select_take['code'])
			qth.setValue(self.gui.f_take_id, select_take['id'])

		self.set_path()


	def scan_scene(self, refresh_thumbnail=None):
		self.__debug('')
		import qshot.programs.dragon.scan_scene as scan
		reload(scan)
		#if refresh_thumbnail is None:
		#	refresh_thumbnail = self.gui.shoot_frames_thumbnailCheckBox.isChecked()
		scan.scan_takedir(self.current_take)
		self.DADDY.take_saved.emit(self.current_take)
		# just do it, blah blah blah
		from qshot.sql.model import Take
		take = Take.find_one(Take.id==self.current_take['id'])
		status = {
			'ip': 'In Progress',
			'rdy': 'Ready'
			}.get(take.status, take.status)
##		qth.setValue(self.gui.f_status, status, True)



class Click(QtCore.QObject):

	def __init__(self, soundFile, parent=None):
		super(Click, self).__init__(parent)

		self.soundFile = soundFile
		from PyQt4.phonon import Phonon
		self.mediaObject = Phonon.MediaObject(self)
		self._audioOutput = Phonon.AudioOutput(Phonon.MusicCategory, self)
		self._path = Phonon.createPath(self.mediaObject, self._audioOutput)
		self.mediaSource = Phonon.MediaSource(RESOURCES + 'camera-shutter-click-03.mp3')
		self.mediaObject.setCurrentSource(self.mediaSource)

	def play(self):
		self.mediaObject.stop()
		self.mediaObject.seek(0)
		self.mediaObject.play()




class AngryBobby(QtGui.QDialog):
	clicked = QtCore.pyqtSignal(str)
	def __init__(self, parent=None,
		         title='Error',
		         message="I'm Angry Now",
		         more_text = '',
		         buttons = None,
		         showOk = True,
		         showYes = False,
		         showCancel = True
		         ):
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
		self.gui.message.setTextInteractionFlags(Qt.TextSelectableByMouse)
		import qshot.icons2 as qicons2
		self.gui.unicorn.setPixmap(qicons2.icons.rails_unicorn.getQPixmap())
		self.setWindowIcon(qicons2.icons.rails_unicorn.getQIcon())

		#self.gui.message.setText(message)
		#if more_text:
		#	self.gui.plainTextEdit.setPlainText(more_text)
		#else:
		#	self.gui.plainTextEdit.hide()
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

##		self.gui.buttonBox.accepted.connect(lambda *x: self.onClicked('Ok'))
##		self.gui.buttonBox.rejected.connect(lambda *x: self.onClicked('Cancel'))

		self.buttons = {}
		if buttons:
			layout = self.gui.buttonArea.layout()
			buttons.reverse()
			for label in buttons:
				self.buttons[label] = QtGui.QPushButton(label)
				self.gui.buttonArea.layout().insertWidget(1, self.buttons[label])
				self.buttons[label].clicked.connect(lambda *x: self.onClicked(label))
				#self.resultCodes[label] = resultCode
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
		#self.clicked.emit(what)
		#print what, self.resultCodes[what]
		#self.setResult(self.resultCodes[what])
		self.resultText = what
		self.close()

	def copyMessage(self):
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(self.gui.plainTextEdit.toPlainText())


def show_cuts(parent, shotname):
	page_config = {'app_id': ('qScripts', 'Qshot_2.2.3'),
		           'config_global': {},
		           'project': {u'code': u'hakkebakke',
		                       u'id': 958,
		                       u'name': u'Hakkebakkeskogen',
		                       u'project_type': u'Feature Film',
		                       u'status': u'Active'},
		           'projectname': u'hakkebakke',
		           'viewLayout_box': False,
		           'viewLayout_card': False}
	from qshot.entities.smcuts.page.smcuts_tab import SmCutsTab

	dialog = QtGui.QDialog(parent)
	lay = QtGui.QVBoxLayout(dialog)
	widget = SmCutsTab(dialog, page_config, 'qtake')
	lay.addWidget(widget)
	dialog.resize(1100, 500)
	dialog.show()
	widget.load(shotname.split('_')[0])


def shoot_test_frame(paths):
	files = paths['exposure_dir'].files('*.jpg')
	i = len(files)+1
	raw_ext = dconfig.RAW_EXT
	jpg = Path(paths['frame'] % (i, 'jpg'))
	raw = Path(paths['frame'] % (i, raw_ext))
	hq  = Path(paths['frame'] % (i, raw_ext))

	for color, type, path in [('lightblue','jpg', paths['frame'] % (i, 'jpg')),
		                      ('yellow',    'hq',  paths['frame_hq'] % (i, 'jpg'))]:
		path = Path(path)
		path.parent.mkdir()
		text = '"%s - %s"' % (i, paths['take_name']+' '+type)
		imagemagick = COMMAND.format(color, text, path)
		import subprocess
		process = subprocess.Popen(imagemagick)
		# wait for ImageMagick process to finish before calling copy operations
		process.communicate()
		#if 'JPEG' in path:
		#	path.rename(path.replace('.JPEG','.cr2'))
	Path(paths['frame'] % (i, raw_ext)).write('')
	jpg.copy(Path(paths['frame_feed'] % (i, 'jpg')), overwrite=True)
	raw.write('')
	_write_xml(paths, i)


def _write_xml(paths, i):
	text = paths['xml'].read()

	if '<scen:edl/>' in text:
		first, second = text.split('<scen:edl/>')
		text = """%s
  <scen:edl>
    <scen:vframe vframe="1" file="1"/>
  </scen:edl>%s""" % (first, second)
	else:
		first = text.split('<scen:edl>')[0]
		second = text.split('</scen:edl>')[1]
		frames = []
		for y in range(i):
			frames.append('    <scen:vframe vframe="{0}" file="{0}"/>'.format(y+1))
		text = """%s<scen:edl>\n%s\n  </scen:edl>%s""" % (first, '\n'.join(frames), second)

	paths['xml'].write(text)



BUTTON_STYLESHEET = {
    'blue': """
        QPushButton {
            padding: 7px;
            font-weight: bold;
            background: #4479BA;
            color:  white;
            border: solid 1px #20538D;
            border-radius: 4px;
         }
        QPushButton::hover {
             background: orange;
             color: black;
          }""",
              'grey': """
        QPushButton {
            padding: 7px;
            font-weight: bold;
            background: rgb(100,100,100);
            color: #FFF;
            border: solid 1px #20538D;
            border-radius: 4px;
        }
        QPushButton::hover {
            background: orange;
            color: black;
        }
        QPushButton::checked {
            background: #4479BA;
            color: white;
         }""",
             'disabled': """
        QPushButton {
            padding: 7px;
            font-weight: bold;
            background: rgb(110,110,110);
            color: rgb(150,150,150);
            border: solid 1px #20538D;
            border-radius: 4px;
         }"""
}


if __name__=='__main__':
	SHOT = {'code': u'q666.6_s666.6',
		    'entity_type': 'Shot',
		    'cut_duration': 24,
		    'cut_in': 0,
		    'cut_order': None,
		    'cut_out': 23,
		    'edit_in': 0,
		    'edit_out': 23,
		    'has_dialogue': True,
		    'id': 22128,
		    'project': {'code': u'hakkebakke',
		                'id': 958,
		                'name': u'Hakkebakkeskogen',
		                },
		    'project_id': 409,
		    'projectname': u'hakkebakke',
		    'seconds': '1.0 sec',
		    'tasks': [{'step': u'anim',
		               'usernames': u'Bobby Bang'},
		              {'step': u'light',
		               'usernames': u'Morten.s'},
		              {'step': u'xsheet',
		               'usernames': u'Carl'}],
		    'thumbnail': {'filmstrip': {'frames': 12,
		                                'gapsize': 2,
		                                'imageHeight': 180,
		                                'imageWidth': 3840,
		                                'path':  qshot.storage('hakkebakke')+r'thumbnails\hakkebakke\Version\44858\q003.0_s002.0_filmstrip_%i.jpg',
		                                'sizes': '320'},
		                  'thumbnail': {'imageHeight': 288,
		                                'path':  qshot.storage('hakkebakke')+r'thumbnails\hakkebakke\Version\44858\q003.0_s002.0_thumbnail_%i.jpg',
		                                'sizes': [64, 128, 240, 320, 512, 720]}}}
	import qshot.programs.dragon.commands as take_commands
	ARGS = {}
	if 'qshot-dev' in __file__:
		ARGS = take_commands.extract_args_from_shot(SHOT)
	from qshot.qt.darkscheme import applyScheme

	window = CreateTakeGui(**ARGS)
	applyScheme(window)
	window.show()
	sys.exit(app.exec_())
