# -*- coding: utf-8-*-
import qshot.config as CONFIG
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
        data           = None,
        status         = '',
        closed         = False,
        type           = '',
        step            = '',
        project        = None,
        assets         = None,
        shots          = None,
        tasks          = None,
        ticket         = False,

        auto_create_tasks = False, # project, shot, asset, task
        commit = True):
	'''Creates a Note.

	:param str subject: Required.
	:param str content:
	:param str author:
	:param mixed data: Forgot what this is
	:param str status: Not implemented in gui. Should be restricted to list of status values
	:param bool closed:
	:param str step:
	:param str type: Required. *todo, sticky, comment* or *ticket*
	:param mixed project: Required if ``type`` isn't ticket. If not specified,
			               this will be taken from the passed shot, asset or task.
	:param mixed shot:
	:param mixed asset:
	:param mixed tasks: Only one task currently supported.
	:param bool ticket: True if Note is a ticket (none-entity Note).

	:param bool auto_create_tasks: Create task of given step on given entity
	                               if it doesn't already exist. Default ``False``.
	:param bool commit: Commit the new Note to the database right away.

	Notes *must* be linked to an entity (currently Shot, Asset or Task) *and* a project
	unless they're Ticket notes.

	Linked entities (project, shot or asset, tasks) may be passed as SqlAlchemy
	instance, hash dict, code or database id.

	'''

	CRITICAL('create NOTE')
	if assets and shots:
		raise Exception(u'cannot link to åssets and shøts at the same time')

	# todo: if step AND tasks: check match
	args = locals().copy()

	if not subject and not content:
		raise ValueError('Subject and content fields are empty')

	import qshot.lib.helpers as h
	code = subject and h.str_safe(subject) or h.str_safe(content)
	code = code[:255]
	DEBUG("set code: '%s'"%code)


	links = []
	# get database records for passed entities (may be list of ints or dicts)
	assets = base.resolve_entities('Asset', assets, project)
	shots  = base.resolve_entities('Shot',  shots, project)
	tasks  = base.resolve_entities('Task',  tasks, project)
	project = base.resolve_entity('Project', project)

	#if type=='sticky':
	#	check_sticky_count(assets, shots, tasks)

	for name, things in [('asset',assets), ('shot',shots),('tasks',tasks)]:
		if len(things)>1:
			raise NotImplementedError(
			    'Notes can be linked to one %s only for the time being'%name)

	if not assets and not shots:
		# try to figure ot shot or asset based on what the task is linked to
		if len(tasks)==1:
			linked = tasks[0].get_linked()
			if linked and linked.entity_type=='Shot':
				shots = [linked]
			elif linked and linked.entity_type=='Asset':
				assets = [linked]
			else:
				raise ValueError('Unable to resolve linked entity')

	if not any([ticket, assets, shots, tasks]):
		if CONFIG.IS_DEV:
			raise ValueError(u'Note must be linked to an entity')
		else:
			print ValueError(u'Note must be linked to an entity')
##	if assets:
##		linked = NOTE.assets = assets
##		NOTE.linked_entity_type = 'Asset'
##		NOTE.link_code = ','.join([x.code for x in assets])
##	elif shots:
##		linked = NOTE.shots = shots
##		NOTE.linked_entity_type = 'Shot'


	NOTE = m.Note(code=code)

	if not ticket:
		if assets:
			linked = NOTE.assets = assets
			NOTE.linked_entity_type = 'Asset'
			NOTE.link_code = ','.join([x.code for x in assets])
		elif shots:
			linked = NOTE.shots = shots
			NOTE.linked_entity_type = 'Shot'
		else:
			raise ValueError(u'Note must be linked to an asset or a shot')

	if not ticket:
		NOTE.link_code = ','.join([x.code for x in linked])

		# SET PROJECT
		if not project:
			if len(linked) != 1:
				raise ValueError(('Can only auto set project when Note is linked '
					              'to a single entity'))
			project = linked[0].project
		elif project != linked[0].project:
			raise Exception('project mismatch')
		NOTE.project = project


		# if tasks arent passed BUT step is, auto link to corresponding task
		# lots of issues here once we start suipporting multople tasks per step
		if not tasks and step:
			NOTE.set_task_step(step, auto_create_tasks)
		elif tasks:
			if tasks[0]['projectname']=='solan': # oh but what the feck
				NOTE.tasks = tasks
				NOTE.step = step
			else:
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

	NOTE.add_to_session()
	if commit:
		NOTE.commit()

	return NOTE

def check_sticky_count(assets, shots, tasks, error_callback=None):
	if tasks:
		tasks = tasks[0].get_siblings()
	if tasks:
		entity_notes = tasks[0].notes
		if any([n.type=='sticky' for n in entity_notes]):
			raise Exception('Each task may only have a single sticky note')
	elif assets:
		entity_notes = assets[0].notes
		if any([n.type=='sticky' for n in entity_notes]):
			raise Exception('Each asset may only have a single sticky note')
	elif shots:
		entity_notes = assets[0].notes
		if any([n.type=='sticky' for n in entity_notes]):
			raise Exception('Each shot may only have a single sticky note')

def set_step(note, step, commit=True):
	note = base.resolve('Note', note)
	if step and not isinstance(step, basestring):
		step = step['code']

	note.set_task_step(step)
	if commit:
		note.commit()
	return note


# ------------------------------------------------------------------------------


import qshot.sql.helpers as sqh
import qshot.sql.events as events
import qshot.sql.config as config
from qshot.lib.helpers import assert_raises

def _test_create():
	import qshot.api.task as api_task
	events.NO_EVENTS = True
	m.set_sqlite_session('sqlite', in_memory=config.UNITTEST_IN_MEMORY)

	project = m.Project('prj')
	ass = m.Asset('ass', project=project)
	task = api_task.create(ass, 'anim')
	#m.Task('anim', step='anim', status='ip',
	#              asset=ass, project=project)
	ass
	# api.note.create

	note1 = create(subject='laidi dai',
	               assets=ass,
	               commit=False)

	project.add_to_session()
	task.add_to_session()
	note1.add_to_session()
	note1.commit()


	assert_raises('ValueError', create, subject='laidi dai',
	              error_message='Note must be linked to an entity')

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
	note1

def _test_only_one_sticky():
	print '_test_only_one_sticky not implemented'
##	project = m.Project('prj')
##	ass = m.Asset('ass', project=project)
##	task = m.Task('anim', step='anim', status='ip',
##	              usernames='bolla boing',
##	              asset=ass, project=project)
##
##	note1 = create(subject='note1', type='sticky',
##	               assets=ass, commit=False)
##	note1.commit()
##	try:
##		note2 = create(subject='note1', type='sticky',
##		               assets=ass, commit=False)
##		raise Exception('should have raised')
##	except:
##		pass
##
##	task2 = m.Task('anim', step='anim', status='ip',
##	              usernames='bolla boing',
##	              asset=ass, project=project)
##	assert any([n.type=='sticky' for n in ass.notes])
##	note_1 = create(subject='note1', type='sticky',
##	                assets=ass, tasks=task2, commit=False)
##
##	note_2 = create(subject='note2', type='sticky',
##	                assets=ass, tasks=taskscommit=False)
##
##	note2


def _run_tests(mysql=False):
	_test_create()
	_test_only_one_sticky()


if __name__=='__main__':
	_run_tests()