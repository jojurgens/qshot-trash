from entity_core_shotgun import ShotgunEntity

def get_notes(slef, fields=None, closed=False):
	if not fields:
		fields = ('note_links', 'user', 'content', 'body', 'sg_status_list',
	              'adressings_to', 'tasks')
	ids = [['note_links','is',e.ID] for e in slef]
	result = ShotgunEntity._shotgun_find('Note', ids, fields, filter_operator='any') # separate base class!

	entitylist = slef._get_entitylist_object('Note', result, filter)

	entitylist.owner = (slef, 'open_notes')
	entitylist.filters = ids
	slef._links_open_notes = entitylist
	return entitylist



def get_assets(slef, fields=None):
	pass

def get_tasks(slef, fields=None): # todo: auto insert entity
	# todo: suppprt Query
	from qshot.programs.shotgun_model import Task
	ids = [['entity.%s.id'%slef.type,'is', e._id] for e in slef]
	return Task.find(ids, fields, filter_operator='any')


def get_shots(slef, fields=None):
	pass

if __name__=='__main__':
		query = Query(['step.Step.code', 'in', ('Cleanup','FX','Comp')],
		              ['entity.Shot.id', 'in', (7574, 7575, 7576)])
		self.sg_tasks = query.find('Task', ['entity', 'task_assignees', 'step',
		                                    'start_date', 'due_date', 'sg_status_list'])

