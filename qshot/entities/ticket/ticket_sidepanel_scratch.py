from qshot.entities.note.note_sidepanel_scratch import *

def reload_all(self, current_note_id=-1):
	LOG('')
	if self.config_page['page_type']=='Note':
		# reload Note rightPane grid and select same same row, after saving Reply
		import qshot.sql.model as m
		current_note = m.Note.find_one(m.Note.id==current_note_id,
		                               joinedload=['replies'])
		self.GRID.load([current_note.extract()])
		self.GRID.select_rows_by_id([current_note_id])
		return
	# just fetch all notes again
	# tightly copupled hackshit
	if current_note_id==-1: # no_value break
		current_selection = self.GRID.view2().getSelected()
		if current_selection:
			current_note_id = current_selection[0].sourcedata['id']
		else:
			current_note_id = None

	notes = api_note.find_notes_by_linked_entity(self.linked_entity['entity_type'],
	                                             self.linked_entity, replies=True)

	self.GRID.load(notes)#, filter_hack=True)
	self.GRID.select_rows_by_id([current_note_id])