import time
from qshot import Path
from qshot.qt import QtGui, Qt, QtCore
import qshot.api._base as api
import qshot.api._base as api_base
import qshot.sql.model as m
import qshot.projectpaths.fix_paths as fix_paths

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
LOG = register_logger(_LOGNAME)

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
	LOG.info('open_sourcefile')
	if not _validate_amount(entities, widget):
		return

	missing_warning = []
	open_files = []
	open_folders = []
	totally_missing = []
	file_missing_open_parentdir = []
	for ent in entities:
		if not ent['path_origin']:
			# We only have original file; no cache
			path = Path(ent['path'])

			if path != '.' and path.exists():
				open_files.append(path)
			else:
				if path.parent.exists():
					open_folders.append(path.parent)
					file_missing_open_parentdir.append(path)
				else:
					totally_missing.append(path)
		else:
			# try to use original file, else cache
			sourcepath = Path(ent['path_origin'])
			sourcepath = fix_paths.join_projectdir(ent['project'], sourcepath)
			cachepath = Path(ent['path'])

			if sourcepath.exists():
				open_files.append(sourcepath)
			else:
				if parentdir and sourcepath.parent.exists():
					open_folders.append(sourcepath.parent)
					file_missing_open_parentdir.append(sourcepath)
				elif parentdir and not sourcepath.parent.exists():
					open_folders.append(cachepath.parent)
					missing_warning.append(sourcepath.parent)
				else:
					missing_warning.append(sourcepath)
					#sourcepath = Path(ent['sourcepath']) # fail on R:/
					open_files.append(cachepath)

	missing_messages = []
	if totally_missing:
		text = ('File{0}/folder{0} could not be found:\n'
		          .format('s' if len(totally_missing)>1 else ''))
		missing_messages.append(text + ', '.join(totally_missing))

	if file_missing_open_parentdir:
		file_missing_open_parentdir = sorted(set(file_missing_open_parentdir))
		s = 's' if len(file_missing_open_parentdir)>1 else ''
		text = 'File%s could not be found:' % s
		operation = 'Opening parent folder%s' % s
		missing_messages.append('%s\n%s\n%s'
		            % (text, '\n'.join(file_missing_open_parentdir), operation))

	if missing_warning:
		missing_warning = sorted(list(missing_warning))
		s = 's' if len(missing_warning)>1 else ''
		if parentdir:
			text = 'Original folder%s could not be found:' % s
		else:
			text = 'Original file%s could not be found:' % s
		operation = 'Opening Qshots\'s cached version%s' % s
		missing_messages.append('%s\n%s\n%s'
		            % (text, '\n'.join(missing_warning), operation))

	if missing_messages:
		if widget:
			QtGui.QMessageBox.warning(widget, 'Missing files',
			                          '\n\n'.join(missing_messages),
			                          QtGui.QMessageBox.Ok)
		else:
			raise OSError('Some files could not be found')

	for f in open_files:
		if f=='.':
			continue
		if parentdir:
			f.selectfile()
		else:
			f.startfile()
	for f in open_folders:
		f.startfile()

def open_cachedir(entities, widget=None):
	LOG.info('open_cachedir')
	if not _validate_amount(entities, widget):
		return
	for ent in entities:
		path = Path(ent['path']).parent
		path.startfile()

def set_value(entities, columnName, value):
	LOG.info('set_value %s %s' % (columnName, value))
	ids = [ent['id'] for ent in entities]
	entities = m.Assetfile.find(m.Assetfile.id.in_(ids))

	##updates = [{'id': x['id'],
	##            'format': 'imseq'} for x in widget.selectedEntities()]
	##db.batch_update(qshot.constants.GALLERY,  updates)

	if entities:
		for ent in entities:
			ent[columnName] = value
		ent.commit()

		entities = [x.extract() for x in entities] # not here
		return entities

def retire(entities, widget=None):
	LOG.info('remove_items')
	ids = [ent['id'] for ent in entities]
	sss = ('','s')[len(ids)>1]
	if widget:
		reply = QtGui.QMessageBox.question(widget,
	                            'Remove %i file%s' % (len(ids), sss),
		                        ('Do you want to remove the selected file%s from Qshot?\n'
	                             'The original file%s will not be affected' % (sss, sss)),
		                        QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                        QtGui.QMessageBox.Yes)

		if reply==QtGui.QMessageBox.No:
			return False

	records = api.resolve('Assetfile', entities)
	for rec in records:
		if rec.show_in_project_gallery:
			rec.show_in_project_gallery = False
			if rec.link_type=='Project':
				rec.retired = True
		else:
			rec.retired = True
	rec.commit()
	return True

# -----------------------------------------------------------------------------
# 3.0 methods
def __project_gallery_add_remove(widget, entities, operation, uuid): # 3.0
	entities = entities or widget.selectedEntities()
	updates = [{'id': x['id'],
	            'show_in_project_gallery': operation=='add'} for x in entities]

	db.batch_update(qshot.constants.GALLERY, updates)
##	['project_gallery-%s'%operation, uuid, entities])

	if widget:
		widget.signal_command.emit('setDirtyPage',
		                           {'page_type': 'Overview',
		                            'projectname': entities[0]['projectname']})

from qshot import Path, ROOT

def edit_in_photoshop(entity, widget=None):
	path = Path(entity['path'])
	if not path.exists():
		raise Exception('file not exists')
	copydir = Path(path.parent, 'photoshop').append_date(now=True)
	path = path.copy_to(copydir)

	import win32com.client
	psApp = win32com.client.Dispatch("Photoshop.Application")
	psApp.Open(str(path))
	doc = psApp.Application.ActiveDocument

	source = str(entity['id']) #database id of gallery item
	doc.Info.Source = str(entity['id'])

	#title = 'q001.0_s001.0'
	#doc.Info.Title = title

	#category = 'feature'
	#doc.Info.Category = category

	doc.Info.JobName = ROOT+'/apps/ps_edit/cmd.py'
	doc.Info.JobName = ROOT+'/apps/ps_edit/cmd.py'