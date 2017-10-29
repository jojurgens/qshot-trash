import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.api.db as db
import qshot.api._base as api_base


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



def _project_gallery_add_remove(widget, entities, operation, uuid):
	entities = entities or widget.selectedEntities()
	updates = [{'id': x['id'],
	            'show_in_project_gallery': operation=='add'} for x in entities]

	db.batch_update(qshot.constants.GALLERY, updates)
##	['project_gallery-%s'%operation, uuid, entities])

	if widget:
		widget.signal_command.emit('setDirtyPage',
		                           {'page_type': 'Overview',
		                            'projectname': entities[0]['projectname']})

def add_to_project_gallery(widget, entities=None, uuid=''):
	_project_gallery_add_remove(widget, entities, 'add', uuid or '033jd922-a')

def remove_from_project_gallery(widget, entities=None, uuid=''):
	# todo: Don't leave behind orphans if not asset/shot/seq gallery item
	_project_gallery_add_remove(widget, entities, 'remove', uuid or '033jd922-b')


def retire(widget, entities=None, uuid=''):
	entities = entities or widget.selectedEntities()
	s = ('','s')[len(entities)>1]
	reply = QtGui.QMessageBox.question(widget,
	                                   'Remove %i file%s' % (len(entities), s),
	                                   ('Do you want to remove the selected file%s from Qshot?\n'
	                                    'The original file%s will not be affected' % (s, s)),
	                                   QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
	                                   QtGui.QMessageBox.Yes)

	if reply==QtGui.QMessageBox.Yes:
		import qshot.api.retire
		for e in entities:
			qshot.api.retire.retire_assetfile(e)
		widget.signal__reload_data.emit()
		# save activity here


def set_show_as_image_sequence(widget, entities=None, uuid=''):
	entities = entities or widget.selectedEntities()
	updates = [{'id': x['id'],
	            'format': 'imseq'} for x in widget.selectedEntities()]
	db.batch_update(qshot.constants.GALLERY,  updates)
##	['gallery-show_as_imseq', uuid or 'sdskdjo9wwsdj', entities])
	if widget:
		widget.signal__reload_data.emit()