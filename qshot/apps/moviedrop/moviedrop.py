# -*- coding: utf-8-*-

from qshot.qt import QtGui, QtCore, Qt
from qshot.apps.moviedrop.gui import ExportMovieWindow
import qshot.qt.darkscheme as darkscheme
import qshot.apps.export_movie.output_paths as output_paths
from qshot import Path
from qshot import loggers

RELOAD = False
class MovieDrop(QtCore.QObject):
	snabel = QtCore.Signal(str)
	__debug = loggers.register_logger('mov.moviedrop.MovieDrop').debug

	def __init__(self, parent=None):
		super(MovieDrop, self).__init__(parent)
		self.__debug('')
		self.gui = ExportMovieWindow(parent)
		self.__debug('FINISHED GUI')
		self.gui.DADDY_HACK = self

		self.scanner = Scanner(self, self._onFoundImseq)

		darkscheme.applyScheme(self.gui)
		self.gui.signal_receivedDrop.connect(lambda files: self._handleDrop(files))
		self.gui.signal_refresh.connect(self.refresh)
		self.gui.signal_command.connect(self.commandDelegator)


	def _handleDrop(self, files):
		"""Called when ``self.gui.signal_receivedDrop`` is emitted. Calls ``self.scan()``"""
		self.__debug('')
		svanShit = self.scan(files)
		
	def scan(self, files):
		"""Called automatically when user drops files or folders into the window.
		Can also be called manually, in order to load specific folders into the
		gui. For example: ::

		  app = QtGui.QApplication([])
		  gui = MovieDrop()
		  def print_(x):
			  print x
		  gui.snabel.connect(prant)
		  gui.show()
		  gui.handleDrop([u'O:/AK 381 gb/AK Herman Final 183g/G/HH_Production/footage/q015.0/comp/q015.0_s007_elephant_image_sequence/q015.0_s007_elephant.25106.jpg'])
		  gui.handleDrop([u'N:/knutsen/footage/q003.0/shots/q003.0_s007.0/output_comp/v001/q003.0_s007.0_comp_v001.2901.jpeg'])
		  app.exec_()

		"""
		self.__debug('')
		print '\nhandleDrop', files
		gui = self.gui

		filetypes = []
		if self.getOption('scan_proxy'):
			filetypes = ['jpg','jpeg','png']
		elif self.getOption('scan_fullres'):
			filetypes = ['exr','dpx']

		GUI_ARGS = gui.get_args()		
		GUI_OUTPUT_ARGS = gui.get_args()

		self.scanner.scan(files, filetypes,
		                    movies = self.getOption('scan_movies'),
		                    use_proxy = self.getOption('use_proxy'),
		                    find_proxy = self.getOption('scan_all'),
		                    minimum_length = self.getOption('minimum_length'))

		self.load(self.scanner.data)
		gui.setCursor(Qt.ArrowCursor)	
		
	def load(self, data=None):
		self.__debug('')
		data = data or self.scanner.data
		self.gui.CONTROLLER.updateView(self.scanner.data)
		QtGui.QApplication.processEvents()

	def clear(self):
		self.__debug('')
		self.scanner.clear()

	def _onFoundImseq(self, imq):
		#self.__debug(str(img))
		print imq
		self.load()

	def refresh(self):
		self.__debug('')
		dropped = self.scanner.dropped[:]
		self.scanner.clear()
		self.handleDrop(dropped)

	# --------------------------------------------------------------------------

	def commandDelegator(self, what, args):
		self.__debug(what)
		if what=='startfile':
			self.startfile(**args)
		if what=='play':
			self.play(**args)

	def startfile(self, what, data):
		self.__debug('')
		try:
			# i think this works with drop
			#rowdata = dict([(c['name'],c) for c in rows[0].rowdata])
			sourcefolder = Path(data['image_sequence']['value']).parent
			destfolder   = Path(data['output_dir']['value'])
			outputfile   = Path(destfolder, rowdata['output_name']['value'])
		except:
			#sourcedata = rows[0].sourcedata
			sourcefolder = Path(data['image_sequence']).parent
			destfolder   = Path(data['output_dir'])
			outputfile   = destfolder / data['output_name']

		if what=='sourcedir' and sourcefolder.exists():
			sourcefolder.startfile()
		elif what=='outputdir' and destfolder.exists():
			destfolder.startfile()
		elif what=='movie' and outputfile.exists():
			outputfile.startfile()
		else:
			self.gui.showError('%s not found' % ('Folder', 'Movie')[what=='movie'])

	def play(self, shotdata, rvpush_operation, fps):
		self.__debug('')
		import qshot.programs.rv.rv as rv

		playback = self.gui.config_global['playback']
		rvpush_operation = rvpush_operation or playback['rvpush_operation']

		if rvpush_operation == 'new':
			playback['rvpush_tag'] = str(randint(1000,9999))

		RV = rv.Rv(shotdata,
			       rvpush_operation=rvpush_operation,
			       rvpush_tag=playback['rvpush_tag'],
			       outfps=fps)
		RV.play()

	def __gui_stuff(): pass

	def show(self):
		self.__debug('')
		self.snabel.emit('anal')
		self.gui.show()
	
	def getOption(self, key):
		return self.gui.getValue(key)



class Scanner(object):
	"""Handles dropped folders. This class is independent of Qt"""
	__debug = loggers.register_logger('mov.moviedrop.Scanner').debug

	def __init__(self, parent, callback):
		self.__debug('')
		self.parent = parent
		self.callback = callback
		self.imseq_parser = None
		self.imseq_dict = {}
		self.imseq_list = parent.gui.shots
		self.data = []
		self.dropped = []

	def clear(self):
		self.__debug('')
		self.imseq_dict.clear()
		del(self.imseq_list[:])
		del(self.data[:])
		del(self.dropped[:])

	def scan(self, files, filetypes, movies=False,
	         use_proxy=True, find_proxy=True,
	         minimum_length=2, **kwargs):
		self.__debug('')
		self.dropped.extend(files)
		self.dropped = sorted(set(self.dropped))
		import qshot.apps.moviedrop.imseq as imseq
		if RELOAD: reload(imseq)

		#if gui.getValue('scan_movies'):
		#	filetypes.extend(['mov','mp4', 'm4v', 'avi', 'mpg', 'mpeg'])

		self.imseq_parser = imseq.GetImSeqs(
		    files, filetypes=filetypes, movies=movies, use_proxy=use_proxy,
		    find_proxy=find_proxy, minimum_length=minimum_length)

		for imseq in self.imseq_parser.scan():
			self.handleDroppedImseq(imseq)


	def handleDroppedImseq(self, imseq, **kwargs):
		self.__debug(str(imseq))
		# removed dropping movie 
		if 1:
			if imseq.imseq_path in self.imseq_dict:
				print 'Already loaded:',imseq.imseq_path
				return

			self.imseq_dict[imseq.imseq_path] = imseq
			self.imseq_list.append(imseq)

			imseq_info = get_imseq_info(imseq._files[0])
			imseq['image_info'] = imseq_info[0]
			imseq['info'] = imseq_info[1]
			imseq.thumbnail = {'thumbnail': {
			    'path': imseq['thumbnail'],
			    'sizes': [(imseq_info[1]['width'], imseq_info[1]['height'])]}}

		self.getData_updateView_WTF()
		if self.callback:
			self.callback(self.data[-1])
		#gui.model().layoutChanged.emit()

	def getData_updateView_WTF(self):
		self.__debug('')
		gui = self.parent.gui
		#gui.__debug('')
		if not self.imseq_list:
			return
		GUI_OUTPUT_ARGS = gui.get_args()
		
		# removed kwargs handling		
##		kwargs = {}
##		kwargs.update({'shots': self.imseq_list})
##		kwargs.update({'projectname': gui.projectname})
##		#return output_paths.OutputPaths(**kwargs).data

		gui.shot_paths = \
		    output_paths.OutputPaths(projectname = gui.projectname,
		                             shots = self.imseq_list,
		                             shots_selected = gui.get_shots(selected_only=True),
		                             **GUI_OUTPUT_ARGS)

		if GUI_OUTPUT_ARGS['single_file']:
			gui.sequence_pathWidget.setText(gui.shot_paths.sequence_path)
			gui.gui.field_sequence_filename.setText(gui.shot_paths.sequence_filename)
		else:
			gui.sequence_pathWidget.setText('')
			gui.gui.field_sequence_filename.setText('')

		shots__ = self.imseq_list

		# PROJECT OVERRIDE
		for i, s in enumerate(self.imseq_list):
			path = gui.shot_paths.data[i]
			if '_full_path' not in path:
				# 2015-04-07 oh what the fuck
				path['_full_path'] = Path('{output_dir}/{output_name}'.format(**path).replace('//','/'))

			self.imseq_list[i].update(path)
			self.imseq_list[i]['movie_exists'] = path['_full_path'].exists()
			self.imseq_list[i]['entity_type'] = 'Shot' # delegates expect this
			self.imseq_list[0]['output_name'] = 'whatever, dude'
		# removed selectionChanged stuff

		already_dropped = [d['imseq_path'] for d in self.data]

		for imseq in self.imseq_list:
			if imseq.imseq_path not in already_dropped:
				self.data.append(imseq.__dict__.copy())
				#shotdata[-1]['name'] = shotdata[-1].pop('imseq_name')
				try:# todo: fix in htmlbox delegate
					self.data[-1]['seconds'] = int(s['cut_duration']/24)
				except:
					self.data[-1]['seconds'] = ''
		# removed selectRows and more


def get_movie_info(movie):
	import qshot.lib.video as video
	info = video.MediaInfo(movie)
	return '{width}x{height}, {frame_rate} fps, {codec_name}'.format(**info.__dict__)

def get_imseq_info(img):
	import qshot.lib.image as image
	try:
		info = image.identify(img, errors='return')
	except Exception as err:
		if "'ascii' codec" in str(err):
			return (u'<font color=red>ÆØÅ error</font>', {})
		else:
			return (u'<font color=red>Error: %s</font>'%str(err), {})

	if isinstance(info, basestring):
		return ('READ ERROR: '+info, {})

	return ('%(dimensions)s (%(aspect_str)s) %(filesize)s' % info, info)


if __name__=='__main__':
	app = QtGui.QApplication([])
	gui = MovieDrop()
	def prant(x):
		print 'SNABEL', x
	gui.snabel.connect(prant)
	gui.show()
	gui.scan([u'O:/AK 381 gb/AK Herman Final 183g/G/HH_Production/footage/q015.0/comp/q015.0_s007_elephant_image_sequence/q015.0_s007_elephant.25106.jpg',
	          r'C:\QVISTEN\solan2\footage\q002.0\shots\q002.0_s001.0'])
	gui.scan([u'N:/knutsen/footage/q003.0/shots/q003.0_s007.0/output_comp/v001/q003.0_s007.0_comp_v001.2901.jpeg'])
	app.exec_()