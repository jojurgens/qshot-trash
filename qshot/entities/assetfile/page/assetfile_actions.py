from qshot.qt import QtGui, QtCore, Qt
import qshot.api.db as db
import qshot.api._base as api_base

def _project_gallery_add_remove(widget, entities, operation, uuid):
	entities = entities or widget.selectedEntities()
	updates = [{'id': x['id'],
	            'show_in_project_gallery': operation=='add'} for x in entities]

	db.batch_update('Assetfile', updates)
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
	db.batch_update('Assetfile',  updates)
##	['gallery-show_as_imseq', uuid or 'sdskdjo9wwsdj', entities])
	if widget:
		widget.signal__reload_data.emit()