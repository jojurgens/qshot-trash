import qshot
import qshot.loggers2 as loggers
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.programs.dragon.config as dragon_config
import qshot.sm.qtake.ui.slatebox_ui as slatebox_ui

STATUS_REFACTOR = False
LOCAL_SHOOT = True
FUCKBALLS = False

class SlateForm(QtGui.QWidget):#, shotform._FormBase):
	signal_shoot_frame = QtCore.pyqtSignal()
	signal_save = QtCore.pyqtSignal()
	signal_set_status = QtCore.pyqtSignal(str)

	_log = loggers.getLogger(__name__+'.SlateForm')

	def __init__(self, daddy):
		self._log.debug('')
		super(SlateForm, self).__init__(daddy)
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
		self._log.debug('')
		self.gui = slatebox_ui.Ui_Form()
		self.gui.setupUi(self)

		self.gui.f_animator.view().setMinimumWidth(100)
		self.gui.f_animator.view().setMinimumHeight(125)
		self.gui.f_aperture.view().setMinimumHeight(320)
		self.gui.f_shutter.view().setMinimumHeight(550)
		self.gui.f_lens.view().setMinimumHeight(525)
		self.gui.f_camera.view().setMinimumHeight(330)
		self.gui.f_camera.view().setMinimumWidth(120)

		self._fill_combos()

		if not LOCAL_SHOOT:
			self.gui.label_local_shoot.setText('Path')
			self.gui.label_local_shoot.setMinimumWidth(35)
			self.gui.label_server_shoot.hide()
			self.gui.f_path_server.hide()
			self.gui.l_main_layer.hide() # 1.1
			self.gui.f_main_layer.hide()
			self.gui.cb_local_shoot.setDisabled(True)
			self.gui.l_local_shoot.setDisabled(True)

##		self.statusButtons = {
##			'rej': self.gui.b_reject,
##			'omt': self.gui.b_omit,
##			'apr': self.gui.b_approve,
##			'fin': self.gui.b_finish_shot
##		}
##		if not STATUS_REFACTOR:
##			for b in self.statusButtons.values():
##				b.setCheckable(False)

	def _fill_combos(self):
		cameras = ['Krasnogorsk 3 K-3 SUPER 16', 'Mitchell BNC Reflex']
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
		for x in ['Billy', 'Bobby', 'Benny']:#details_config.get_animators(self.DADDY.args['projectname']):
			self.gui.f_animator.addItem(x)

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
		self._log.debug('')
##		if STATUS_REFACTOR:
##			self.gui.b_reject.clicked.connect(     lambda *x: self._on_statusButton_clicked('rej'))
##			self.gui.b_omit.clicked.connect(       lambda *x: self._on_statusButton_clicked('omt'))
##			self.gui.b_approve.clicked.connect(    lambda *x: self._on_statusButton_clicked('apr'))
##			self.gui.b_finish_shot.clicked.connect(lambda *x: self._on_statusButton_clicked('fin'))
##		else:
##			self.gui.b_reject.clicked.connect(     lambda *x: self.signal_set_status.emit('rej'))
##			self.gui.b_omit.clicked.connect(       lambda *x: self.signal_set_status.emit('omt'))
##			self.gui.b_approve.clicked.connect(    lambda *x: self.signal_set_status.emit('apr'))
##			self.gui.b_finish_shot.clicked.connect(lambda *x: self.signal_set_status.emit('fin'))
		self._signalProxies = []
		for combo in ('f_animator', 'f_lighting_camera', 'f_camera_assistant',
					  'f_lens', 'f_camera', 'f_aperture', 'f_shutter'):
			widget = getattr(self.gui, combo)
			# todo: Handle currentIndexChanged and textChanged signals together
			widget.currentIndexChanged.connect(lambda *x: self.signal_save.emit())
			def oh_but_for_fucks_sake(*x):
				self.signal_save.emit()
			from qshot.qt.delayedSignalProxy import SignalProxy
			delayedSignal = SignalProxy(self,
										widget.lineEdit().textEdited,
										delay=0.9,
										slot=oh_but_for_fucks_sake)
			self._signalProxies.append(delayedSignal)
##
##		self.gui.f_layer.currentIndexChanged.connect(self.set_path)
##		self.gui.f_layer.lineEdit().textChanged.connect(self.set_path)
##		self.gui.f_layer.currentIndexChanged[str].connect(self.set_layer)
##		self.gui.f_takenum.valueChanged.connect(self.set_path)
##		self.gui.cb_local_shoot.clicked.connect(self.set_path) # 1.0.3
##
##		self.gui.mode_create.clicked.connect(
##			lambda x: self.set_edit_mode('create'))
##
##		self.gui.mode_edit.clicked.connect(
##			lambda x: self.set_edit_mode('edit'))
##
##		self.gui.take_combo.currentIndexChanged.connect(
##			lambda num: self._set_take_from_combo(num))
##
##		if OLD_GUI:
##			self.gui.button_select_shot.clicked.connect(
##				lambda *x: self.show_shot_completer())
##
##			##self.gui.f_comment.valueChanged.connect(
##			##    lambda *x: self.set_dirty(True))
##			def comment_lost_focus(*x):
##				if self.gui.f_comment.hasChanged():
##					self.signal_save.emit()
##			self.gui.f_comment.looseFocus.connect(comment_lost_focus)
##			self.gui.b_dragon.clicked.connect(self.dragon_launch)

		self.click = Click(self)
		self.gui.button_shoot.clicked[bool].connect(
			lambda *x: self.signal_shoot_frame.emit())

##		self.gui.b_open_dir.clicked.connect(self.DADDY.open_dir)
##		self.gui.cb_force_launch.clicked[bool].connect(self.set_force_launch)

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

	def show_shot_completer(self):
		self._log.debug('')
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
		self._log.debug('_omnibar_shot_selected > call load_shot')
		ARGS = take_commands.extract_args_from_shot(x)
		self.set_values_from_shot(**ARGS)

	def load_takes_in_combo(self, *x):
		return FUCKBALLS
		self._log.debug('')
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

	def set_values_from_shot(self, slate):
		for k, v in slate.items():
			widget = getattr(self.gui, 'f_'+k, None)
			if widget:
				if isinstance(widget, (QtGui.QSpinBox, QtGui.QDoubleSpinBox)) and v in (None, ''):
					v = -1
				qth.setValue2(widget, v)

##		self.DADDY.CURRENT_SHOT = locals().copy()
##		self.DADDY.CURRENT_SHOT['code'] = shotname # hacky ugly shit
##		self.DADDY.CURRENT_SHOT['projectname'] = 'kardemommeby'
##		self.DADDY.CURRENT_SHOT['id'] = shot_id
##		del(self.DADDY.CURRENT_SHOT['self'], self.DADDY.CURRENT_SHOT['kwargs'])
##		self.DADDY.CURRENT_SHOT.update(kwargs)
##
##		self._log.debug('')
##		self._setting_initial_values = True
##		self.gui.label_shotname.setText(shotname)
##
##		qth.setValue(self.gui.f_animator, animator, True)
##		qth.setValue(self.gui.f_lighting_camera, lighting_camera, True)
##		qth.setValue(self.gui.f_camera_assistant, camera_assistant, True)
##		qth.setValue(self.gui.f_layer, '', True)

		thumbnail = slate.get('thumbnail')
		if not thumbnail and '_thumbnail' in slate:
			import qshot.thumbnail
			thumbnail = qshot.thumbnail.extract_thumbnail(slate, sql=True)
		if thumbnail:
			self.gui.button_shoot.setSource(thumbnail['thumbnail'],
											thumbnail['filmstrip'])
		else:
			self.gui.button_shoot.setIcon(
				qicons2.Icon(qshot.storage(what='placeholders')+"/IndianHeadTestPattern16x9.png").getQIcon())

##		self.set_dirty(False)
##		if OLD_GUI:
##			self.gui.label_layer_take.setText('No Take Loaded')
##			self.gui.label_layer_take.setStyleSheet('color:grey')
##
##			if shot_length and shot_seconds:
##				self.gui.label_length.setText('%i frames/%s' % (shot_length, shot_seconds))

		self.set_path()
		self.load_takes_in_combo()
		self._setting_initial_values = False

		if STATUS_REFACTOR:
			self.set_status_buttons('omt')
			self.set_status_buttons('rej')
			self.set_status_buttons('apr')
			self.set_status_buttons('fin')

	def _set_take_from_combo(self, num):
		self._log.debug('')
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
			if take.get(k):
				self.set_widget_value_qtake(k, take[k], True)
		self.set_widget_value_qtake('take_id', take['id'])

		longest_length = (take.length_full,take.length_real)[take.length_real>take.length_full]

		self.gui.label_layer_take.setText('%s, take %s' % (self.current_take['layer'],
														   self.current_take['takenum']))
		self._setting_initial_values = False
		##if not take.created:
		##	QtGui.QMessageBox.warning(self.gui.widget, 'Planned Take',
		##							  ('The selected take is planned, but does not exist on disk.\n'
		##							   'Creating planned takes does not work yet.'),
		##							  QtGui.QMessageBox.Ok)
		self.set_path()

		self.set_local_shoot(take['local_shoot']) # 1.0.3

		if STATUS_REFACTOR:
			self.set_status_buttons('omt')
			self.set_status_buttons('rej')

	def get_values(self):
		self._log.debug('')
		values = {}
		for k, widget in self.gui.__dict__.items():
			if k.startswith('f_'):
				if hasattr(widget, 'getValue'):
					values[k[2:]] = widget.getValue()
				else:
					values[k[2:]] = qth.getValue(widget)
		return values

	def get(self, key, default=-666):
		self._log.debug('')
		values = self.get_values()
		if key not in values and default==-666:
			raise KeyError('%s #9398'%key)
		return values.get(key, default)

	def set_layer(self, what):
		pass

	def _on_widget_lost_focus(self, widget, value):
		"""Called when ``looseFocus`` is emitted by the EditWidgets.
		This fires off ``save``."""
		self._log.debug('')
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
		self._log.debug('')
		if self.gui.mode_create.isChecked():
			state = False
		self._dirty = state

	def set_path(self, *x):
		return FUCKBALLS
		self._log.debug('')
		try:
			paths_local  = self.DADDY.get_paths(local_shoot=True)
			paths_server = self.DADDY.get_paths(local_shoot=False)
			self.gui.f_path.setText(paths_local['take_dir'])
			self.gui.f_path_server.setText(paths_server['take_dir'])
		except Exception as err:
			if qshot.DEV:
				err.message = err.__class__.__name__ + ': ' + err.message
				raise CreateTakeError, err, sys.exc_info()[2]
			else:
				self.gui.f_path.setText(repr(err))

	def set_local_shoot(self, state):
		if not LOCAL_SHOOT:
			return
		if not state:
			self.gui.cb_local_shoot.setChecked(False)

	def set_edit_mode(self, mode, reload_takes=True, select_take=None, force=False):
		return FUCKBALLS
		if not force and ((mode=='edit' and self.gui.mode_edit.isChecked())
						  or (mode=='create' and self.gui.mode_create.isChecked())):
				return

		self._log.debug('Set gui mode to %s' % mode)
		if hasattr(self, 'HACKFUCK'):
			return
		gui = self.gui
		if mode=='edit':
			self.HACKFUCK = True
			self.gui.mode_edit.blockSignals(True)
			self.gui.mode_edit.setChecked(True)
			self.gui.mode_edit.blockSignals(False)

			self.gui.cb_local_shoot.setEnabled(False) # 1.0.3
			#del(self.HACKFUCK)
			self.gui.b_create.setStyleSheet(colorconf.BUTTON_CSS['disabled'])
			self.gui.label_layer_take.setStyleSheet('')
			del self.HACKFUCK
		else:
			self.HACKFUCK = True
			self.gui.mode_create.blockSignals(True)
			self.gui.mode_create.setChecked(True)
			self.gui.mode_create.blockSignals(False)

			self.gui.cb_local_shoot.setEnabled(True) # 1.0.3
			self.set_local_shoot(True) # 1.0.3
			self.HACKFUCK = True
			self.current_take = None # oh dagg
			if select_take:
				qth.setValue(self.gui.f_take_id, select_take['id'])
			else:
				qth.setValue(self.gui.f_take_id, None)

##			self.gui.mode_create.setChecked(True)
##			try:
##				self.gui.mode_create.clicked.emit(True)
##			except:
##				pass
##			del(self.HACKFUCK)
			del self.HACKFUCK

			self.gui.b_create.setStyleSheet(colorconf.BUTTON_CSS['blue'])
			if OLD_GUI:
				self.gui.label_layer_take.setText('No Take Loaded')
				self.gui.label_layer_take.setStyleSheet('color:grey')

		if dragon_config.DRAGON_SET_APERTURE:
			self.gui.f_aperture.setDisabled(mode=='edit')

		for k in 'f_layer f_takenum'.split(' '):
			widget = getattr(self.gui, k)
			widget.setDisabled(mode=='edit')

		self.gui.take_combo.setEnabled(mode=='edit')

		if reload_takes and mode=='edit':
			self.load_takes_in_combo()
		if select_take:
			qth.setValue(self.gui.take_combo, select_take['code'])
			qth.setValue(self.gui.f_take_id, select_take['id'])
		self.set_path()

	def scan_scene(self, refresh_thumbnail=None):
		self._log.debug('')
		import qshot.programs.dragon.scan_scene as scan
		reload(scan)
		scan.scan_takedir(self.current_take)
		self.DADDY.take_saved.emit(self.current_take)
		# just do it, blah blah blah
		from qshot.sql.model import Take
		take = Take.find_one(Take.id==self.current_take['id'])
		status = {
			'ip': 'In Progress',
			'rdy': 'Ready'
			}.get(take.status, take.status)


class Click(QtCore.QObject):
	def __init__(self, soundFile, parent=None):
		super(Click, self).__init__(parent)

		self.soundFile = soundFile
		from PyQt4.phonon import Phonon
		self.mediaObject = Phonon.MediaObject(self)
		self._audioOutput = Phonon.AudioOutput(Phonon.MusicCategory, self)
		self._path = Phonon.createPath(self.mediaObject, self._audioOutput)
		from window import RESOURCES
		self.mediaSource = Phonon.MediaSource(RESOURCES + 'cameraClick.mp3') # camera-shutter-click-03.mp3
		self.mediaObject.setCurrentSource(self.mediaSource)

	def play(self):
		self.mediaObject.stop()
		self.mediaObject.seek(0)
		self.mediaObject.play()