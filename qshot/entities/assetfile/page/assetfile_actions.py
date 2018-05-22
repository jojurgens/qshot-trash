from qshot import Path
from qshot.qt import QtGui, Qt, QtCore
import qshot.projectpaths.fix_paths as fix_paths

def export_quicktime(self, rows):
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
	            MEGA = self.APP,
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

	self.export_gui = export_movie_gui.ExportMovieWindow(**ARGS)
	self.export_gui.show()

def _validate_amount(entities, widget):
	if len(entities)>10 and widget:
		msg = 'Are you sure you want to open %i files/folders?' % (len(entities))
		ask = QtGui.QMessageBox.question(widget, 'Hang on, just a sec...', msg,
		                                 QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                                 QtGui.QMessageBox.No)
		if ask == QtGui.QMessageBox.No:
			return False
	return True

def open_sourcefile(entities, parentdir=False, widget=None):
	#debug('')
	if len(self.selected)>10:
		message = 'Are you sure you want to open %i %s?'\
		    % (len(self.selected), ('files','folders')[parentdir])
		ask = QtGui.QMessageBox.question(self, 'Seriously?', message,
		                                 QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                                 QtGui.QMessageBox.No)
		if ask == QtGui.QMessageBox.No:
			return

	missing_warning = []
	open_files = []
	open_folders = []
	totally_missing = []
	totally_missing_opening_parent = []
	for row in self.selected:
		if not row.sourcedata['path_origin']:
			# only have original file; no cache
			path = Path(row.sourcedata['path'])

			if path != '.' and path.exists():
				open_files.append(path)
			else:
				if path.parent.exists():
					open_folders.append(path.parent)
					totally_missing_opening_parent.append(path)
				else:
					totally_missing.append(path)
		else:
			# try to use original file, else cache
			path = Path(row.sourcedata['path_origin'])
			path = fix_paths.join_projectdir(row.sourcedata['project'], path)

			if path.exists():
				open_files.append(path)
			else:
				if parentdir and path.parent.exists():
					open_folders.append(path.parent)
					totally_missing_opening_parent.append(path)
				elif parentdir and not path.parent.exists():
					open_folders.append(path.parent)
					missing_warning.append(path.parent)
				else:
					missing_warning.append(path)
					path = Path(row.sourcedata['path']) # fail on R:/
					open_files.append(path)

	missing_message = ''
	if totally_missing:
		totally_missing = ', '.join(totally_missing)
		missing_message = totally_missing+" could not be found.\n"

	if totally_missing_opening_parent:
		totally_missing_opening_parent = ', '.join(totally_missing_opening_parent)
		missing_message = totally_missing_opening_parent+" could not be found; opening parent folder.\n"

	if missing_warning:
		missing_message += ', '.join(missing_warning)
		missing_message += '\ncould not be found - opening Qshot\'s cached version'

	if missing_message:
		self.show_error.emit('Missing files', missing_message)
	for f in open_files:
		if not f.exists():
			f

	for f in open_files:
		if f=='.':
			continue
		if parentdir:
			f.selectfile()
		else:
			f.startfile()
	for f in open_folders:
		f.startfile()
