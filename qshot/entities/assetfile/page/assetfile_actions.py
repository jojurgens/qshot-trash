import qshot.api.db as db
import qshot.api._base as api_base

def _project_gallery_add_remove(widget, entities, operation, uuid):	
	entities = entities or widget.selectedEntities()
	updates = [{'id': x['id'], 
	            'show_in_project_gallery': operation=='add'} for x in entities]

	db.batch_update('Assetfile', updates,  
	                ['project_gallery-%s'%operation, uuid, entities])

	if widget:
		widget.signal_command.emit('setDirtyPage', 
		                           {'page_type': 'Overview',
		                            'projectname': entities[0]['projectname']})

def add_to_project_gallery(widget, entities=None):
	_project_gallery_add_remove(widget, entities, 'add', '033jd922')

def remove_from_project_gallery(widget, entities=None):
	_project_gallery_add_remove(widget, entities, 'remove', '3209eu9ed')
	# todo: Don't leave behind orphans


def remove_entry(widget, entities=None):
	entities = entities or widget.selectedEntities()
	#debug('')
	#view = self.parent()
	ids = [x['id'] for x in entities]
	s = ('','s')[len(ids)>1]
	reply = QtGui.QMessageBox.question(view,
	                                   'Remove %i file%s' % (len(ids), s),
	                                   ('Do you want to remove the selected file%s from Qshot?\n'
	                                    'The original file%s will not be affected' % (s, s)),
	                                   QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
	                                   QtGui.QMessageBox.Yes)

	if reply==QtGui.QMessageBox.Yes:
		return
		#db.
		write.assetfile_remove_entries(self.selected)
##		print 'DIE MUTHAFUCKA'
##		entities = get_db_entities_from_selection(self)
##		for ent in entities:
##			ent.retired = True
##		ent.commit()
		self.signal__reload_data.emit()


def set_show_as_image_sequence(widget, entities=None):
	entities = entities or widget.selectedEntities()
	updates = [{'id': x['id'], 
	            'format': 'imseq'} for x in widget.selectedEntities()]
	db.batch_update('Assetfile', 
	                updates, 
	                {'group': 'gallery', 
	                 'name': 'Gallery Image Sequences', 
	                 'description': "{u} added {count} file{s} to {p} Project Gallery", 
	                 'uuid': 'qd039iqwiodhq', 
	                 'entities': entities})
	if widget:
		widget.signal__reload_data.emit()