from qshot.entities.note.note_sidepanel_scratch import *

def reload_all(self, current_note_id=-1):
	LOG('')
	if self.config_page['page_type']=='Note':
		# reload Note SidePanel grid and select same same row, after saving Reply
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

	#note_ids = [n['id'] for n in self.GRID.ENTITY_LIST2]
	#linked_type, linked_id = None, None
	#if self.linked_entity['entity_type'] in ('Task','Asset');:
##	if self.config_page['page_type']=='Note':
##		self.signal_note_closed.emit()
##		return
	notes = find_notes_by_linked_entity(self.linked_entity['entity_type'],
	                                    self.linked_entity['id'])
	#Note.find(Note.task_id2==self.linked_entity['id'])
	#else:
	#	raise ValueError('unsupported entity type: '+self.linked_entity['entity_type'])
	notes = [n.extract() for n in notes]

	self.GRID.load(notes)#, filter_hack=True)
	self.GRID.select_rows_by_id([current_note_id])