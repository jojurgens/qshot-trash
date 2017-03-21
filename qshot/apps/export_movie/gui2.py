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
import qshot.config as CONFIG
import _qshot_core
from qshot.qt import QtCore, QtGui, set_windows_app_id
from qshot.qt.QtCore import Qt
if __name__=='__main__':
	qapp = QtGui.QApplication([])

from qshot.qt.widgets.pathWidget import PathWidget
import qshot.gui.toolbar3 as tb2
from qshot.qt.window import MainWindow
import qshot.icons2 as qicons
import qshot.qgrid.delegates
import qshot.qgrid.view
import qshot.qgrid.model
import qshot.qgrid.menus
import qshot.programs.rv.rv as rv
import qshot.lib.debug

from qshot.lib.qpath import Path
import qshot.lib.image as image
import qshot.apps.export_movie.ui.export_movie_ui as ui
import qshot.apps.export_movie.export as export
import qshot.apps.export_movie.output_paths as output_paths
import qshot.qt.widgets.progressbar as progressbar

RELOAD = True

from qshot import loggers
LOG_ALL = True

import qshot.qgrid.data as data

DARK = True
BUGGY = True
NAME = 'MovieDrop 2.0 beta'

# blahrggh - move to global
RV_DEFAULTS = {
    'outfps': 24,
    'outgamma': 0.8,
    'rthreads': 6,
    'quality': 0.9,
    'codec': 'avc1'
}

{' ': 0,
 'audio': 0,
 'audio_offset_frames': 0,
 'audio_offset_seconds': 0,
 'cut_duration': 40,
 'cut_in': 0,
 'cut_out': 0,
 'image_info': 91,
 'image_sequence': 240,
 'movie_exists': 0,
 'name': 160,
 'output_dir': 236,
 'output_name': 179,
 'seconds': 0,
 'status': 0,
 'thumbnail': 82}

COLUMNS = [
    { 'name': 'thumbnail',     'datatype': 'image','width':  87},
    { 'name': 'name',          'datatype': 'text', 'width': 150},
    { 'name': 'cut_duration',  'datatype': 'int',  'width':  40},
    { 'name': 'image_sequence','datatype': 'text', 'width': 240},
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
	    'html':True,
	    'wordwrap': True})
del(c)


class MovieDropApp(_qshot_core.Application):
	__id__ = ('qScripts','asdfasdf%s' % qshot.__version__)


class MovieDropApp(object):

	__logname = 'apps.export_movie.gui.MovieDropApp'
	__debug = loggers.register_logger(__logname).debug
	__signal = loggers.register_logger(__logname+'.signals').warn


	def __init__(self,
		         parent_widget = None,
		         projectname = 'PROJECT',
	             #MEGA = None,
		         #seqname = 'SEQ',
		         #step = 'STEP',
		         shots = None,
		         imseqs = None,
		         dark = True,
		         standalone = True,
	             project_root = '',
	             config_global = None,
	             junior = False,
	             #junior = False,
	             #splashscreen = None,

	             allow_drop = True,
	             hide_widgets = None,
	             # override defaults/saved settings
	             output = '', # default custom same parent common dailies
		         **kwargs):
		self._gui_args = {'parent': parent_widget,
				          'dark': dark,
				          'junior': junior,
				          'config_global': config_global,
				          'allow_drop': allow_drop,
				          'hide_widgets': hide_widgets}
		self._gui_args.update(kwargs)
		del(dark, allow_drop, hide_widgets, junior)
		self.settings_override = kwargs

		self.DICT = self.__dict__
		self.config_global = config_global or {}
		self.config_global['playback'] = {
		        'playback_format': '',
		        'play_audio': '',
		        'rvpush_operation': 'set',
		        'rvpush_tag': str(randint(1000,9999))
		    }
		#self.args = {
		#    'output': output,
		#    'allow_drop': allow_drop,
		#    'project_root': project_root,
		#    'hide_widgets': hide_widgets or [],
		#    'junior': junior
		#}
		#self.config_page = {'name': 'MovieDrop'}

		# BUILD
		#super(ExportMovieWindow, self).__init__(parent)
		#self.gui.field_sequence_filename.setEnabled(True)

		# todo: self.check_rv()
		#self.settings_override = kwargs

		if standalone:
			# tell logview to clear its contents
			self.__debug('CLEAR_LOGVIEW!')

		self.__debug('')
		#self.resize(QtCore.QSize(1400, 800))
		#self.junior = junior
		#self.splashscreen = splashscreen
		self.standalone = standalone

		#self.imseq_info_hack = {}
		self.imseq_parser = None

		self.projectname = projectname
		self.exporter = None

		#self.seqname = seqname
		#self.step = step

		# deepcopy passed shot; we will be modifying the data, so don't want to mess up qshot
		#self.shots = deepcopy(shots) or []

		#self.imseqs = imseqs or {}
		#self.imseqs_all = {}
		#self.current_jobs = []
		#self.dropped = []

##		self.defaults = self._defaults
##		for k, v in (self._defaults):
##			if k in

		#super(ExportMovieWindow, self).__init__(self, parent, **kwargs) # parent=parent,


	def __scan(self, files, filetypes, callback):

		self.imseq_parser = imseq.GetImSeqs(files,
		                                    filetypes = filetypes,
		                                    movies = self.getValue('scan_movies'),
		                                    use_proxy = self.getValue('use_proxy'),
		                                    find_proxy = self.getValue('scan_all'),
		                                    minimum_length=self.getValue('minimum_length'))


		for imseq in self.imseq_parser.scan():
			self.on_found_imseq(imseq)


	def __on_found_imseq(self, imseq):
		if isinstance(imseq, basestring): # does that happen?
			# probably movie
			if imseq in self.imseqs:
				#prinxt 'Already loaded:',imseq.imseq_path
				return

			imseq_data = {'imseq_path': imseq,
			              'name': Path(imseq).stem,
			              'movie': True}
			for k in ('_files', 'cut_duration', 'cut_in', 'image_info', 'thumbnail'):
				imseq_data[k] = None

			try:
				info = self.get_movie_info(imseq)
			except:
				info = 'error'
			imseq_data['image_info'] = info
			imseq_data['info'] = info

			self.imseqs[imseq] = imseq_data
			self.shots.append(imseq_data)
		else:
			if imseq.imseq_path in self.imseqs:
				#prinxt 'Already loaded:',imseq.imseq_path
				return

			self.imseqs[imseq.imseq_path] = imseq
			self.shots.append(imseq)

			imseq_info = self.get_image_info(imseq._files[0])
			if 'READ ERROR' in imseq_info[0]:
				# 2.3.7 handle ImageMagick identify errors
				#('READ ERROR: identify.exe: unable to open image `Cannot read image file "N:/knutsen/footage/q002.5/shots/q002.5_s008.0/output_render/main-v671/q002.5_s008.0-main-v671-beauty.3301.exr". The file format version number\'s flag field contains unrecognized flags.\': No such file or directory @ error/exr.c/ReadEXRImage/193.\r\n',
				imseq['image_info'] = imseq_info[0]
				imseq['info'] = imseq_info[0]
				imseq.thumbnail = None
			else:
				imseq['image_info'] = imseq_info[0]
				imseq['info'] = imseq_info[1]

				imseq.thumbnail = {'thumbnail': {
					'path': imseq['thumbnail'],
					'sizes': [(imseq_info[1]['width'], imseq_info[1]['height'])]}}

		self.load()

		self.model().layoutChanged.emit()

		# cheap hack to ensure that boxView refreshes
		if self.CONTROLLER.viewManager.currentViewType in ('kuk_boxView', 'boxView', 'all'):
			self.CONTROLLER.boxView.hide()
			self.CONTROLLER.boxView.show()

		QtGui.QApplication.processEvents()


class ExportMovieWindow(MainWindow):

	_app_id = ('qScripts','asdfasdf%s' % qshot.__version__)
	windowIcon = qicons.Icon(qicons._ROOT,'launcher/QuickTime.png')
	#windowIcon = Path(__file__).parent / 'ui/buggy_icon.png'

	__logname = 'apps.export_movie.gui.ExportMovieWindow'
	__debug = loggers.register_logger(__logname).debug
	__signal = loggers.register_logger(__logname+'.signals').warn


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
		         #projectname = 'PROJECT',
	             #MEGA = None,
		         ##seqname = 'SEQ',
		         ##step = 'STEP',
		         #shots = None,
		         #imseqs = None,
		         #dark = True,
		         #standalone = True,
	             #project_root = '',
	             config_global = None,
	             junior = False,
	             #junior = False,
	             #splashscreen = None,

	             allow_drop = True,
	             hide_widgets = None,
	             # override defaults/saved settings
	             output = '', # default custom same parent common dailies
		         **kwargs):
		set_windows_app_id('MovieDrop')
		#if MEGA:
		#	self.APP = MEGA
		#elif parent:
		#	self.APP = parent.APP
		#else:
		#	raise qshot.ArgumentError('app')
		self.APP = app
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
		    #'project_root': project_root,
		    'hide_widgets': hide_widgets or [],
		    'junior': junior
		}
		self.config_page = {'name': 'MovieDrop'}

		# BUILD
		super(ExportMovieWindow, self).__init__(parent)
		self.gui.field_sequence_filename.setEnabled(True)

		# todo: self.check_rv()
		self.settings_override = kwargs

		if standalone:
			# tell logview to clear its contents
			self.__debug('CLEAR_LOGVIEW!')

		self.__debug('')
		self.resize(QtCore.QSize(1400, 800))
		#self.junior = junior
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
		self.dropped = []

##		self.defaults = self._defaults
##		for k, v in (self._defaults):
##			if k in

		#super(ExportMovieWindow, self).__init__(self, parent, **kwargs) # parent=parent,



	@property
	def imseq_parser(self): return self.APP.imseq_parser
	@property
	def projectname(self): return self.APP.projectname
	@property
	def exporter(self): return self.APP.exporter
	@property
	def shots(self): return self.APP.shots
	@property
	def imseqs(self): return self.APP.imseqs
	@property
	def imseqs_all(self): return self.APP.imseqs_all
	@property
	def current_jobs(self): return self.APP.current_jobs
	@property
	def dropped(self): return self.APP.dropped



	def setupUi(self, x):
		self.gui = ui.Ui_MainWindow()
		self.gui.setupUi(self)
		if not self.args['allow_drop']:
			self.gui.groupBox_scan_folders_options.hide()

	def show(self):
		super(ExportMovieWindow, self).show()
		#qenv.qt_checkout_required_programs(self.gui.centralwidget)


	def setupUi_after(self):
		self.__debug('')
		self.set_defaults()
		#self.gui.progressBar.hide()
		#self.gui.progressMessage.hide()
		self.CONTROLLER = self._setup_qgrid()
		#self.view_layout = self.CONTROLLER.views.setupLayout(None)
		#self.layout_views.addLayout(self.view_layout)

		self.toolbar = ToolBar(self,
		                       MEGA = self.APP,
		                       config_global = self.config_global,
		                       config_page = self.config_page,
		                       view_controller=self.CONTROLLER)

		layout = self.gui.view_parentFrame.findChildren(QtGui.QVBoxLayout)[0]
		layout.addWidget(self.toolbar)
		layout.addLayout(self.CONTROLLER.mainLayout)

		self.custom_pathWidget = PathWidget(self)
		self.custom_pathWidget.setStatusTip('Drag and drop a folder here, or use the browse button')
		self.gui.widget_outputDir.children()[0].addWidget(self.custom_pathWidget)

		self.sequence_pathWidget = PathWidget(self)
		self.sequence_pathWidget.setStatusTip('Drag and drop a folder here, or use the browse button')
		layout = QtGui.QVBoxLayout()
		layout.setMargin(0)
		self.gui.sequence_pathWidget_daddy.setLayout(layout)

		self.gui.sequence_pathWidget_daddy.children()[0].addWidget(self.sequence_pathWidget)

		self.load()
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

##		self.junior = True
##		if self.junior:
##			self.gui.groupBox_outputSeqShot.hide()
##			self.gui.groupBox_outputWhere.hide()
##			self.gui.widget_outputDir.hide()
##			self.gui.label.hide()
##			self.gui.groupBox_movieSettings.hide()
##			self.gui.groupBox_slateOverlay.hide()
##			self.gui.groupBox_commands.hide()

		for butt in [self.toolbar.play_button, self.toolbar.play_selected_button,
		             self.toolbar.open_sourcedir, self.toolbar.open_outputdir, self.toolbar.open_movie]:
			butt.setEnabled(len(self.data())>0)

		if self.args['hide_widgets']:
			for name in self.args['hide_widgets']:
				getattr(self.gui, name).hide()
		if self.args['junior']:
			for name in  ['groupBox_outputSeqShot', 'groupBox_sequenceOutput']:
				getattr(self.gui, name).hide()
			for k in self.CONTROLLER.COLUMNS.getColumnNames():
				if k not in ('thumbnail', 'name', 'cut_duration', 'image_sequence',
				             'output_dir', 'output_name', 'image_info'):
					self.CONTROLLER.gridView.hideColumn(k)

		if self.getValue('single_file'):
			self.gui.groupBox_sequenceOutput.setEnabled(True)

##		if BUGGY:
##			icon = QtGui.QIcon(Path(__file__).parent / 'ui/buggy_logo.png')
##			self.gui.pushButton.setIcon(icon)
##			self.gui.pushButton.hide()

	def __signals(): pass

	def initSlots_after(self):
		self.__debug('')

		#self.signals = SignalsHolder(self)

		self.gui.button_exportSelected.clicked[bool].connect(lambda x: self.RUN(True))
		self.gui.button_exportAll.clicked[bool].connect(lambda x: self.RUN(False))

		for field in ('single_file', 'individual_files',
				      'output_common', 'output_default', 'output_custom',
				      'output_same', 'output_parent', 'output_dailies'):
			self.getWidget(field).clicked[bool].connect(self.load)

		#self.getWidget('single_file').setDisabled(True)

		self.gui.field_prefix.textEdited.connect(self.load)
		self.gui.field_subdir.textEdited.connect(self.load)
		self.gui.field_prefix_parentdir.clicked.connect(self.load)

		#self.views().connect('receivedDropShit', self.onReceivedDrop)
		self.CONTROLLER.viewManager.connect('receivedDropShit', self.onReceivedDrop)
		#self.CONTROLLER.views.views()[1].receivedDropShit.connect(self.onReceivedDrop)

		self.gui.button_clear.clicked[bool].connect(self.clear)
		self.gui.button_refresh.clicked[bool].connect(self.rescan)
		self.gui.button_restore_rvio_settings.clicked[bool].connect(self.restore_rvio_settings)

		self.gui.field_scan_all.clicked[bool].connect(self.rescan)
		self.gui.field_use_proxy.clicked[bool].connect(self.rescan)
		self.gui.field_scan_fullres.clicked[bool].connect(self.rescan)
		self.gui.field_scan_proxy.clicked[bool].connect(self.rescan)
		self.gui.field_scan_movies.clicked[bool].connect(self.rescan)
		self.gui.sequence_refresh.clicked[bool].connect(self.load)

		#self.gui.button_slate_overlay.clicked[bool].connect(self.show_overlay_dialog)

		self.custom_pathWidget.lineEdit.textChanged.connect(self.load)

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
		self.CONTROLLER.signal_selectionChanged_DATA.connect(self.on_selectionChanged)

		self.initHotkeys()


	def startfile(self, what):
		rows = self.views().getSelected()
		if not rows:
			self.showError('Nothing selected')
		else:
			try:
				# i think this works with drop
				rowdata = dict([(c['name'],c) for c in rows[0].rowdata])
				sourcefolder = Path(rowdata['image_sequence']['value']).parent
				destfolder   = Path(rowdata['output_dir']['value'])
				outputfile   = Path(destfolder, rowdata['output_name']['value'])
			except:
				sourcedata = rows[0].sourcedata
				sourcefolder = Path(sourcedata['image_sequence']).parent
				destfolder   = Path(sourcedata['output_dir'])
				outputfile   = destfolder / sourcedata['output_name']

			if what=='sourcedir' and sourcefolder.exists():
				sourcefolder.startfile()
			elif what=='outputdir' and destfolder.exists():
				destfolder.startfile()
			elif what=='movie' and outputfile.exists():
				outputfile.startfile()
			else:
				self.showError('%s not found' % ('Folder', 'Movie')[what=='movie'])

	def on_selectionChanged(self, *x):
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
			cell = item.cell(index)
			if not cell._columnConfig.editable:
				self.play(True)
##		else:
##			self.play(True)

##	def keyPressEvent(self, event):
##		self.__debug('')
##		#(event.type()==QEvent.KeyPress) and (event.key()==Qt.Key_Tab):
##		keyPress = QtCore.QEvent.KeyPress
##		if event.type() == keyPress and event.key() in (Qt.Key_Enter, Qt.Key_Return):
##			self.RUN()
##		#if event.type() == keyPress and event.key() == Qt.Key_Space:
##		#	self.play()
##		super(self.__class__, self).keyPressEvent(event)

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
		self.dropped.extend(files)
		self.scan(files)

	def __scan(self, files):
		self.__debug('')
		import qshot.apps.export_movie.imseq as imseq
		if RELOAD: reload(imseq)

		filetypes = []
		if self.getValue('scan_proxy'):
			filetypes = ['jpg','jpeg','png']
		elif self.getValue('scan_fullres'):
			filetypes = ['exr','dpx']
		#if self.getValue('scan_movies'):
		#	filetypes.extend(['mov','mp4', 'm4v', 'avi', 'mpg', 'mpeg'])

		self.setCursor(Qt.BusyCursor)
		self.APP.scan(files, filetypes)
		self.setCursor(Qt.ArrowCursor)

		#self.imseq_parser = imseq.GetImSeqs(files,
		#                                    filetypes = filetypes,
		#                                    movies = self.getValue('scan_movies'),
		#                                    use_proxy = self.getValue('use_proxy'),
		#                                    find_proxy = self.getValue('scan_all'),
		#                                    minimum_length=self.getValue('minimum_length'))
        #
		#self.setCursor(Qt.BusyCursor)
        #
		#for imseq in self.imseq_parser.scan():
		#	self.on_found_imseq(imseq)
        #
		#self.setCursor(Qt.ArrowCursor)



	def scan(self, files):
		self.__debug('')
		import qshot.apps.export_movie.imseq as imseq
		if RELOAD: reload(imseq)

		filetypes = []
		if self.getValue('scan_proxy'):
			filetypes = ['jpg','jpeg','png']
		elif self.getValue('scan_fullres'):
			filetypes = ['exr','dpx']
		#if self.getValue('scan_movies'):
		#	filetypes.extend(['mov','mp4', 'm4v', 'avi', 'mpg', 'mpeg'])

		self.imseq_parser = imseq.GetImSeqs(files,
		                                    filetypes = filetypes,
		                                    movies = self.getValue('scan_movies'),
		                                    use_proxy = self.getValue('use_proxy'),
		                                    find_proxy = self.getValue('scan_all'),
		                                    minimum_length=self.getValue('minimum_length'))

		self.setCursor(Qt.BusyCursor)

		for imseq in self.imseq_parser.scan():
			self.on_found_imseq(imseq)

		self.setCursor(Qt.ArrowCursor)


	def rescan(self):
		self.clear(clear_dropped=False)
		self.scan(self.dropped)


	def clear(self, clear_dropped=True):
		#self.gui.buttonBox.setEnabled(True)
		if clear_dropped:
			self.dropped = []
		self.CONTROLLER.clear()
		QtGui.QApplication.processEvents()
		self.imseqs = {}
		self.shots = []
		self.on_selectionChanged()


	def get_image_info(self, img):
		print img
		try:
			info = image.identify(img, errors='return')
		except Exception as err:
			if "'ascii' codec" in str(err):
				return (u'<font color=red>ÆØÅ error</font>', {})
			else:
				return (u'<font color=red>Error: %s</font>'%str(error), {})

		if isinstance(info, basestring):
			return ('READ ERROR: '+info, {})

		return ('%(dimensions)s (%(aspect_str)s) %(filesize)s' % info, info)

	def get_movie_info(self, movie):
		import qshot.lib.video as video
		info = video.MediaInfo(movie)
		return '{width}x{height}, {frame_rate} fps, {codec_name}'.format(**info.__dict__)


	def on_found_imseq(self, imseq):
		if isinstance(imseq, basestring): # does that happen?
			# probably movie
			if imseq in self.imseqs:
				#prinxt 'Already loaded:',imseq.imseq_path
				return

			imseq_data = {'imseq_path': imseq,
			              'name': Path(imseq).stem,
			              'movie': True}
			for k in ('_files', 'cut_duration', 'cut_in', 'image_info', 'thumbnail'):
				imseq_data[k] = None

			try:
				info = self.get_movie_info(imseq)
			except:
				info = 'error'
			imseq_data['image_info'] = info
			imseq_data['info'] = info

			self.imseqs[imseq] = imseq_data
			self.shots.append(imseq_data)
		else:
			if imseq.imseq_path in self.imseqs:
				#prinxt 'Already loaded:',imseq.imseq_path
				return

			self.imseqs[imseq.imseq_path] = imseq
			self.shots.append(imseq)

			imseq_info = self.get_image_info(imseq._files[0])
			if 'READ ERROR' in imseq_info[0]:
				# 2.3.7 handle ImageMagick identify errors
				#('READ ERROR: identify.exe: unable to open image `Cannot read image file "N:/knutsen/footage/q002.5/shots/q002.5_s008.0/output_render/main-v671/q002.5_s008.0-main-v671-beauty.3301.exr". The file format version number\'s flag field contains unrecognized flags.\': No such file or directory @ error/exr.c/ReadEXRImage/193.\r\n',
				imseq['image_info'] = imseq_info[0]
				imseq['info'] = imseq_info[0]
				imseq.thumbnail = None
			else:
				imseq['image_info'] = imseq_info[0]
				imseq['info'] = imseq_info[1]

				imseq.thumbnail = {'thumbnail': {
					'path': imseq['thumbnail'],
					'sizes': [(imseq_info[1]['width'], imseq_info[1]['height'])]}}

		self.load()

		self.model().layoutChanged.emit()

		# cheap hack to ensure that boxView refreshes
		if self.CONTROLLER.viewManager.currentViewType in ('kuk_boxView', 'boxView', 'all'):
			self.CONTROLLER.boxView.hide()
			self.CONTROLLER.boxView.show()

		QtGui.QApplication.processEvents()

##		#self.load(updateView=False)
##		rows = [row for row in self.current_jobs if row['name']==shotname]
##		self.imseq_info_hack[str(shotname)]  = imseq_info
##		#for row in rows:
##		#	row['imseq_info'] = imseq_info
##		self.load(updateView=True)
##		#self.CONTROLLER.MODEL.layoutChanged.emit()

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
		        prefix_parentdir = self.getValue('prefix_parentdir'),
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
			shots = [s for s in self.shots if s.get('image_sequence', s.get('imseq_path')) in selected]
		else:
			shots = self.shots

		for i, s in enumerate(shots):
			if not isinstance(s, dict):
				shots[i] = s.__dict__

		return shots

	def load(self, *x, **kwargs):
		self.__debug('')
		if not self.shots:
			return
		args = self.get_args()

		if RELOAD: reload(output_paths)

		kwargs.update({'shots': self.shots})
		kwargs.update({'projectname': self.projectname})
		#return output_paths.OutputPaths(**kwargs).data

		self.shot_paths = \
		    output_paths.OutputPaths(projectname = self.projectname,
		                             shots = self.shots,
		                             shots_selected = self.get_shots(selected_only=True),
		                             **args)

		if self.getValue('single_file'):
			self.sequence_pathWidget.setText(self.shot_paths.sequence_path)
			self.gui.field_sequence_filename.setText(self.shot_paths.sequence_filename)
		else:
			self.sequence_pathWidget.setText('')
			self.gui.field_sequence_filename.setText('')

		shots__ = self.shots

		# PROJECT OVERRIDE
		for i, s in enumerate(self.shots):
			path = self.shot_paths.data[i]
			if '_full_path' not in path:
				# 2015-04-07 oh what the fuck
				path['_full_path'] = Path('{output_dir}/{output_name}'.format(**path).replace('//','/'))
			if 'solan2' in path['_full_path'] and 'animatic' not in path['_full_path']:
				# goddamn hackshit all over the place
				for k, v in path.items():
					if isinstance(v, basestring):
						path[k] = path[k].replace('_v001','')
						path[k] = path[k].replace('_v002','')
						path[k] = path[k].replace('_v003','')
						path[k] = path[k].replace('_v004','')
						path[k] = path[k].replace('_v005','')
						path[k] = path[k].replace('_v006','')
						path[k] = path[k].replace('_v007','')
			self.shots[i].update(path)
			self.shots[i]['movieDrop'] = True
			self.shots[i]['movie_exists'] = path['_full_path'].exists()
			self.shots[i]['entity_type'] = 'Shot' # delegates expect this
			self.shots[i]['faen i fitta'] = True # delegates expect this
##
##			# replace frame numbers in imseq path with hash
##			#if '#' not in s['image_sequence'] and
##			if '%' not in s['image_sequence'] and not s.get('movie'):
##				s['image_sequence'] = Path(s['image_sequence']).splitnum('%s', join=True)
##				#raise ValueError('imags_sequence paths must use % format')
##				#s['image_sequence'] = Path(s['image_sequence']).splitnum('#', join=True)

##			# some kind of hack used when drag'n dropping imseqs from file system
##			try:
##				shotnameHACK = str(s['image_sequence']).partition('shots/')[2].split('/')[0]
##				if shotnameHACK in self.imseq_info_hack:
##					s['imseq_info'] = self.imseq_info_hack[shotnameHACK]
##			except Exception as err:
##				prinxt err

		# more hack shit
		if self.standalone and self.getValue('single_file') and len(self.shots)>1:
			self.__debug('set name to common parent')
			pth = self.shots[0]['output_dir']
			# TEST THIS:
			pp=Path(pth)
			pp.name
			pth = (pth, pth[:-1])[pth[-1] == '/'] # stupid os.path.basename
			self.shots[0]['output_name'] = Path(pth).name + '.mov'

		#if self.DRAG_AND_DROP"
		self._fix_name_clashes(x)

		self.on_selectionChanged()

		if kwargs.get('updateView') is not False:
			if not self.shots:
				self.view().clear()
			else:
				selected_rows = [x.sourcedata['image_sequence']\
						          for x in self.view().getSelected()\
						          if not x.treeItemx.isGroupingRow]
				shotdata = []
				for s in self.shots:
					if not isinstance(s, dict):
						shotdata.append(s.__dict__.copy())
					else:
						shotdata.append(s.copy())
					shotdata[-1]['name'] = s.pop('imseq_name')
					try:# todo: fix in htmlbox delegate
						shotdata[-1]['seconds'] = int(s['cut_duration']/24)
					except:
						shotdata[-1]['seconds'] = ''

				self.CONTROLLER.updateView(shotdata)

				def select_rows_by_id(ids):
					indexes = []
					view = self.CONTROLLER.viewManager.currentView
					for index in view.getRows(indexes=True):
						item = index.internalPointer()
						if item.isGroupingRow:
							continue
						image_sequence = item.get('image_sequence')['value']
						if image_sequence in ids:
							indexes.append(index)
					view.selectRows(indexes)

				if selected_rows:
					select_rows_by_id(selected_rows)

				# restore selection
				# todo: move this to qgrid.controller

		# ugly temp hacking


	def _fix_name_clashes(self, x):
		# todo: output_paths.output_name doesnt work properly - N:\solan\asset\element
		return
		output_names = {}
		for s in self.shots:
			output_names.setdefault(s['output_name'], [])
			output_names[s['output_name']].append(s)
			if 'imseq_path' not in s:
				s['imseq_path'] = s['image_sequence'] # hack blaaahhrggh

		for name, movies in output_names.items():
			if len(movies) > 1:
				for i, mov in enumerate(sorted(movies, key=lambda x: x['imseq_path'])):
					parentdir = Path(mov['imseq_path']).parent.name
					mov['output_name'] = output_paths.output_name('', '%s - %s' % (parentdir,  mov['output_name']))

		output_names = {}
		for s in self.shots:
			output_names.setdefault(s['output_name'], [])
			output_names[s['output_name']].append(s)
		for name, movies in output_names.items():
			if len(movies) > 1:
				for i, mov in enumerate(sorted(movies, key=lambda x: x['imseq_path'])):
					name, ext = os.path.splitext(mov['output_name'])
					mov['output_name'] = '%s(%i)%s' % (name, i+1, ext)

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
			          'cut_in', 'cut_out', 'edit_in', 'edit_out', 'image_sequence',
			          'info'):
				entry[k] = s.get(k)

			# PROJECT OVERRIDE - cheap solan hack fuck
			# 2.3.7 - god what a joke, this failed in MovieDrop
			if 'solan2' in entry['image_sequence'] \
			   and 'animatic' not in entry['image_sequence']\
			   and 'version_data' in s:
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
		self.__debug('')
		if QtCore.PYSIDE:
			return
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
		if self.args['junior']:
			return

		if hasattr(self, '_RESTORED_DEFAULTS'):
			# The user has just restored defaults. don't save prefs if thats the
			# case, so we don't write the current settings over again.
			self.__debug('Cancel settingsWrite')
			return

		settings = self.get_settings()

		if CONFIG.IS_DEV:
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
		import qshot.qgrid.controller
		args = dict(
		    parent = self.gui.centralwidget,
			app_id = self._app_id,
			name = 'export_gui',
			#window = self,
			#data = [],
			dark = DARK,
			acceptDropXXX = True,
		    enableDragXXX = True,
	        thumbnailRatio = 1.77777777,
			classes = {
				'view': View,
				'model': Model,
				'data': DisplayData},
			columnConfig = COLUMNS)
		controller = qshot.qgrid.controller.Controller(**args)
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

		playback = self.config_global['playback']
		rvpush_operation = rvpush_operation or playback['rvpush_operation']

		if rvpush_operation == 'new':
			playback['rvpush_tag'] = str(randint(1000,9999))

		RV = rv.Rv(shotdata,
		           rvpush_operation=rvpush_operation,
		           rvpush_tag=playback['rvpush_tag'],
		           outfps=self.getValue('rv_outfps'))
		RV.play()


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
		import qshot.apps.export_movie.ui.rvio_overlay_ui as ui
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

##	def show_explanation(self):
##		#Recreational vehicle or RV is, in North America, the usual term for a motor vehicle or trailer equipped with living space and amenities found in a home.
##		##		def showSplash():
##			class Dialog(QtGui.QDialog):
##				def __init__(self, parent=None):
##					QtGui.QDialog.__init__(self, parent)
##
##					self.layout = QtGui.QVBoxLayout(self)
##					self.layout.setMargin(12)
##
##					text_rv = ('Recreational vehicle or <font color=yellow>RV</font> is, in North America, <br>'
##					           'the usual term for a motor vehicle or trailer equipped <br>'
##					           'with living space and amenities found in a home.')
##					label_rv = QtGui.QLabel(text_rv)
##					icon_rv = QtGui.QLabel()
##					icon_rv.setPixmap(QtGui.QPixmap(os.path.dirname(__file__) + '/ui/rv-127x111.png'))
##					layout_rv = QtGui.QHBoxLayout(self)
##					layout_rv.addWidget(icon_rv)
##					layout_rv.addWidget(label_rv)
##					text_buggy = ('A <font color=yellow>buggy</font> is an automobile with wheels that project<br>'
##					           'beyond the vehicle body, or a light, simple, <br>'
##					           'two-person carriage of the late 18th, 19th and <br>'
##					           'early 20th centuries, drawn usually by one or <br>'
##					           'sometimes by two horses.')
##					label_buggy = QtGui.QLabel(text_buggy)
##					icon_buggy = QtGui.QLabel()
##					icon_buggy.setPixmap(QtGui.QPixmap(os.path.dirname(__file__) + '/ui/Horse_Buggy.png'))
##					layout_buggy = QtGui.QHBoxLayout(self)
##					layout_buggy.addWidget(icon_buggy)
##					layout_buggy.addWidget(label_buggy)
##
##					self.layout.addLayout(layout_rv)
##					self.layout.addWidget(QtGui.QLabel())
##					self.layout.addLayout(layout_buggy)
##
##					self.show()
##			Dialog(self.gui.centralwidget)



#from qshot.gui.menus2 import PlaybackOptionsMenu
class ToolBar(tb2.ToolBar):
	tb_play_pressed = QtCore.pyqtSignal()
	tb_play_selected_pressed = QtCore.pyqtSignal()
	tb_open_sourcedir = QtCore.pyqtSignal()
	tb_open_outputdir = QtCore.pyqtSignal()
	tb_open_movie = QtCore.pyqtSignal()

	def __init__(self, *args, **kwargs):
		self.config_global = kwargs.pop('config_global')
		super(ToolBar, self).__init__(*args, **kwargs)

	def add_items(self):
		self.play_button = QtGui.QPushButton('Play')
		self.play_selected_button = QtGui.QPushButton('Play Selected')
		self.play_options_button = QtGui.QPushButton(' Playback')
		self.open_sourcedir = QtGui.QPushButton('Open Source')
		self.open_outputdir = QtGui.QPushButton('Open Output')
		self.open_movie = QtGui.QPushButton('Open Movie')
		if 'qshot-dev' in __file__:
			self.addWidget(qshot.lib.debug.build_reload_button(self))
			self.addWidget(qshot.lib.debug.build_wing_button(self))


##		self.play_button.setIcon(qicons.film.play_darktheme.getQIcon())
##		self.play_selected_button.setIcon(qicons.film.play_smallArrow_darktheme.getQIcon())

		for butt, width, icon, callback in (
		    [self.play_button,          50, qicons.film.play_darktheme.getQIcon(),             self.tb_play_pressed],
		    [self.play_selected_button, 90, qicons.film.play_smallArrow_darktheme.getQIcon(),  self.tb_play_selected_pressed],
		    [self.play_options_button,  90, qicons.film.playback_config.getQIcon(),            None],
		    [self.open_sourcedir,       90, qicons.actions.nounproject_folder_open.getQIcon(), self.tb_open_sourcedir,        ],
		    [self.open_outputdir,       90, qicons.actions.nounproject_folder_open.getQIcon(), self.tb_open_outputdir],
		    [self.open_movie,           90, qicons.shotgun.Shot.getQIcon(),                    self.tb_open_movie],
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

##class HtmlDelegate(qshot.qgrid.delegates.HtmlDelegate):
##	def getColors(self, painter, option, index, data=None):
##		fontColor, backgroundColor = \
##		        super(HtmlDelegate, self).getColors(painter, option, index, data)
##		return fontColor, backgroundColor
##
##	def sizeHint(self, option, index):
##		return QtCore.QSize(11, 40)



class View(qshot.qgrid.view.TreeView):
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



class Model(qshot.qgrid.model.TreeModel):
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

		if outputpath.exists():
			date = outputpath.created().format('%A, %B %d, %Y, %H:%M')
			rowData['output_name'].update({
			    'value_display': '<font color=red>%s</font>' % rowData['output_name']['value'],
				'tooltip': self._dupe_file_warning % date})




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

class DisplayData(qshot.qgrid.data.DisplayData):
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

def main(splashscreen=None, MEGA=None):
	ExportMovieWindow.launch(standalone=True,
	                         dark=True,
	                         MEGA = MEGA,
	                         splashscreen=splashscreen)

##def motif():
##	app = QtGui.QApplication([])
##	win = ExportMovieWindow(standalone=True)
##	import qshot.qt.darkscheme as ds
##	ds.applyScheme(win, style='motif')
##	win.shots()
##	sys.exit(app.exec_())


##from qshot.sql.model import Shot

##if __name__=='__main__':
##	shots = Shot.find(Shot.projectname=='knutsen', joinedload=['versions'])
##	cutlist = []
##	for shot in shots:
##		if not shot.versions:
##			continue
##		V = shot.versions[0]
##		cut = {
##		    #'shot': {
##		    'audio':        shot.audio,
##		    'audio_offset_frames': shot.audio_offset,
##		    'edit_in':      shot.edit_in,
##		    'edit_out':     shot.edit_out,
##		    'cut_in':       shot.cut_in,
##		    'cut_out':      shot.cut_out,
##		    'cut_duration':     shot.cut_duration,
##		    'thumbnail':    shot.thumbnail,#['thumbnail_path'],
##		    'image_sequence': V.pathXX(),
##		    'entity_type':  'Shot',
##		    #'image_sequence_info': shot.data.image_sequence_info,
##		    'seqname':      shot.seqname,
##		    'projectname':  'rulletrappen',
##		    #'step':         V.step,
##		    'name':         shot.code,
##		    'code':         shot.code,
##		    # 'imseq_age': shot.image_sequence.modified_age,
##		    #'movie': shot.movie,
##		    #'movie_age': shot.movie.modified_age
##		}
##		cutlist.append(cut)
##
##	ARGS = dict(projectname='rulletrappen',
##	            #seqname='q019.0',
##	            shots=cutlist,
##	            #step='light',
##	            standalone=False,
##	            output = 'default',
##	            dark=True)
##	ExportMovieWindow.launch(**ARGS)


if __name__=='__main__':
	import qshot
	#APP = BoffaBoffa()
	MovieDropApp(standalone=True,
		         dark=True)
