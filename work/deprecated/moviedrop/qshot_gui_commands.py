# Gallery
def export_quicktime(self, rows):
	LOG.info('export_quicktime')
	import qshot.apps.export_movie.gui as export_movie_gui
	cutlist = []
	for row in rows:
		data = row['sourcedata']
		if data['format'] not in ('movie','imseq'):
			continue
		path = Path(data['path_origin'])
		if not data['path_origin'] or not path.exists():
			path = Path(data['path'])
		#if data['format']path = path.splitnum('%', join=True)
		cut = data.copy()
		cut.update({
		    'image_sequence': path,
		    'projectname':  data['project']['code'],
		    'format':       ''})
		#if data.get('asset'):
		#	data['asset'] = data['asset'].extract() # FIX IN EXTRACT
		"""
				{
		    #'shot': {
##		    'audio':        shot.audio,
##		    'audio_offset_frames': shot.audio_offset,
##		    'edit_in':      shot.edit_in,
##		    'edit_out':     shot.edit_out,
##		    'cut_in':       shot.cut_in,
##		    'cut_out':      shot.cut_out,
##		    'duration':     shot.cut_duration,
		    #'thumbnail':    data['thumbnail'],#['thumbnail_path'],#['thumbnail_path'],
		    'image_sequence': path,
		    #'entity_type':  'Assetfile',
		    #'image_sequence_info': shot.data.image_sequence_info,
		    #'seqname':      shot.seqname,
		    'projectname':  data['project']['code'],
		    #'step':         V.step,
		    #'name':         data['code'],
		    #'status':       data['status'],
		    'format':       '',
		    # 'imseq_age': shot.image_sequence.modified_age,
		    #'movie': shot.movie,
		    #'movie_age': shot.movie.modified_age
		}
		"""
		cutlist.append(cut)
	#cache = Path('N rulletrappen/footage/.config/cutlist_test.pcw')
	#cache.write(cutlist, pickle=True)
	#cutlist = cache.read(pickle=True)

	ARGS = dict(#parent = self,
	            projectname=data['project']['code'],
	            #seqname='q019.0',
	            shots=cutlist,
	            #step='light',
	            #standalone=False,
	            #hide_widgets = ['groupBox_outputSeqShot', 'groupBox_sequenceOutput'],
	            junior = True,
	            individual_files = True,
	            output = 'parent',
	            allow_drop = False,
	            rv_outfps = 27,
	            project_root = data['project']['path_root'],
	            dark=True)

	self.export_gui = export_movie_gui.ExportMovieWindow(None, self.appx, **ARGS)
	self.export_gui.show()

# Shot

def batchExportMoviesWindow(parent, shots):
	if isinstance(parent, QtGui.QMenu):
		if selectedOnly:
			shots = parent.selectedEntities()
		else:
			shots = parent.entities

	import qshot.apps.export_shots_to_mov.export_shots_to_mov_gui as gui
	window = gui.Window(parent, shots=shots)
	#parent._EXPORT_MOVIES_GUI.show()
	window.show()
	return window


def batchExportMoviesWindow2(parent, shots):
	import qshot.apps.export_shots_to_mov.export_shots_to_mov_gui as gui
	parent._EXPORT_MOVIES_GUI = gui.Window(parent, shots=shots)
	parent._EXPORT_MOVIES_GUI.show()


# now, THIS is the newest
def showExportMovieWindow2016(page, what):
	shots = page.ENTITY_LIST2 if what == 'export_all_mov' \
	    else page.selectedEntities()

	import qshot.apps.export_shots_to_mov.export_shots_to_mov_gui as gui
	window = gui.Window(page.widget, shots=shots)
	window.show()
	page._pageWindows.setdefault('ExportMovieWindow', [])
	# use weakref here
	page._pageWindows['ExportMovieWindow'].append(window)
	return window

def exportMovieWindow(shots, widget):
	"""Launch the ExportMov window with given list of shots. If ``widget`` is given,
	show error messages in gui instead of raising exceptions"""
	def onError(text):
		if widget:
			widget.show_error.emit('Error', text)
		else:
			raise Exception(text)

	from copy import deepcopy
	import qshot.apps.export_movie.gui as export_movie_gui
	cutlist = []
	missing = []
	for shot in shots:
		if shot['version_latest']=='deferred load':
			onError('Please wait until Qshot has loaded the '
			        'list of latest versions from the database')
			return
		if not shot['version_latest']:
			missing.append(shot['code'])
			continue

		version = shot['version_latest']['name']
		if '.' in version:# early knutsen bug - .%06d in version name
			version = version.split('.')[0]
		if not version:
			version = 'v000'
		cut = {
		    'audio':        shot['audio'],
		    'audio_offset_frames': shot['audio_offset'],
		    'edit_in':      shot['edit_in'],
		    'edit_out':     shot['edit_out'],
		    'cut_in':       shot['cut_in'],
		    'cut_out':      shot['cut_out'],
		    'cut_order':    shot['cut_order'],
		    'duration':     shot['cut_duration'],
		    'thumbnail':    shot['thumbnail'],
		    'image_sequence': shot['version_latest']['path_proxy'],
		    'seqname':      shot['seqname'],
		    'projectname':  shot['project']['code'],
		    'step':         shot['version_latest']['step'],
		    'name':         shot['code'],
		    'code':         shot['code'],
		    'version':      version,
		    'version_data': shot['version_latest']
		}
		# hack for carl 2015-03-09:
		if cut['projectname']=='solan2' and cut['step'] == 'animatic':
			cut['audio_offset_frames'] = [0,10][cut['cut_order'] > 10]
		cutlist.append(cut)

	if len(missing)==len(shots):
		onError(("The Quicktime Exporter uses the versions that are shown.\n"
		         "in the 'Latest Version' column. Nothing appears to be\n"
		         'loaded there.  Try selecting a different pipeline step.'))
		return

	if widget and missing:
		ask = QtGui.QMessageBox.question(widget, 'Warning',
		                                 ('Could not find any footage for %i of %i shots. Do you want to continue?'
		                                  % (len(missing), len(shots))),
		                                 QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                                 QtGui.QMessageBox.No)
		if ask == QtGui.QMessageBox.No:
			return

	cutlist = deepcopy(cutlist)
	ARGS = dict(projectname=shot['project']['code'],
	            shots = cutlist,
	            standalone = False,
	            output = 'default',
	            allow_drop = False,
	            rv_outfps = 24,
	            project_root = shot['project']['path_root'],
	            dark=True)
	gui = export_movie_gui.ExportMovieWindow(**ARGS)
	gui.show()
	return gui


