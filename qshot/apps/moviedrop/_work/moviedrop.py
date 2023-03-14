"""
This is PROBABLY an unfinished attempt to extract the imseq scanner to none-gui
app. I'm not sure.
"""
# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
from qshot.qsix import basestring
from qshot.qsix import map2
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

from random import randint

import qshot
import qshot.core
from qshot import Path
from qshot.qt import QtGui,QtCore,Qt
if __name__=='__main__':
	qapp = QtGui.QApplication([])

from qshot import loggers


class MovieDropApp(qshot.core.Application):
	##__id__ = ('qScripts','MovieDrop-%s' % qshot.__version__)
	id_2018 = [qshot.__id2__, 'MovieDrop']
	__logname = 'apps.export_movie.gui.MovieDropApp'
	__debug = loggers.getLogger(__logname).debug
	__signal = loggers.getLogger(__logname+'.signals').warn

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
	    ('scan_movies', False, bool),
	    ('minimum_length', 2, int),
##		('filetype_png', True, bool),
##		('filetype_jpg', True, bool),
##		('filetype_tif_tga', True, bool),
##		('filetype_exr', True, bool),
##		('filetype_dpx', True, bool),

	)


	def __init__(self,
		         parent_widget = None,
		         projectname = 'PROJECT',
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
		super(MovieDropApp, self).__init__(parent_widget=parent_widget,
				                           projectname=projectname)
		if standalone:
			# tell logview to clear its contents
			self.__debug('CLEAR_LOGVIEW!')

		self._gui_args = {'parent': parent_widget,
				          'dark': dark,
				          'junior': junior,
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
		#self.gui.f_sequence_filename.setEnabled(True)

		# todo: self.check_rv()
		self.settings_override = kwargs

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
		self.project_root = None
		self.exporter = None


		#self.seqname = seqname
		#self.step = step

		# deepcopy passed shot; we will be modifying the data, so don't want to mess up qshot
		if shots:
			from copy import deepcopy
			self.shots = deepcopy(shots)
		else:
			self.shots = shots or []

		self.imseqs = imseqs or {}
		self.imseqs_all = {}
		self.current_jobs = []
		self.dropped = []

##		self.defaults = self._defaults
##		for k, v in (self._defaults):
##			if k in

		#super(ExportMovieWindow, self).__init__(self, parent, **kwargs) # parent=parent,


	def build_gui(self):
		import qshot.apps.export_movie.gui2 as gui2
		self.window = gui2.ExportMovieWindow(app=self,
				                             config_global=self.config_global,
				                             **self._gui_args)
		self.window.signal_command.connect(lambda *x: self.execute_command(*x))
		return self.window

	def getValue(self, what):
		if self.window:
			return self.window.getValue(what)
		defaults = dict((x[0],x[1]) for x in self.defaults)
		return defaults[what]


	def scan(self, files, filetypes=None, scan_movies=None, use_proxy=None,
	         scan_all=None, minimum_length=None, callback=None):
		#args = {'filetypes':filetypes
		if not filetypes:
			filetypes = []
			if self.getValue('scan_proxy'):
				filetypes = ['jpg','jpeg','png']
			elif self.getValue('scan_fullres'):
				filetypes = ['exr','dpx']
		#if self.getValue('scan_movies'):
		#	filetypes.extend(['mov','mp4', 'm4v', 'avi', 'mpg', 'mpeg'])

		import qshot.apps.export_movie.imseq as imseq
		self.imseq_parser = imseq.GetImSeqs(files,
				                            filetypes = filetypes,
				                            movies = self.getValue('scan_movies'),
				                            use_proxy = self.getValue('use_proxy'),
				                            find_proxy = self.getValue('scan_all'),
				                            minimum_length=self.getValue('minimum_length'))


		for imseq in self.imseq_parser.scan():
			self.on_found_imseq(imseq)
			if callback:
				callback(imseq)


	def on_found_imseq(self, imseq, callback=None):
		if isinstance(imseq, basestring):
			# The scanner just returns a single string when it finds a movie file
			if imseq in self.imseqs:
				#prinxt 'Already loaded:',imseq.imseq_path
				return
			imseq_data = {'imseq_path': imseq,
						  'name': Path(imseq).stem,
						  'movie': True}
			for k in ('_files', 'cut_duration', 'cut_in', 'image_info', 'thumbnail'):
				imseq_data[k] = None

			try:
				info = self.window.get_movie_info(imseq)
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

			if self.window:
				imseq_info = self.window.get_image_info(imseq._files[0])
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

		if self.window:
			self.window._reloadAfterFoundStuff()

	def run(self, shots):
		"""Entry point for running or submitting the conversion jobs"""
		if isinstance(shots, dict) and list(shots.keys())==['shots']:
			shots = shots['shots'] # App.execute_command stupidity
		for i, s in enumerate(shots):
			if not isinstance(s, dict):
				shots[i] = s.__dict__ #drag drop hack

		max_size = self.getValue('rv_max_size')
		if max_size:
			max_size = map2(int, max_size.split('x'))
		else:
			max_size = -1, -1

		max_size = 1280, 720

		ARGS = dict( individual_files = self.getValue('individual_files'),
		             sequence_path  = self.getValue('sequence_path'),
		             sequence_filename = self.getValue('sequence_filename'),
		             export_movie   = self.getValue('export_movie'),
		             export_imseq   = self.getValue('export_imseq'),
		             submit_qube    = self.getValue('submit_qube'),
		             image_format   = self.getValue('image_format'),

		             rv_outfps      = self.getValue('rv_outfps'),
		             rv_quality     = self.getValue('rv_quality'),
		             rv_outgamma    = self.getValue('rv_outgamma'),
		             rv_rthreads    = self.getValue('rv_rthreads'),
		             rv_max_width   = max_size[0],
		             rv_max_height  = max_size[1],

		             movie_done_callback = self.window.on_movie_done,
		             batch_done_callback = self.window.on_batch_done
		             )

		shotdata = []
		for s in shots:
			entry = {} #  'audio_offset_seconds',
			for k in ('audio', 'audio_offset_frames', 'output_dir', 'output_name',
			          'cut_in', 'cut_out', 'edit_in', 'edit_out', 'image_sequence',
			          'info'):
				entry[k] = s.get(k)

			shotdata.append(entry)

		import qshot.apps.export_movie.export as export
		self.exporter = export.ExportMovies_Qt(self.window.gui.centralwidget,
		                                       shotdata, **ARGS)
		if self.getValue('submit_qube'):
			self.exporter.submit()
		else:
			self.exporter.run()


if __name__=='__main__':
	import qshot
	#APP = BoffaBoffa()
	app = MovieDropApp()
	app.exec_()

##if __name__=='__main__':
##	app = MovieDropApp()
##	app.scan(r'N:\knerten4\footage\from_storyline_20161209')