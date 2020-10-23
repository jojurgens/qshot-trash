import qshot
import qshot.loggers2 as loggers
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.programs.dragon.config as dragon_config
import qshot.sm.qtake.ui.slatebox_ui as slatebox_ui

LOCAL_SHOOT = True
FUCKBALLS = False

class SlateForm(QtGui.QWidget):#, shotform._FormBase):
	shootFrameSignal = QtCore.pyqtSignal()
	slateUpdatedSignal = QtCore.pyqtSignal()
	setSlateStatusSignal = QtCore.pyqtSignal(str)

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

		self._build()
		self._connectSlots()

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


	def _connectSlots(self):
		from qshot.qt.delayedSignalProxy import SignalProxy
		def oh_but_for_fucks_sake(*x):
			self.slateUpdatedSignal.emit()
		self._log.debug('')
		self._signalProxies = []
		for name, widget in self.widgets().items():
			#in ('f_animator', 'f_lighting_camera', 'f_camera_assistant',
			#		  'f_lens', 'f_camera', 'f_aperture', 'f_shutter'):
			#widget = getattr(self.gui, combo)
			# todo: Handle currentIndexChanged and textChanged signals together
			if isinstance(widget, QtGui.QComboBox):
				widget.currentIndexChanged.connect(lambda *x: self.slateUpdatedSignal.emit())
				delayed = widget.lineEdit().textEdited
			elif isinstance(widget, QtGui.QLineEdit):
				delayed = widget.textEdited
			else:
				delayed = widget.valueChanged
			delayedSignal = SignalProxy(self, delayed,
										delay=0.9, slot=oh_sbut_for_fucks_sake)
			self._signalProxies.append(delayedSignal)

		self.click = Click(self)
		self.gui.button_shoot.clicked[bool].connect(
			lambda *x: self.shootFrameSignal.emit())


		for k, v in slate.items():
			widget = getattr(self.gui, 'f_'+k, None)
			if widget:
				if isinstance(widget, (QtGui.QSpinBox, QtGui.QDoubleSpinBox)) and v in (None, ''):
					v = -1
				qth.setValue2(widget, v)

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

		self.set_path()
		self._setting_initial_values = False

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
		qshot.RAISE_HELL('SlateForm.get()')
		self._log.debug('')
		values = self.get_values()
		if key not in values and default==-666:
			raise KeyError('%s #9398'%key)
		return values.get(key, default)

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