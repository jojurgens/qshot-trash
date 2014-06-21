#!/usr/bin/python
# -*- coding: utf-8-*-

"""
http://en.wikipedia.org/wiki/Kernel_panic
http://en.wikipedia.org/wiki/Sleeping_barber_problem
http://en.wikipedia.org/wiki/Cigarette_smokers_problem
http://en.wikipedia.org/wiki/Dining_philosophers_problem
http://en.wikipedia.org/wiki/Lock_convoy
http://en.wikipedia.org/wiki/Thundering_herd_problem
"""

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

import qshot
import qshot.config as CONFIG
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.window2 as window2
import qshot.icons2 as qicons2
from qshot import Path
RESOURCES = os.path.dirname(__file__) + '/resources/'

import qconfig.environment as qenv
IMGCK = qenv.getenv('imagemagick') + '/convert.exe'
COMMAND = IMGCK + (' -background lightblue -fill blue -font Arial'
                   ' -size 1056x704  -pointsize 120 -gravity center'
                   r' label:{0}  {1}')
here = Path(__file__).parent
CALLBACK = here + '/dragon_callback.py'
LOGVIEW = qshot.shitdir + '/external/logview/logview2.pyw'

from qshot.ui.create_take_ui import Ui_MainWindow
#import qshot.programs.dragon.create_take as create
import qshot.programs.dragon.paths as paths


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

import datetime
_THUMBNAIL = {'created_at': datetime.datetime(2014, 2, 26, 10, 29, 0, 75000),
	 'ext': u'jpeg',
	 'filmstrip': {'frames': 16,
		           'gapsize': 6L,
		           'imageHeight': 180,
		           'imageWidth': 8640,
		           'path': u'S:/pipeline/qshot_storage/thumbnails/Version/8989//q001.0_s001.0_filmstrip_%i.jpg',
		           'sizes': '320'},
	 'filmstrip_frames': 16,
	 'filmstrip_gapsize': 6L,
	 'filmstrip_': u'S:/pipeline/qshot_storage/thumbnails/Version/8989//q001.0_s001.0_filmstrip_%i.jpg',
	 'filmstrip_sizes': '320',
	 'movie': {'height': 720,
		       'path': u'N:/rulletrappen/editorial/sequences/q001.0/shots/q001.0_s001.0_anim.mov',
		       'width': 1280},
	 'shot_id': 17027L,
	 'source': (u'N:/rulletrappen/footage/q001.0/shots/q001.0_s001.0/output_comp/v001/q001.0_s001.0_comp_v001.%04d.%s'),
	 'source_in': 1001L,
	 'source_out': 1095L,
	 'step': 'comp',
	 'thumbnail': {'imageHeight': 72,
		           'path': u'S:/pipeline/qshot_storage/thumbnails/Version/8989//q001.0_s001.0_thumbnail_%i.jpg',
		           'sizes': [64, 128, 240, 320, 512, 720],
		           'sourceframe': None},
	 'thumbnail_': u'S:/pipeline/qshot_storage/thumbnails/Version/8989//q001.0_s001.0_thumbnail_%i.jpg',
	 'thumbnail_sizes': [64, 128, 240, 320, 512, 720],
	 'thumbnail_sourceframe': None,
	 'version_id': 17027L}


class CreateTakeGui(window2.MainWindow):
	take_created = QtCore.pyqtSignal(dict)

	def __init__(self, parent=None, fake=CONFIG.IS_DEV, shotname='',
	             IGNORE_AUDIO_DEBUG_HACKALOOBA=False):
		super(CreateTakeGui, self).__init__(parent, app_id=('qshot', 'CreateTakeGui'))
		self.setWindowIcon(qicons2.film.clapper_green.getQIcon())
		self.DICT = self.__dict__
		self.take = None
		self.fake = fake
		self.IGNORE_AUDIO_DEBUG_HACKALOOBA = IGNORE_AUDIO_DEBUG_HACKALOOBA

		#widget = QtGui.QWidget(self)
		#self.setCentralWidget(self)
		self.setupUi(shotname, fake)
		self.set_path()


	def setupUi(self, shotname, fake):
		self.gui = Ui_MainWindow()
		self.gui.setupUi(self)

##		icon = QtGui.QIcon()
##		icon.addPixmap(QtGui.QPixmap(RESOURCES + "h16reflex_1.jpg"))
##		self.gui.button_shoot.setIcon(icon)

		self.gui.button_shoot.setSource(_THUMBNAIL['thumbnail'], _THUMBNAIL['filmstrip'])
		if shotname:
			self.gui.shotname_label.setText(shotname)

		self.gui.button_open_dir.clicked[bool].connect(self.open_dir)
##		self.gui.button_create_xsheet.clicked[bool].connect(self.create_xsheet)
		self.gui.button_create_take_db.clicked[bool].connect(
		        lambda *x: self.create_take(create_db=True, create_files=True))
##		self.gui.button_create_takedir.clicked[bool].connect(
##		        lambda *x: self.create_take(create_db=False, create_files=True))
		self.gui.actionShow_LogWindow.triggered[bool].connect(lambda *x: os.startfile(LOGVIEW))
		self.gui.actionShow_CutList.triggered[bool].connect(
		    lambda x: show_cuts(self, self.gui.shotname_label.text()))
		if not fake:
			for k in ('shoot_frames_label1', 'shoot_frames_label2', 'shoot_frames_spinBox'):
				if hasattr(self.gui, k):
					getattr(self.gui, k).hide()
			self.gui.label.setText(u"Create Take")
		else:
			from PyQt4.phonon import Phonon
			self.click = Click(self)
			#self.gui.label.setText(u"FakeTake ™")
			self.gui.button_shoot.clicked[bool].connect(self.shoot)

		#self.gui.shotname_label.textChanged.connect(self.set_path)
		self.gui.f_layer.currentIndexChanged.connect(self.set_path)
		#self.gui.f_layer.currentIndexChanged.connect(self._set_audio_checkBox)
		self.gui.f_takenum.valueChanged.connect(self.set_path)

		self.resize(799, 492)

	def settingsWrite(self):
		settings = super(CreateTakeGui, self).settingsWrite()
		settings.beginGroup('guiValues')
		settings.setValue('f_shot', self.gui.f_shot.text())
		settings.setValue('f_path', self.gui.f_path.toPlainText())
		settings.endGroup()


	def open_dir(self):
		try:
			Path(self.gui.f_path.toPlainText()).startfile()
		except Exception as err:
			err = AngryBobby(self,  title=err.__class__.__name__,
			                 message=str(err))

	def get_paths(self):
		seq   = self.gui.f_shot.text().split('_')[0]
		shot  = self.gui.f_shot.text()
		layer = self.gui.f_layer.currentText()
		num  = self.gui.f_takenum.value()
		return paths.get_paths('solan2', seq, shot, layer, num)


	def get_takedata(self):
		takepaths = self.get_paths()
		return paths.resolve_takedata_from_path(takepaths['takedir'])


	def set_path(self, *x):
		try:
			paths = self.get_paths()
			self.gui.f_path.setPlainText(paths['take'])
		except:
			self.gui.f_path.setPlainText('error')


	def create_take(self, create_db=True, create_files=True):
		import qshot.programs.dragon.create_take as create
		reload(create)
		paths = self.get_paths()

		if create_files and paths['xml'].exists() and not create.OVERWRITE:
			err = AngryBobby(self, message='Take already exists')
			return
		else:
			# temp hack
			print 'create take temp arg hack'
			projectname = 'solan2'
			seqname = paths['seqname']
			shotname = paths['shotname']
			result = create.create_take_db(projectname, seqname, shotname,
			                               layer = self.gui.f_layer.currentText(),
			                               takenum = self.gui.f_takenum.value(),
			                               create_files = create_files,
			                               paths = paths,
			                               error_callback=lambda m: AngryBobby(self, 'Create Take Error', m),
			                               IGNORE_AUDIO_DEBUG_HACKALOOBA=self.IGNORE_AUDIO_DEBUG_HACKALOOBA)
			if not result or isinstance(result, AngryBobby):
				return

			if not result['take_new']:
				AngryBobby(self,  title='No Sir',
				           message='Take already exists')
			else:
				self.take_created.emit(result)
				self.gui.f_path.setPlainText(paths['take'])
				self.showInformation('Happy', 'Take created')


	def shoot(self):
		if not self.fake:
			raise Exception('This only works when in test mode')
		import qshot.lib.qpath.qpath as qpath
		reload(qpath)
		self.setCursor(QtCore.Qt.BusyCursor)

		if not self.take:
			AngryBobby(self, 'Oh dear lord', 'Create the take first, you mongrel')
			return

		for i in range(self.gui.shoot_frames_spinBox.value()):
			self.click.play()

			paths = self.get_paths()
			files = paths['exposure'].files('*.jpg')
			i = len(files)+1
			jpg = qpath.Path(paths['frame'] % (i, 'jpg'))
			cr2 = qpath.Path(paths['frame'] % (i, 'cr2'))

			imagemagick = COMMAND.format('"%s\n%s"' % (i, paths['take_name']), jpg)
			import subprocess
			process = subprocess.Popen(imagemagick)
			# wait for ImageMagick process to finish before calling copy operations
			process.communicate()

			jpg.copy(qpath.Path(paths['frame_hq'] % (i, 'jpg')), overwrite=True)
			jpg.copy(qpath.Path(paths['frame_feed'] % (i, 'jpg')), overwrite=True)
			cr2.write('')
			#qpath.Path(paths['frame_hq'] % (i, 'cr2')).write('')

			self.write_xml(paths, i)
			"""
			Production    : q004-0
			Scene         : s001-0
			Take          : clean-t1
			Action        : CC
			Frame         : 1
			Exposure      : 1
			Exposure Name : X1
			Image Path    : D:\solan2\footage\q004.0\takes\q004-0_s001-0.dgn\q004-0_s001-0_Take_clean-t1\q004-0_s001-0_clean-t1_X1\q004-0_s001-0_clean-t1_X1_0001.cr2
			"""
			paths.update({'cr2': cr2, 'i':i})
		callback = '"{seqname}" "{shot_shortname}" "{take_name}" CC {i} {exposure_num} X{exposure_num} "{cr2}"'
		process = subprocess.Popen(CALLBACK.str + ' ' + callback.format(**paths), shell=True)
		#print process.communicate()
		self.setCursor(QtCore.Qt.ArrowCursor)


	def write_xml(self, paths, i):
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

##	def _set_audio_checkBox(self, *x):
##		layer = self.gui.f_layer.currentText()
##		self.f_lay
	def keyPressEvent(self, event):
		keyPress = QtCore.QEvent.KeyPress
		if event.type() == QtCore.QEvent.KeyPress\
		   and event.key() == Qt.Key_Enter:
			if event.modifiers() & Qt.ControlModifier:
				self.create_take()
			else:
				self.shoot()

		super(CreateTakeGui, self).keyPressEvent(event)


class AngryBobby(QtGui.QDialog):
	def __init__(self, parent=None, title='Error', message="I'm Angry Now"):
		super(AngryBobby, self).__init__(parent)
		from qshot.ui.angry_error_ui import Ui_Form
		self.gui = Ui_Form()
		self.gui.setupUi(self)
		self.gui.message.setTextInteractionFlags(Qt.TextSelectableByMouse)
		import qshot.icons2 as qicons2
		self.gui.unicorn.setPixmap(qicons2.icons.rails_unicorn.getQPixmap())
		self.setWindowIcon(qicons2.icons.rails_unicorn.getQIcon())

		self.setWindowTitle(title)
		self.gui.message.setText(message)
		self.gui.okButton.clicked.connect(self.close)
		self.show()

def show_cuts(parent, shotname):
	page_config = {'app_id': ('qScripts', 'qShot_2.2.3'),
	               'config_global': {},
	               'project': {u'code': u'solan2',
	                           u'id': 409,
	                           u'name': u'Solan og Ludvig 2',
	                           u'project_type': u'Feature Film',
	                           u'status': u'Active'},
	               'projectname': u'solan2',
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


if __name__=='__main__':
	from qshot.qt.darkscheme import applyScheme
	app = QtGui.QApplication([])
	take = CreateTakeGui(fake=True, shotname='q002.0_s001.0',
	                     IGNORE_AUDIO_DEBUG_HACKALOOBA=True)
	#take.move(QtCore.QPoint(1600, 50))
	applyScheme(take)
	take.show()
	sys.exit(app.exec_())