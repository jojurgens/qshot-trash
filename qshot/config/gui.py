import os
_USERNAME = os.getenv('USERNAME', os.getenv('USER', '')).lower()

menu_export = ('Project', 'User', 'Asset', 'Shot', 'Sequence',
                   'Note', 'Task', 'Version')

menu_retire = ['Asset', 'Shot', 'Version', 'Task','Take']
if _USERNAME in ('jo', 'carl', 'arnfinn', 'martin.a', 'sylvia'):
	menu_retire.append('Sequence')

menu_push_priority = ('Shot', 'Asset')
menu_push_production_order = ('Sequence',)
menu_toplevel_selection_actions = False

def	menu_rv_playcommands(entity):
	""" Show Play commands in contextmenus"""
	##return (entity['entity_type'] in ('Shot', 'Version')\
	##        or (entity['entity_type'] == 'Task' \
	##            and entity['link_type']=='Shot'))
	return False

def menu_selection(entity_type):
	return False
	##return page_type not in ('Note','User','Sequence', qshot.constants.GALLERY, 'Movie', 'Candidate')