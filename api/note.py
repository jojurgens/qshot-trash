# -*- coding: utf-8-*-

import qshot.sql.model as m
import qshot.api._base as base
Note = m.Note

_logger = base.register_logger(base.get_logname(__file__))
DEBUG = _logger.debug
CRITICAL = _logger.critical


def create(
        subject        = '',
        content        = '',
    	author         = '',
        #written_by     = '',
        status         = '',
        closed         = False,
        type           = '',
        step            = '',
        project        = None,
        assets         = None,
        shots          = None,
        tasks          = None,

        auto_create_tasks = False, # project, shot, asset, task
        magic = True,
        commit = True):
	CRITICAL('create NOTE')
	if assets and shots:
		raise Exception(u'cannot link to åssets and shøts at the same time')

	# todo: if step AND tasks: check match
	args = locals().copy()

	if not subject and not content:
		raise ValueError('Subject and content fields are empty')

	import qshot.lib.helpers as h
	code = subject and h.str_safe(subject) or h.str_safe(body)
	code = code[:255]
	DEBUG("set code: '%s'"%code)

	NOTE = m.Note(code=code)

	links = []
	# get database records for passed entities (may be list of ints or dicts)
	assets = base.resolve_entities('Asset', assets, project)
	shots  = base.resolve_entities('Shot',  shots, project)
	tasks  = base.resolve_entities('Task',  tasks, project)
	project = base.resolve_entity('Project', project)

	for name, things in [('asset',assets), ('shot',shots),('tasks',tasks)]:
		if len(things)>1:
			raise NotImplementedError(
			    'Notes can be linked to one %s only for the time being'%name)

	if not assets and not shots:
		# try to figure ot shot or asset based on what the task is linked to
		if len(tasks)==1:
			linked = tasks[0].get_linked()
			if linked and linked.__tablename__=='Shot':
				shots = [linked]
			elif linked and linked.__tablename__=='Asset':
				assets = [linked]
			else:
				raise ValueError('Unable to resolve linked entity')

	if assets:
		linked = NOTE.assets = assets
		NOTE.linked_entity_type = 'Asset'
		NOTE.link_code = ','.join([x.code for x in assets])
	elif shots:
		linked = NOTE.shots = shots
		NOTE.linked_entity_type = 'Shot'
	else:
		raise ValueError(u'Note must be linked to an asset or a shot')

	NOTE.link_code = ','.join([x.code for x in linked])

	# SET PROJECT
	if not project and magic:
		if len(linked) != 1:
			raise ValueError(('Can only auto set project when Note is linked '
			                  'to a single entity'))
		project = linked[0].project
	elif project != [0].project:
		raise Exception('project mismatch')
	NOTE.project = project

	# if tasks arent passed BUT step is, auto link to corresponding task
	# lots of issues here once we start suipporting multople tasks per step
	if not tasks and step:
		NOTE.set_task_step(step, auto_create_tasks)
	elif tasks:
		NOTE.link_tasks_to_note(tasks)
		if all([t.step==tasks[0].step for t in tasks]):
			NOTE.step = tasks[0].step

	if isinstance(author, m.User):
		NOTE.author = author.shortname # temphack

	for k,v in args.items():
		if v:
			if not hasattr(NOTE, k):
				continue
			if getattr(NOTE, k) is not None:
				continue
			setattr(NOTE, k, v)

	if commit:
		NOTE.commit()

	return NOTE


def set_step(note, step, commit=True):
	note = base.resolve('Note', note)
	if not isinstance(step, basestring):
		step = step['code']

	note.set_task_step(step)
	if commit:
		note.commit()
	return note


import qshot.sql.helpers as sqh
import qshot.sql.events as events
import qshot.sql.config as config
from qshot.lib.helpers import assert_raises

def _test_create():
	events.NO_EVENTS = True
	m.set_sqlite_session('sqlite', in_memory=config.UNITTEST_IN_MEMORY)

	project = m.Project('prj')
	ass = m.Asset('ass', project=project)
	task = m.Task('anim', asset=ass, project=project)

	# api.note.create

	note1 = create(subject='laidi dai', assets=ass)

	assert_raises('ValueError', create, subject='laidi dai',
	              error_message='Note must be linked to an asset or a shot')

	assert note1.code == 'laidi_dai', "note1.code"
	assert note1.tasks == [], "note1.tasks"
	assert ass.notes == [note1]

	note2 = create(subject=u'svikk plaink æ ø å', tasks=task)

	assert note2.assets == [ass], 'note2.assets == [ass]'
	assert note2.linked_entity_type == 'Asset', "note2.linked_entity_type == 'Asset'"
	assert note2.link_code == 'ass', "note2.link_code"
	assert note2.code == 'svikk_plaink_e_o_a', "note2.code"
	assert note2.tasks == [task], "note2.tasks"
	assert ass.notes == [note1, note2]

	assert note1.assets             == note2.assets             == [ass],   'note.assets == [ass]'
	assert note1.linked_entity_type == note1.linked_entity_type == 'Asset', "note.linked_entity_type == 'Asset'"
	assert note1.link_code          == note2.link_code          == 'ass',   "note.link_code == 'ass'"
	assert note1.project            == note2.project            == project, "note.project == project"



if __name__=='__main__':
	_test_create()