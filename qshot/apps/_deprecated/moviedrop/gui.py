# -*- coding: utf-8-*-

import os, time
from random import randint
import subprocess, pprint
from copy import deepcopy

# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import qshot
import qshot.qgrid2 as qgrid
import qshot.config as CONFIG
from qshot.qt import QtCore, QtGui, set_windows_app_id
from qshot.qt.QtCore import Qt
from qshot.qt.widgets.pathWidget import PathWidget
import qshot.gui.toolbar3 as tb2
from qshot.qt.window import MainWindow
import qshot.icons2 as qicons

from qshot.lib.qpath import Path
#import qshot.apps.moviedrop.moviedrop
import qshot.apps.moviedrop.ui.export_movie_ui as ui
import qshot.apps.moviedrop.export as export
import qshot.apps.moviedrop.output_paths as output_paths
import qshot.qt.widgets.crap.progressbar as progressbar

RELOAD = False

from qshot import loggers
LOG_ALL = False


DARK = True
NAME = 'MovieDrop 2.0 beta'

# blahrggh - move to global
RV_DEFAULTS = {
    'outfps': 24,
    'outgamma': 0.8,
    'rthreads': 6,
    'quality': 0.9,
    'codec': 'avc1'
}


COLUMNS = [
    { 'name': 'thumbnail',     'datatype': 'image','width':  50},
    { 'name': 'name',          'datatype': 'text', 'width':  160},
    { 'name': 'cut_duration',  'datatype': 'int',  'width':  40},
    { 'name': 'image_sequence','datatype': 'text', 'width': 250},
    { 'name': 'output_dir',    'datatype': 'text', 'width': 160, 'editable': True},
    { 'name': 'output_name',   'datatype': 'text', 'width': 100, 'editable': True},
    { 'name': 'movie_exists',  'datatype': 'bool', 'width':  50, 'editable': False},
    { 'name': 'status',        'datatype': 'text', 'width':  50},
    { 'name': 'image_info',    'datatype': 'text', 'width': 100, 'html': True},
    { 'name': 'seconds',       'datatype': 'text', 'width':  60, 'hidden': True},
    { 'name': 'cut_in',        'datatype': 'int',  'width':  40, 'hidden': False},
    { 'name': 'cut_out',       'datatype': 'int',  'width':  40, 'hidden': False, 'align':'right'},
    { 'name': 'audio_offset_frames',
                               'datatype': 'int',  'width':  40, 'hidden': True},
    { 'name': 'audio_offset_seconds',
                               'datatype': 'float','width':  40, 'hidden': True},
    { 'name': 'audio',         'datatype': 'text', 'width': 100, 'hidden': False},
]

##from qshot.sql.model import Shot
##SHOTS = Shot.find(Shot.projectname=='knutsen')
##seqshots = {}
##for s in SHOTS:
##	seqshots.setdefault(s.sequence_id, [])
##	seqshots[s.sequence_id].append(s)
##for q, shots in seqshots.items():
##	shots = sorted(shots, key=lambda s: s.code)
##	for i, s in enumerate(shots):
##		s.cut_order = (i+1)*10
##		print s.code, s.cut_order
##Shot.commit()


for c in COLUMNS:
	c.update({
	    'nicename': ' '.join(x.capitalize() for x in c['name'].split('_')),
	    'editable': c.get('editable', False),
	    'html':True, 'wordwrap': True})
del(c)


class ExportMovieWindow(MainWindow):
	signal_receivedDrop = QtCore.Signal(list)
	signal_refresh = QtCore.Signal()
	signal_command = QtCore.Signal(str, object)

	_app_id = ('qScripts','asdfasdf%s' % qshot.__version__)
	windowIcon = qicons.icons.monkey128

	__debug = loggers.register_logger('mov.gui.ExportMovieWindow').debug


	defaults = (
		#('export_audio', False, bool),
		#('export_movie', True, bool),
		#('selected_shots', False, bool),
		('single_file', False, bool),
		('individual_files', True, bool),
		#('run_local', False, bool), # use locally mirrored files. Not in use
		('submit_qube', False, bool),
		('rv_outfps', 24, int),
		('rv_outgamma', 0.8, float),
		('rv_max_size', 1, int), # is this the combo value? Thats stupid
		('rv_quality', 1.0, float),
		('rv_rthreads', 6, int),
		('output_default', True, bool),
		('output_custom', False, bool),
		('output_same', False, bool),
		('output_parent', False, bool),
		('output_common', False, bool),
		('output_dailies', False, bool),

	    ('scan_all', False, bool),
	    ('use_proxy', True, bool),
	    ('scan_fullres', False, bool),
	    ('scan_proxy', False, bool),

##		('filetype_png', True, bool),
##		('filetype_jpg', True, bool),
##		('filetype_tif_tga', True, bool),
##		('filetype_exr', True, bool),
##		('filetype_dpx', True, bool),

	)

	def __init__(self, parent = None,
	             app = None,
		         projectname = 'PROJECT',
		         #seqname = 'SEQ',
		         #step = 'STEP',
		         shots = None,
		         imseqs = None,
		         dark = True,
		         standalone = True,
	             project_root = '',
	             config_global = None,
	             #splashscreen = None,

	             allow_drop = True,
	             hide_widgets = None,
	             # override defaults/saved settings
	             output = '', # default custom same parent common dailies
		         **kwargs):
		set_windows_app_id('MovieDrop')
		self.app = app
		self.DICT = self.__dict__
		self.config_global = config_global or {}
		self.config_global['playback'] = {
		        'playback_format': '',
		        'play_audio': '',
		        'rvpush_operation': 'set',
		        'rvpush_tag': str(randint(1000,9999))
		    }
		self.args = {
		    'output': output,
		    'allow_drop': allow_drop,
		    'project_root': project_root,
		    'hide_widgets': hide_widgets or [],
		}

		# BUILD
		super(ExportMovieWindow, self).__init__(parent)
		self.gui.field_sequence_filename.setEnabled(True)

		# todo: self.check_rv()
		self.settings_override = kwargs

		if standalone:
			# tell logview to clear its contents
			self.__debug('CLEAR_LOGVIEW!')

		self.__debug('')
		self.resize(QtCore.QSize(1300, 800))
		#self.splashscreen = splashscreen
		self.standalone = standalone

		#self.imseq_info_hack = {}
		self.imseq_parser = None

		self.projectname = projectname
		self.exporter = None

		#self.seqname = seqname
		#self.step = step

		# deepcopy passed shot; we will be modifying the data, so don't want to mess up qshot
		self.shots = deepcopy(shots) or []

		self.imseqs = imseqs or {}
		self.imseqs_all = {}
		self.current_jobs = []

##		self.defaults = self._defaults
##		for k, v in (self._defaults):
##			if k in

		#super(ExportMovieWindow, self).__init__(self, parent, **kwargs) # parent=parent,

	def setupUi(self, x):
		self.gui = ui.Ui_MainWindow()
		self.gui.setupUi(self)
		if not self.args['allow_drop']:
			self.gui.groupBox_scan_folders_options.hide()
		self.scanSettings = ScanSettings(self)

	def show(self):
		super(ExportMovieWindow, self).show()
		#qenv.qt_checkout_required_programs(self.gui.centralwidget)

	def getData_updateView_WTF(self):
		print 'deprecated guggegege'

	def setupUi_after(self):
		self.__debug('')
		self.set_defaults()
		#self.gui.progressBar.hide()
		#self.gui.progressMessage.hide()
		self.CONTROLLER = self._setup_qgrid()
		#self.view_layout = self.CONTROLLER.views.setupLayout(None)
		#self.layout_views.addLayout(self.view_layout)

		class FakePageFuck(object):
			config_page = {
			    'name': 'MovieDrop',
			    'page_type': 'MovieDrop',
			    'objectName2018': 'MovieDrop',

			    # Qshot toolbar assumes these things to exist (should just
			    # have a toolbar independent of Qshot's):
			    'has_add_entity': False,
			    'has_edit_entity': False,
			    'has_open_dir': False
			    }
			GUI = None

		self.toolbar = ToolBar(self.gui.centralwidget,
		                       self.app, page=FakePageFuck(),
		                       config_global = self.config_global,
		                       config_page = FakePageFuck.config_page,
		                       view_controller=self.CONTROLLER)

		layout = self.gui.view_parentFrame.findChildren(QtGui.QVBoxLayout)[0]
		layout.addWidget(self.toolbar)
		layout.addLayout(self.CONTROLLER.mainLayout)

		self.custom_pathWidget = PathWidget()
		self.custom_pathWidget.setStatusTip('Drag and drop a folder here, or use the browse button')
		self.gui.widget_outputDir.children()[0].addWidget(self.custom_pathWidget)

		self.sequence_pathWidget = PathWidget()
		self.sequence_pathWidget.setStatusTip('Drag and drop a folder here, or use the browse button')
		layout = QtGui.QVBoxLayout()
		layout.setMargin(0)
		self.gui.sequence_pathWidget_daddy.setLayout(layout)

		self.gui.sequence_pathWidget_daddy.children()[0].addWidget(self.sequence_pathWidget)

		#self.getData_updateView_WTF()
		self.setWindowTitle()

		if self.standalone:
			self.gui.field_output_default.setDisabled(True)
			#self.gui.field_output_common.setChecked(True)
			if not self.args['project_root']:
				self.gui.field_output_dailies.setDisabled(True)

		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup("MainWindow")

		windowGeometry = settings.value("geometry")#.toByteArray()
		windowState = settings.value("state")#.toByteArray()
		if windowGeometry:
			self.restoreGeometry(windowGeometry)
			self.restoreState(windowState, 1)

		for butt in [self.toolbar.play_button, self.toolbar.play_selected_button,
		             self.toolbar.open_sourcedir, self.toolbar.open_outputdir, self.toolbar.open_movie]:
			data = self.data() or []
			butt.setEnabled(len(data)>0)

		if self.getValue('single_file'):
			self.gui.groupBox_sequenceOutput.setEnabled(True)

	def __signals(): pass

	def initSlots_after(self):
		self.__debug('')

		#self.signals = SignalsHolder(self)

		self.gui.button_exportSelected.clicked[bool].connect(lambda x: self.RUN(True))
		self.gui.button_exportAll.clicked[bool].connect(lambda x: self.RUN(False))

		for field in ('single_file', 'individual_files',
				      'output_common', 'output_default', 'output_custom',
				      'output_same', 'output_parent', 'output_dailies'):
			self.getWidget(field).clicked[bool].connect(self.getData_updateView_WTF)

		#self.getWidget('single_file').setDisabled(True)

		self.gui.field_prefix.textEdited.connect(self.getData_updateView_WTF)
		self.gui.field_subdir.textEdited.connect(self.getData_updateView_WTF)

		#self.views().connect('receivedDropShit', self.onReceivedDrop)
		self.CONTROLLER.viewManager.connect('receivedDropShit', self.onReceivedDrop)
		#self.CONTROLLER.views.views()[1].receivedDropShit.connect(self.onReceivedDrop)

		self.scanSettings.signal_refresh.connect(lambda: self.signal_refresh.emit())
		self.gui.sequence_refresh.clicked.connect(lambda *x: self.signal_refresh.emit())
		self.gui.button_clear.clicked[bool].connect(self.clear)

		self.gui.button_restore_rvio_settings.clicked[bool].connect(self.restore_rvio_settings)


		#self.gui.button_slate_overlay.clicked[bool].connect(self.show_overlay_dialog)

		self.custom_pathWidget.lineEdit.textChanged.connect(self.getData_updateView_WTF)

		#self.gui.action_settings_restore.triggered.connect(self.settings_restore)
		self.toolbar.tb_play_pressed.connect(self.play)
		self.toolbar.tb_play_selected_pressed.connect(lambda:self.play(True))

		self.toolbar.tb_open_sourcedir.connect(lambda: self.startfile('sourcedir'))
		self.toolbar.tb_open_outputdir.connect(lambda: self.startfile('outputdir'))
		self.toolbar.tb_open_movie.connect(    lambda: self.startfile('movie'))

		#self.views().gridView.doubleClicked.connect(lambda index: self.on_doubleclicked('grid', index))
		#self.views().boxView.doubleClicked.connect(lambda index:  self.on_doubleclicked('box', index))

		#self.views().gridView.signal_selectionChanged.connect(self.on_selectionChanged)
		#self.views().boxView.signal_selectionChanged.connect(self.on_selectionChanged)
		self.CONTROLLER.signal_doubleClick.connect(self.on_doubleclicked)
		self.CONTROLLER.signal_gridSelectionChanged.connect(self.on_selectionChanged)

		self.initHotkeys()


	def startfile(self, what):
		rows = [row.sourcedata for row in self.views().getSelected()]
		if not rows:
			self.showError('Nothing selected')
		else:
			self.signal_command.emit('startfile',
			                         {'what': what,
			                          'data':rows[0]})

	def on_selectionChanged(self, fuck, fail, bobby):
		selected = self.views().getSelected()

		for butt in [self.toolbar.play_button,
		             self.toolbar.open_sourcedir, self.toolbar.open_outputdir, self.toolbar.open_movie]:
			butt.setEnabled(len(self.shots)>0)

		self.toolbar.play_selected_button.setEnabled(len(selected) > 0)

		for butt in [self.toolbar.open_sourcedir,
		             self.toolbar.open_outputdir, self.toolbar.open_movie]:
			butt.setEnabled(len(selected) == 1)


	def on_doubleclicked(self, viewType, index):
		if viewType=='grid':
			item = index.internalPointer()
			cell = item.getRowCell(index) # deprecated method, fix later
			if not cell._columnConfig.editable:
				self.play(True)
##		else:
##			self.play(True)

	def keyPressEvent(self, event):
		self.__debug('')
		#(event.type()==QEvent.KeyPress) and (event.key()==Qt.Key_Tab):
		keyPress = QtCore.QEvent.KeyPress
		if event.type() == keyPress and event.key() in (Qt.Key_Enter, Qt.Key_Return):
			self.RUN()
		#if event.type() == keyPress and event.key() == Qt.Key_Space:
		#	self.play()
		super(self.__class__, self).keyPressEvent(event)

	def initHotkeys(self):
		hotkey_actions = (
		    ('Ctrl+Space', lambda: self.play(False), 'Play all'),
		    ('Space',      lambda: self.play(True),  'Play selected in Rv'),
		    ('p',          lambda: self.play(),  'Play all'),
		    ('n',          lambda: self.play(True, 'new'),  'Play in new player'),
		    ('a',          lambda: self.play(True, 'merge'),  'Add to playing'),
		    ('r',          lambda: self.play(True, 'set'),  'Replace playing'))

		for hotkey, callback, x in hotkey_actions:
			action = QtGui.QAction(self)
			action.setShortcut(hotkey)
			action.triggered.connect(callback)
			self.addAction(action)

	def __drag_drop():pass

	def onReceivedDrop(self, view, underCursor, files):
		self.signal_receivedDrop.emit(files['droppedFiles'])

	def clear(self, clear_dropped=True):
		self.CONTROLLER.clear()
		self.DADDY_HACK.clear()
		#self.gui.buttonBox.setEnabled(True)
		QtGui.QApplication.processEvents()
		self.on_selectionChanged()

	#---------------------------------------------------------------------------

	def __args():pass

	def get_args(self):
##		args = {}
##		for k in [x[0] for x in self.defaults]:
##			value = self.getValue(k)
##			if isinstance(value, QtCore.QString):
##				value = unicode(value)
##			args[k] = value
##		args['output_custom_path'] = unicode(self.custom_pathWidget.lineEdit.text())
		args = dict(
		        single_file      = self.getValue('single_file'),
		        individual_files = self.getValue('individual_files'),
		        output_default   = self.getValue('output_default'),
		        output_custom    = self.getValue('output_custom'),
		        output_custom_path=unicode(self.custom_pathWidget.lineEdit.text()),
		        output_same      = self.getValue('output_same'),
		        output_parent    = self.getValue('output_parent'),
		        output_common    = self.getValue('output_common'),
		        output_dailies   = self.getValue('output_dailies'),
		        prefix           = self.getValue('prefix'),
		        #export_movie     = True,#self.getValue('export_movie'),
		        #export_audio     = False,#self.getValue('export_audio'),
		        #audio_gaps       = self.getValue('audio_gaps'),
		        #head             = self.getValue('head'),
		        #tail             = self.getValue('tail'),
		        subdir           = self.getValue('subdir')
		)
		return args

	# --------------------------------------------------------------------------

	def getValue(self, widget, what=''):
		if LOG_ALL: self.__debug('')
		if isinstance(widget, basestring):
			widget = self.getWidget(widget)
			#what =  widget # jsut fpor logging
		return super(ExportMovieWindow, self).getValue(widget)


	def setValue(self, widget, value, what=''):
		self.__debug('setValue(%s, %s)'%(widget, value))
		if isinstance(widget, basestring):
			widget = self.getWidget(widget)
		return super(ExportMovieWindow, self).setValue(widget, value)


	def getWidget(self, k):
		if LOG_ALL: self.__debug('')
		if k=='sequence_path':
			return self.sequence_pathWidget
		return self.gui.__dict__['field_'+k]

	# --------------------------------------------------------------------------


	def get_shots(self, selected_only=True):
		'''Return list of selected shots or all shots'''
		self.__debug('')
		shots = []
		rows = []
		if selected_only:
			# figure out which shots to convert based on the imseq path for each selected row
			selected = [r.sourcedata['image_sequence'] for r in self.views().getSelected()]
			shots = [x for x in self.shots if x['path_full'] in selected]
		else:
			shots = self.shots

		for i, s in enumerate(shots):
			if not isinstance(s, dict):
				shots[i] = s.__dict__

		return shots


	def __run(): pass

	def RUN(self, selected_only):
		shots = self.get_shots(selected_only)

		if not shots:
			self.showError(['No shots loaded', 'Nothing selected'][selected_only])
			return

		for i, s in enumerate(shots):
			if not isinstance(s, dict):
				shots[i] = s.__dict__ #drag drop hack


		max_size = self.getValue('rv_max_size')
		if max_size:
			max_size = map(int, max_size.split('x'))
		else:
			max_size = -1, -1

		max_size = 1280, 720

		ARGS = dict( individual_files = self.getValue('individual_files'),
		             sequence_path = self.getValue('sequence_path'),
		             sequence_filename = self.getValue('sequence_filename'),
		             rv_outfps   = self.getValue('rv_outfps'),
		             rv_quality  = self.getValue('rv_quality'),
		             rv_outgamma = self.getValue('rv_outgamma'),
		             rv_rthreads = self.getValue('rv_rthreads'),

		             rv_max_width   = max_size[0],
		             rv_max_height  = max_size[1],
		             submit_qube= self.getValue('submit_qube'),

		             movie_done_callback = self.on_movie_done,
		             batch_done_callback = self.on_batch_done
		             )

		shotdata = []
		for s in shots:
			entry = {} #  'audio_offset_seconds',
			for k in ('audio', 'audio_offset_frames', 'output_dir', 'output_name',
			          'cut_in', 'cut_out', 'edit_in', 'edit_out', 'image_sequence'):
				entry[k] = s.get(k)

			# PROJECT OVERRIDE - cheap solan hack fuck
			if 'solan2' in entry['image_sequence'] and 'animatic' not in entry['image_sequence']:
				entry['cut_in'] = s['version_data']['source_in']
				entry['cut_out'] = s['version_data']['source_out']

			shotdata.append(entry)

		if self.getValue('submit_qube'):
			self._setup_progressbar(len(shotdata))

		self.exporter = export.ExportMovies_Qt(self.gui.centralwidget, shotdata, **ARGS)
		if self.getValue('submit_qube'):
			self.exporter.submit()
		else:
			self.exporter.run()


	def _setup_progressbar(self, count):
		self.progressBar = progressbar.ProgressBarDialog(self.gui.centralwidget)
		self.progressBar.setText('Starting...')
		self.progressBar.setMinimumWidth(150)
		self.progressBar.setMinimum(0)
		self.progressBar.setMaximum(count)
		self.progressBar.setValue(0)
		try:
			self.progressBar.killThisBitch.connect(self.exporter.cancel)
		except Exception as err:
			print err
		self.progressBar.show()
		QtGui.QApplication.processEvents()


	# callbacks
	def on_movie_done(self, args):
		print 'movie done', args['name']
		if self.getValue('submit_qube'):
			self.progressBar.setText(args['name'])
			self.progressBar.increaseValue(1)
			QtGui.QApplication.processEvents()

	def on_batch_done(self, message):
		self.progressBar.hide()
		QtGui.QMessageBox.information(
	        self.gui.centralwidget, 'Done',  message, QtGui.QMessageBox.Ok)


	# --------------------------------------------------------------------------

	def __settings(): pass

	def set_defaults(self):
		if LOG_ALL: self.__debug('')
		pr = self.get_qsetting
		values = {}
		for name, default, datatype in self.defaults:
			#if name in ('selected_shots',):
			#	continue
			#widget = self.getWidget(name)

			if name.startswith('output') and self.args['output']:
				continue
			if name in self.settings_override:
				value = self.settings_override[name]
			else:
				value = self.get_qsetting(name, default, datatype)
			self.setValue(name, value)
			values[name] = value

		if self.args['output']:
			self.setValue('output_'+self.args['output'], True)

		if values.get('output_default') or values.get('output_dailies'):
			self.setValue(self.gui.field_output_same, True)


	def closeEvent(self, event):
		self.settings_save()
		super(ExportMovieWindow, self).closeEvent(event)


	def get_settings(self):
		'''Returns dict of all current settings as set in gui - *not* what's
		stored in QSettings'''
		self.__debug('')
		settings = {}
		for name, default, datatype in self.defaults:
			widget = self.getWidget(name)
			settings[name] = self.getValue(name)
		return settings

	def settings_save(self):
		self.__debug('')
		if hasattr(self, '_RESTORED_DEFAULTS'):
			# The user has just restored defaults. don't save prefs if thats the
			# case, so we don't write the current settings over again.
			self.__debug('Cancel settingsWrite')
			return

		settings = self.get_settings()

		if CONFIG.debugging.printSaveSettings:
			print 'settings_save:'
			pprint.pprint(settings)

		qsettings = QtCore.QSettings(*self._app_id)
		for k, v in settings.items():
			qsettings.setValue(k, v)

		qsettings.setValue("window_geometry", self.saveGeometry())
		qsettings.setValue("window_state", self.saveState(1))
		self.CONTROLLER.settingsSave()
		map(str, qsettings.allKeys()) # debug


	def settings_restore(self):
		self.__debug('')

		settings = QtCore.QSettings(*self._app_id)
		settings.clear()
		self._RESTORED_DEFAULTS = True

		QtGui.QMessageBox.information(self.gui.centralwidget,
				                'Restored defaults',
				                ('Settings have been restored to default.'
		                         '\nChanges take effect after restart.'),
				                QtGui.QMessageBox.Ok)

	def restore_rvio_settings(self, *x):
		self.__debug('')
		for k, v in RV_DEFAULTS.items():
			try:
				self.setValue('rv_'+k, v)
			except:
				pass


	def get_qsetting(self, what, default=None, datatype=None): #E PYSIDE
		if LOG_ALL: self.__debug('')
		settings = QtCore.QSettings(*self._app_id)
		value = settings.value(what, None)
		if datatype is bool:
			if value=='false':
				return False
			if value=='true':
				return True
			if not isinstance(value, bool):
				return default
			return value
		elif datatype is float:
			if not isinstance(value, float):
				return default
			return value
		elif datatype is int:
			if not isinstance(value, int):
				return default
			return value
		return value

	# --------------------------------------------------------------------------

	def __view():pass
	def data(self):
		return self.CONTROLLER.DATA
	def views(self):
		return self.CONTROLLER.VIEWS()
	def view(self):
		return self.CONTROLLER.VIEW
	def model(self):
		return self.CONTROLLER.MODEL

	def _setup_qgrid(self):
		self.__debug('')
		args = dict(
		    parent = self.gui.centralwidget,
			objectName2018 = 'export_gui/grid-0nb',
		    APPX = self.app,
			#window = self,
			#data = [],
			dark = DARK,
			acceptDropXXX = True,
	        thumbnailRatio = 1.77777777,
			classes = {
				'view': View,
				'model': Model,
				'data': DisplayData},
			columnConfig = COLUMNS)
		controller = qgrid.Controller(**args)
		controller.views.setAcceptDrops(True)

		controller.signal_modelDataEdited.connect(self._on_data_changed)
		return controller

	def _on_data_changed(self, column, rowdata, value, bugfixwhore):
		sourcedata = dict((s['image_sequence'], s) for s in self.shots)
		path = rowdata['image_sequence']
		#if path in sourcedata:
		sourcedata[path][column.code] = value

	# --------------------------------------------------------------------------

	def play(self, selected_only=False, rvpush_operation=''):
		self.__debug('')
		shotdata = self.get_shots(selected_only)
		selected_rows = self.views().getSelected()
#djv
##		if os.getenv("USERDOMAIN") != "QVISTEN":
##			if not selected_rows and selected_only:
##				shotdata = self.get_shots(selected_only=False)
##
##			if hasattr(self, 'playback_subprocess'):
##				os.system("taskkill /im djv_view.exe /f")
####				try:
####					self.playback_subprocess.terminate()
####				except Exception as err:
####					os.system("taskkill /im djv_view.exe /f")
##
##			import subprocess
##			self.playback_subprocess = subprocess.Popen(
##			    (r'"C:\Program Files (x86)\djv 0.8.3\bin\djv_view.exe" '+\
##			     shotdata[0]['_files'][0]),
##			    shell = True)
##			return

		if selected_only and not selected_rows:
			self.showError('Nothing selected')
			return

		if selected_only and not selected_rows:
			self.showError('Nothing selected')
			return

		if not shotdata:
			self.showError(['No shots loaded', 'Nothing selected'][selected_only])
			return
		self.signal_command.emit('play', {'shotdata': shotdata,
		                                  'rvpush_operation': rvpush_operation,
		                                  'fps': self.getValue('rv_outfps')})




	def showError(self, message):
		self.__debug('')
		QtGui.QMessageBox.critical(self, 'Rvio Error',  message,
				                   QtGui.QMessageBox.Ok)

	def setWindowTitle(self, *x):
		#QtGui.QMainWindow.setWindowTitle(self, __file__)
		#return

		self.__debug('')

		try:
			this_script_version = Path(__file__.lower()).replace('\\', '/').splitstr('/qscripts/')[1].splitstr('_')[1]
		except:
			this_script_version = ''

		try:
			title = NAME \
			    % {'name': qshot.__packagename__,
			       'version': qshot.__version__,
			       'status': qshot.__status__,
			       'where': this_script_version,
			       'rows': len(self.data())}
		except:
			title = 'MovieDrop'

		QtGui.QMainWindow.setWindowTitle(self, title)

	def show_overlay_dialog(self):
		import qshot.apps.moviedrop.ui.rvio_overlay_ui as ui
		dialog = QtGui.QDialog(self)
		gui = ui.Ui_Dialog()
		gui.setupUi(dialog)

		import os
		example_overlay = QtGui.QIcon()
		example_overlay.addPixmap(QtGui.QPixmap(os.path.dirname(ui.__file__) + '/example_overlay.jpg'))
		gui.example_overlay.setIcon(example_overlay)
		gui.example_overlay.setIconSize(QtCore.QSize(700, 387))

		example_slate = QtGui.QIcon()
		example_slate.addPixmap(QtGui.QPixmap(os.path.dirname(ui.__file__) + '/example_slate.jpg'))
		gui.example_slate.setIcon(example_slate)

		dialog.show()



#from qshot.gui.menus2 import PlaybackOptionsMenu
class ToolBar(tb2.ToolBar):
	tb_play_pressed = QtCore.pyqtSignal()
	tb_play_selected_pressed = QtCore.pyqtSignal()
	tb_open_sourcedir = QtCore.pyqtSignal()
	tb_open_outputdir = QtCore.pyqtSignal()
	tb_open_movie = QtCore.pyqtSignal()

	__debug = loggers.register_logger('mov.gui.ToolBar').debug

	def __init__(self, *args, **kwargs):
		self.__debug('')
		self.config_global = kwargs.pop('config_global')
		super(ToolBar, self).__init__(*args, **kwargs)

	def add_items(self):
		self.__debug('')
		self.play_button = QtGui.QPushButton('Play')
		self.play_selected_button = QtGui.QPushButton('Play Selected')
		self.play_options_button = QtGui.QPushButton(' Playback')
		self.open_sourcedir = QtGui.QPushButton('Open Source')
		self.open_outputdir = QtGui.QPushButton('Open Output')
		self.open_movie = QtGui.QPushButton('Open Movie')

		self.logging = QtGui.QPushButton('LogWindow')
		logIcon = qicons.Icon(qshot.ROOT_EXTERNAL + '/logview/atagar.com__section_devLog.png').QIcon
		logCommand = lambda: os.startfile(qshot.ROOT_EXTERNAL + '/external/logview/logview2.pyw')


##		self.play_button.setIcon(qicons.film.play_darktheme.getQIcon())
##		self.play_selected_button.setIcon(qicons.film.play_smallArrow_darktheme.getQIcon())

		for butt, width, icon, callback in (
		    [self.play_button,          50, qicons.film.play_darktheme.getQIcon(),             self.tb_play_pressed],
		    [self.play_selected_button, 90, qicons.film.play_smallArrow_darktheme.getQIcon(),  self.tb_play_selected_pressed],
		    [self.play_options_button,  90, qicons.film.playback_config.getQIcon(),            None],
		    [self.open_sourcedir,       90, qicons.actions.nounproject_folder_open.getQIcon(), self.tb_open_sourcedir,        ],
		    [self.open_outputdir,       90, qicons.actions.nounproject_folder_open.getQIcon(), self.tb_open_outputdir],
		    [self.open_movie,           90, qicons.shotgun.Shot.getQIcon(),                    self.tb_open_movie],
		    [self.logging,              90, logIcon,                                           logCommand],
		    ):
			self.mainLayout.addWidget(butt)
			butt.setFlat(True)
			butt.setFixedWidth(width)
			butt.setIcon(icon)
			if callback:
				butt.clicked[bool].connect(callback)

##		self.playback_options = PlaybackOptionsMenu(self,
##		                                    self.config_global,
##		                                    exclude=['play_audio','play_format'])
##		self.play_options_button.setMenu(self.playback_options)


		# calling super also adds the view butons
		super(ToolBar, self).add_items()

##		self.add_spacer(1,1,True)
##
##		self.view_buttons = tb2.ViewButtons(self, )
##		self.mainLayout.addWidget(self.view_buttons)

##class HtmlDelegate(qgrid.HtmlDelegate):
##	def getColors(self, painter, option, index, data=None):
##		fontColor, backgroundColor = \
##		        super(HtmlDelegate, self).getColors(painter, option, index, data)
##		return fontColor, backgroundColor
##
##	def sizeHint(self, option, index):
##		return QtCore.QSize(11, 40)



class View(qgrid.TreeView):
##	def __init__(self, *args, **kwargs):
##		super(View, self).__init__(*args, **kwargs)
##
##		self.header().setClickable(False)
##		self.header().setStretchLastSection(True)

##	def setDelegates(self):
##		super(View, self).setDelegates()
##
##		# clumsy:
##		for i, col in enumerate(self.CONTROLLER.COLUMNS._columns):
##			if col['datatype'] in ('icon', 'image'):
##				continue
##			delegate = HtmlDelegate(self, dark=DARK, **col)
##			self.delegates[col['name']] = delegate
##			col['delegate'] = delegate
##			self.setItemDelegateForColumn(i, delegate)

	def contextMenu(self, position):
		'''Builds the right click menu for the view.'''
		#self.__debug('')
		return ContextMenu(self, position)



class Model(qgrid.TreeModel):
	def __init__(self, *args, **kwargs):
		super(Model, self).__init__(*args, **kwargs)

##	def data(self, index, role):
##		if role != Qt.ForegroundRole:
##			return super(Model, self).data(index, role)
##		return (CONFIG.namedColors['lightGray'], CONFIG.namedColors['darkGray'])[dark]

	_dupe_file_warning = ('A file with the same name already exists.\n'
	                      'It was created on %s\n\n'
	                      'It will be overwritten unless you move it, or double\n'
	                      'click this cell to change the output name')

	def setData(self, index, newValue, role):
		if newValue is None:
			newValue = ''
		if not str(newValue).endswith('.mov') and not str(newValue).endswith('.mp4'):
			newValue +=  '.mov'

		super(Model, self).setData(index, newValue, role)

		# highlight if file exists
		treeItem = index.internalPointer()
		if not index.isValid():
			print 'invalid index'
			return
		outputpath = Path(treeItem.get('output_dir')['value'], newValue)

		if outputpath.exists():
			output_name = treeItem.get('output_name')
			date = outputpath.created().format('%A, %B %d, %Y, %H:%M')
			output_name.update({
				'value_display': '<font color=red>%s</font>' % output_name['value'],
				'tooltip': self._dupe_file_warning % date})

	def setupModelData_addRow(self, rowData, parent, columnNames, isGroupingRow, groupSortValue=None):#, key):
		super(Model, self).setupModelData_addRow(rowData, parent, columnNames, isGroupingRow, groupSortValue)
		outputpath = Path(rowData['output_dir']['value'],
		                  rowData['output_name']['value'])

		try:
			if outputpath.exists():
				date = outputpath.created().format('%A, %B %d, %Y, %H:%M')
				rowData['output_name'].update({
					'value_display': '<font color=red>%s</font>' % rowData['output_name']['value'],
					'tooltip': self._dupe_file_warning % date})
		except:
			pass # fail 2015




class ContextMenu(QtGui.QMenu):
	def __init__(self, parent, position):
		super(ContextMenu, self).__init__(parent)
		#self.menu = QtGui.QMenu()
		self.parent = parent
		self.selected = parent.getSelected()
		self.single = len(self.selected)==1
		#if parent.data:
		if not self.selected:
			self.makeAction('Nothing selected')
		else:
			#self.column = self.selected[0].columnConfig
			self.setupMenu()
			self.exec_(parent.viewport().mapToGlobal(position))

	def setupMenu(self):
		rowdata = self.selected[0].rowdata
		rowdata = dict([(c['name'],c) for c in self.selected[0].rowdata])
		sourcefolder = Path(rowdata['image_sequence']['value']).parent
		destfolder = Path(rowdata['output_dir']['value'])
		outputfile = Path(destfolder, rowdata['output_name']['value'])

		self.makeAction('Open Source Folder',
				        lambda x, pth=sourcefolder: pth.startfile(),
				        enabled = sourcefolder.exists())
		self.makeAction('Open Output Folder',
				        lambda x, pth=destfolder: pth.startfile(),
				        enabled = destfolder.exists())
		self.makeAction('Open Movie',
				        lambda x, pth=outputfile: pth.startfile(),
				        enabled = outputfile.exists())

	def makeAction(self, label, callback=None, enabled=True):
		action = QtGui.QAction(self)
		action.setText(label)
		if callback:
			action.triggered.connect(callback)
		if not enabled:
			action.setDisabled(True)
		self.addAction(action)


# FOUNDRY_LICENSE_FILE S:\installers\licenser\Nuke\client.lic

class DisplayData(qgrid.DisplayData):
	def setRowData(self, i, rowdata):
		row = super(self.__class__, self).setRowData(i, rowdata)
		row['type'] = 'shot'

		#info = ''
		iminfo = rowdata.get('image_sequence_info')
		missing = False
		if iminfo:
			if iminfo.get('modified_str'):
				row['info']['value'] = '%s (%s)' % (iminfo['modified_str'], iminfo['modified_age'])
			missing = rowdata['image_sequence_info'].get('missing')

		if missing:
			for i, cn in enumerate(self.columnNames): # blahhhrggh, refactor this, bitch
				if self.columns[cn]['html']:# and cn=='image_sequence':
					if rowdata[cn] is not None:
						row[cn]['value_display'] = '<font color=grey>%s</font>' % rowdata[cn]
				else:
					grey = (1,111,222)#QtGui.QColor(1,111,222)
					row[cn]['textColor'] = ((grey,grey),(grey,grey))
			row['status']['value_display']   = '<font color=grey>Missing</font>'
			row['info']['value_display']     = '<font color=grey>Missing</font>'

		return row


class ScanSettings(QtCore.QObject):
	signal_refresh = QtCore.Signal()
	def __init__(self, parent):
		super(ScanSettings, self).__init__(parent)
		gui = parent.gui

		for butt in ('button_refresh', 'field_scan_all', 'field_use_proxy',
		             'field_scan_fullres', 'field_scan_proxy'):
			getattr(gui, butt).clicked.connect(lambda *x: self.signal_refresh.emit())


def main(splashscreen=None):
	ExportMovieWindow.launch(standalone=True,
	                         dark=True,
	                         splashscreen=splashscreen)
if __name__=='__main__':
	ExportMovieWindow.launch(standalone=True, dark=True)
