import qshot
from qshot.api._base import resolve
import qshot.entities.note.create_task_status_notes_scratch as cr_scratch


def show_taskstatus_notes_dialog(parent, entity_type, step, entities, values):
	if entity_type=='Task':
		entity_type = entities[0]['link_type']
		entities = resolve('Shot', [x['shot_id'] for x in entities if x['shot_id']])
	if entity_type in ('Shot', 'Asset')\
	   and values.get('status') in ('rej','tchk','tfix'):
		#entities = resolve(entity_type, entities, joinedload=)
		for ent in entities:
			dialog = cr_scratch.CreateTaskStatusNoteDialog(parent, step, ent)
			dialog.create_taskstatus_note.connect(lambda *x: create_taskstatus_note(*x))
			dialog.exec_()
		return True
	return False


def create_taskstatus_note(linked_entity, step, subject, content, notetype):
	if not content:
		return
	if qshot.USERNAME.lower() == 'unit':
		user = None
	else:
		try:
			user = qshot.LoggedInUser.user.id
			user = resolve('User', user)
		except Exception as err:
			print 'USERNAME ERROR:',repr(err)
			user = None
	enttyp = linked_entity['entity_type']
	entity, tasks, versions = resolve_entity(enttyp, linked_entity, step)
	import qshot.api.note as api_note
	note = api_note.create(subject = subject.strip(),
	                       content = content.strip(),
	                       author = user,
	                       type = notetype,
	                       step = step,
	                       shots = linked_entity if enttyp=='Shot' else None,
	                       assets = linked_entity if enttyp=='Asset' else None,
	                       tasks = tasks,
	                       project = entity.project,
	                       commit = True)
	if versions:
		note.versions = versions
	return True

def resolve_entity(entity_type, entity, step):
	try:
		versions = resolve('Version', entity['version_latest'])
		if versions[0].step == step:
			versions = [versions]
		else:
			versions = []
	except:
		versions = []
	entity = resolve(entity_type, entity)
	tasks = [t for t in entity.tasks if t.step==step]
	return entity, tasks, versions
