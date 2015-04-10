from qshot.qt import QtGui, QtCore, Qt
from qshot.apps.moviedrop.gui import ExportMovieWindow
import qshot.qt.darkscheme as darkscheme
import qshot.apps.export_movie.output_paths as output_paths
from qshot import Path

RELOAD = True
class MovieDrop(QtCore.QObject):
	snabel = QtCore.Signal(str)

	def __init__(self, parent=None):
		super(MovieDrop, self).__init__(parent)
		self.gui = ExportMovieWindow(parent)
		self.gui.DADDY_HACK = self
		self.dropDaddy = DropDaddy(self, self._onFoundImseq)

		darkscheme.applyScheme(self.gui)
		self.gui.signal_receivedDrop.connect(lambda files: self.handleDrop(files))
		self.gui.signal_refresh.connect(self.refresh)
		self.gui.signal_command.connect(self.commandDelegator)

	def _onFoundImseq(self, imq):
		print imq

	def show(self):
		self.snabel.emit('anal')
		self.gui.show()

	def refresh(self):
		dropped = self.dropDaddy.dropped[:]
		self.dropDaddy.clear()
		self.handleDrop(dropped)

	def handleDrop(self, files):
		print '\nhandleDrop', files
		gui = self.gui

		filetypes = []
		if gui.getValue('scan_proxy'):
			filetypes = ['jpg','jpeg','png']
		elif gui.getValue('scan_fullres'):
			filetypes = ['exr','dpx']

		GUI_ARGS = gui.get_args()
		self.dropDaddy.scan(files, filetypes,
		                    movies = gui.getValue('scan_movies'),
		                    use_proxy = gui.getValue('use_proxy'),
		                    find_proxy = gui.getValue('scan_all'),
		                    minimum_length = gui.getValue('minimum_length'))

		self.updateGrid(self.dropDaddy.data)
		gui.setCursor(Qt.ArrowCursor)

	def commandDelegator(self, what, args):
		if what=='startfile':
			self.startfile(**args)
		if what=='play':
			self.play(**args)


	def updateGrid(self, data):
		self.gui.CONTROLLER.updateView(self.dropDaddy.data)

	def clear(self):
		self.dropDaddy.clear()

	def startfile(self, what, data):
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



class DropDaddy(object):
	def __init__(self, parent, callback):
		self.parent = parent
		self.callback = callback
		self.imseq_parser = None
		self.imseq_dict = {}
		self.imseq_list = parent.gui.shots
		self.data = []
		self.dropped = []

	def clear(self):
		self.imseq_dict.clear()
		del(self.imseq_list[:])
		del(self.data[:])
		del(self.dropped[:])

	def scan(self, files, filetypes, movies=False,
	         use_proxy=True, find_proxy=True,
	         minimum_length=2, **kwargs):
		self.dropped.extend(files)
		self.dropped = sorted(set(self.dropped))
		import qshot.apps.export_movie.imseq as imseq
		if RELOAD: reload(imseq)

		#if gui.getValue('scan_movies'):
		#	filetypes.extend(['mov','mp4', 'm4v', 'avi', 'mpg', 'mpeg'])

		self.imseq_parser = imseq.GetImSeqs(
		    files, filetypes=filetypes, movies=movies, use_proxy=use_proxy,
		    find_proxy=find_proxy, minimum_length=minimum_length)

		for imseq in self.imseq_parser.scan():
			self.handleDroppedImseq(imseq)


	def handleDroppedImseq(self, imseq, **kwargs):
		gui = self.parent.gui
# dropping movie disabled
##		if isinstance(imseq, basestring): # does that happen?
##			# probably movie
##			if imseq in self.imseq_dict:
##				print 'Already loaded:', imseq.imseq_path
##				return
##
##			imseq_data = {'imseq_path': imseq,
##			              'name': Path(imseq).stem,
##			              'movie': True}
##			for k in ('_files', 'cut_duration', 'cut_in', 'image_info', 'thumbnail'):
##				imseq_data[k] = None
##
##			try:
##				info = get_movie_info(imseq)
##			except:
##				info = 'error'
##
##			imseq_data['image_info'] = info
##			imseq_data['info'] = info
##
##			self.imseq_dict[imseq] = imseq_data
##			self.imseq_list[imseq] = imseq_data
		if 1:
			if imseq.imseq_path in self.imseq_dict:
				#prinxt 'Already loaded:',imseq.imseq_path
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
		#gui.model().layoutChanged.emit()

	def getData_updateView_WTF(self):
		gui = self.parent.gui
		#gui.__debug('')
		if not self.imseq_list:
			return
		GUI_OUTPUT_ARGS = gui.get_args()

		if RELOAD: reload(output_paths)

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

##		gui.on_selectionChanged()
##
##		if not self.imseq_list:
##			gui.view().clear()
##		else:
##			slectedRows = [x.sourcedata['image_sequence']\
##		                   for x in gui.view().getSelected()\
##		                   if not x.item.isGroupingRow]
		#self.data = []
		already_dropped = [d['imseq_path'] for d in self.data]

		for imseq in self.imseq_list:
			if imseq.imseq_path not in already_dropped:
				self.data.append(imseq.__dict__.copy())
				#shotdata[-1]['name'] = shotdata[-1].pop('imseq_name')
				try:# todo: fix in htmlbox delegate
					self.data[-1]['seconds'] = int(s['cut_duration']/24)
				except:
					self.data[-1]['seconds'] = ''
		self

##		gui.CONTROLLER.updateView(shotdata)

##			def select_rows_by_id(ids):
##				indexes = []
##				view = gui.CONTROLLER.viewManager.currentView
##				for index in view.getRows(indexes=True):
##					item = index.internalPointer()
##					if item.isGroupingRow:
##						continue
##					image_sequence = item.get('image_sequence')['value']
##					if image_sequence in ids:
##						indexes.append(index)
##				view.selectRows(indexes)
##
##			if slectedRows:
##				select_rows_by_id(slectedRows)

			# restore selection
			# todo: move this to qgrid.controller

		# ugly temp hacking

##		# cheap hack to ensure that boxView refreshes
##		if gui.CONTROLLER.viewManager.currentViewType in ('kuk_boxView', 'boxView', 'all'):
##			gui.CONTROLLER.boxView.hide()
##			gui.CONTROLLER.boxView.show()
##
##		QtGui.QApplication.processEvents()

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
			return (u'<font color=red>∆ÿ≈ error</font>', {})
		else:
			return (u'<font color=red>Error: %s</font>'%str(err), {})

	if isinstance(info, basestring):
		return ('READ ERROR: '+info, {})

	return ('%(dimensions)s (%(aspect_str)s) %(filesize)s' % info, info)



##			def select_rows_by_id(ids):
##				indexes = []
##				view = gui.CONTROLLER.viewManager.currentView
##				for index in view.getRows(indexes=True):
##					item = index.internalPointer()
##					if item.isGroupingRow:
##						continue
##					image_sequence = item.get('image_sequence')['value']
##					if image_sequence in ids:
##						indexes.append(index)
##				view.selectRows(indexes)
##
##			if slectedRows:
##				select_rows_by_id(slectedRows)


##	def _fix_name_clashes(self, x):
##		# todo: output_paths.output_name doesnt work properly - N:\solan\asset\element
##		return
##		output_names = {}
##		for s in self.shots:
##			output_names.setdefault(s['output_name'], [])
##			output_names[s['output_name']].append(s)
##			if 'imseq_path' not in s:
##				s['imseq_path'] = s['image_sequence'] # hack blaaahhrggh
##
##		for name, movies in output_names.items():
##			if len(movies) > 1:
##				for i, mov in enumerate(sorted(movies, key=lambda x: x['imseq_path'])):
##					parentdir = Path(mov['imseq_path']).parent.name
##					mov['output_name'] = output_paths.output_name('', '%s - %s' % (parentdir,  mov['output_name']))
##
##		output_names = {}
##		for s in self.shots:
##			output_names.setdefault(s['output_name'], [])
##			output_names[s['output_name']].append(s)
##		for name, movies in output_names.items():
##			if len(movies) > 1:
##				for i, mov in enumerate(sorted(movies, key=lambda x: x['imseq_path'])):
##					name, ext = os.path.splitext(mov['output_name'])
##					mov['output_name'] = '%s(%i)%s' % (name, i+1, ext)
if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = MovieDrop()
	def prant(x):
		x
	widget.snabel.connect(prant)
	widget.show()
	widget.handleDrop([u'O:/AK 381 gb/AK Herman Final 183g/G/HH_Production/footage/q015.0/comp/q015.0_s007_elephant_image_sequence/q015.0_s007_elephant.25106.jpg'])
	widget.handleDrop([u'N:/knutsen/footage/q003.0/shots/q003.0_s007.0/output_comp/v001/q003.0_s007.0_comp_v001.2901.jpeg'])
	app.exec_()