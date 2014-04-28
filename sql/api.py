# spnxk epub: withsidebar
# ------------------------------------------------------------------------------
# set sys.path
import os, imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------


"""
By default, qshot will use a MySql server, but with these examples, we'll use
an in-memory SqLite database. This database only exists while the script is run,
and is not saved to disk.

The database connection is handled by qshot.sql.session. Usually, this is set up
automatically, but to create an SqLite database, we need to do this manually at
the very beginning of the script.

If a connection to the MySql server has already been established, we cannot
replace it.
"""
# Do the following first:
#import qshot.sql.config as config
#config.DATABASE = 'sqlite'
#config.IN_MEMORY = False

""" The sesion itself will be created the moment we import session.py
Note that the connection to the database is only established once we actually do
something with the session, like querying or committing."""

import qshot.sql.config as config
import qshot.sql.session
import qshot.sql.base as b
import qshot.sql.model as m


class UniqueNameError(BaseException):
	pass

def _auto_session(func):
	def wrapper(*args, **kwargs):
		if config.PRINT_SESSION_ID:
			print '\n',func.__name__

		record = func(*args, **kwargs)

		if config.PRINT_SESSION_ID:
			print 'wrp', str(record._SESSION).split(' ')[-1][:-1]
			print 'fnc', str(record.session).split(' ')[-1][:-1]

		if config.AUTO_ADD:
			record.session.add(record)
		if config.AUTO_COMMIT and not kwargs.get('commit') is False:
			record.session.commit()

		return record
	return wrapper


@_auto_session
def create_project(code, name='', commit=True, **kwargs):
	kwargs.update(locals())
	kwargs.pop('kwargs')
	entity = m.Project(code=code, name=name, **kwargs)
	return entity

@_auto_session
def create_user(firstname, lastname='', code='', commit=True, **kwargs):
	#kwargs.update(locals())
	#kwargs.pop('kwargs')
	name = kwargs.pop('name', '%s %s' % (firstname, lastname))
	if not code:
		import qshot.lib.helpers as h
		code = h.str_safe(name).lower()

	U = m.User
	if U.find(U.code==code):
		raise UniqueNameError("A user with code '%s' already exists" % code)
	if U.find(U.name==name):
		raise UniqueNameError("A user with name '%s' already exists" % name)
	#if U.find(U.email==email):
	#	raise UniqueNameError("A user with email '%s' already exists" % email)

	entity = m.User(firstname=firstname, lastname=lastname, name=name, code=code, **kwargs)
	return entity

@_auto_session
def create_asset(code, asset_type, **kwargs):
	entity = m.Asset(code, type=asset_type, **kwargs)
	return entity

@_auto_session
def create_sequence(code, project=None, **kwargs):
	entity = m.Sequence(code, project=project, **kwargs)
	return entity
create_seq = create_sequence

@_auto_session
def create_shot(code, project=None, sequence=None, **kwargs):
	entity = m.Shot(code, project=project, **kwargs)
	if sequence:
		entity.sequence = sequence
		if not project:
			entity.project = sequence.project
	entity.session.add(entity)
	return entity
create_seq = create_sequence


@_auto_session
def create_task(entity, step, status='wtg', assignees=None, project=None, **kwargs):
	task = m.Task(
	    code = '%s_%s' % (entity.code, step),
	    step=step, status=status, usernames=assignees, project=project, **kwargs)

	if not project:
		task.project = entity.project

	if isinstance(entity, m.Shot):
		task.shot = entity
	else:
		raise b.SchemaError('%s does not have tasks'%cls.__tablename__)

##	for cls in m.TASKABLE_ENTITIES:
##		if isinstance(entity, cls):
##			#print (m.Task, cls.__tablename__.lower(), entity)
##			getattr(m.Task, cls.__tablename__.lower()) = entity
##			break
##	else:
##		raise b.SchemaError('%s does not have tasks'%cls.__tablename__)

	return task

def create_note(
        subject        = '',
        content        = '',
    	author         = '',
        #written_by     = '',
        status         = '',
        closed         = False,
        type           = '',
        #linked_entity_type = '',
        #link_code      = '',
        #step           = '',
        project        = None,
        assets         = None,
        shots          = None,
        tasks          = None):
	args = locals().copy()

	note = m.Note()
	links = []
	assets = shit_for_brains(assets)
	shots = shit_for_brains(shots)
	tasks = shit_for_brains(tasks)

	task_entity_type = ''

	if tasks:
		note.link_tasks_to_note(tasks)

	if not assets and not shots and not tasks:
		raise Exception('not assets and not shots and not tasks')
	elif assets and shots:
		raise Exception('assets and shots')
	elif assets:
		linked = note.assets = assets
		note.linked_entity_type = 'Asset'
	elif shots:
		linked = note.shots = shots
		note.linked_entity_type = 'Shot'
	else:
		if len(tasks)!=1:
			raise Exception('Only supporting one task for now')
		if tasks[0].link_type=='Asset':
			linked = note.assets = [tasks[0].asset]
			note.linked_entity_type = 'Asset'
		elif tasks[0].link_type=='Shot':
			linked = note.shots = [tasks[0].shot]
			note.linked_entity_type = 'Shot'
		else:
			raise Exception('task or shot, man')

	if not project:
		projects = list(set([l.project for l in linked]))
		if len(projects)==1:
			note.project = projects[0]

	if isinstance(author, m.User):
		args['author'] = author.shortname # temphack

	for k,v in args.items():
		if v:
			if getattr(note, k) is not None:
				continue
			setattr(note, k, v)

	return note


def shit_for_brains(things):
	if things is None:
		return []
	if isinstance(things, m.Base):
		return [things]
	if isinstance(things, (list, tuple)):
		assert all([isinstance(x, m.Base) for x in things])
		return things
	raise TypeError(str(things))