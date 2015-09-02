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
import qshot.sql.model as m

from qshot.loggers import get_logname, register_logger
_logger = register_logger(get_logname(__file__))
LOG = _logger.debug
CRITICAL = _logger.critical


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
	entity = m.Project(**kwargs)
	return entity

#@_auto_session
def create_user(firstname, lastname='', code='', commit=True, **kwargs):
	print 'sql.create_user is deprecated' # breakpoint 2015-09-02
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

	shortname = firstname.lower()
	if U.find(U.shortname==shortname):
		shortname += '.'+lastname[0].lower()
		if U.find(U.shortname==shortname):
			shortname = '%s_%s' % (firstname, lastname)
			if U.find(U.shortname==shortname):
				raise UniqueNameError("A user with the shortname '%s' already exists" % code)


	entity = m.User(firstname = firstname,
	                lastname = lastname,
	                name = name,
	                code = code,
	                shortname = shortname.capitalize(),
	                **kwargs)

	entity.add_to_session()
	if commit:
		entity.commit()

		import qshot.entities.user.find as usrfind
		usrfind.CachedQueries().clear()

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
##			#prinxt (m.Task, cls.__tablename__.lower(), entity)
##			getattr(m.Task, cls.__tablename__.lower()) = entity
##			break
##	else:
##		raise b.SchemaError('%s does not have tasks'%cls.__tablename__)

	return task

"""
		if self.config_page['page_type']=='Task':
			linked_entity = m.Task.find_one(m.Task.id==self.linked_entity['id'])
			note.tasks.append(linked_entity)

		elif self.config_page['page_type']=='Asset':
			linked_entity = m.Asset.find_one(m.Asset.id==self.linked_entity['id'])
			note.assets.append(linked_entity)

		elif self.config_page['page_type']=='Shot':
			linked_entity = m.Shot.find_one(m.Shot.id==self.linked_entity['id'])
		#note.status = 'unread'
"""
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
        step            = '',
        #linked_entity  = None,

        project        = None,
        assets         = None,
        shots          = None,
        tasks          = None,

        auto_create_tasks=False,
        magic = True,
        commit = True):
	CRITICAL('create NOTE')
	if assets and shots:
		raise Exception('cannot link to assets and shots at the same time')

	#if linked_entity and any([project, assets, shots, tasks]):
	#	raise ValueError('cannot pass both linked_entity and [project, assets, shots, tasks]')

	# todo: if step AND tasks: check match
	args = locals().copy()

	if not subject and not content:
		raise ValueError('Subject and content fields are empty')

	import qshot.lib.helpers as h
	code = subject and h.str_safe(subject) or h.str_safe(body)
	code = code[:255]
	LOG("set code: '%s'"%code)

	NOTE = m.Note(code=code)

	links = []
	# get database records for passed entities (may be list of ints or dicts)
	assets = resolve_entity('Asset', assets)
	shots = resolve_entity('Shot', shots)
	tasks = resolve_entity('Task', tasks)
	projects = resolve_entity('Project', project)
	project = projects or None

	if not assets and not shots:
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
	else:
		linked = NOTE.shots = shots
		NOTE.linked_entity_type = 'Shot'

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

##		if assets:
##			if len(assets)>1:
##				raise NotImplementedError('more than one asset')
##			tasks = m.Task.find(m.Task.asset

##	if tasks:
##		NOTE.link_tasks_to_note(tasks)
##
####	if not assets and not shots and not tasks and not step:
####		raise Exception('not assets and not shots and not tasks and not step')
####	elif assets and shots:
####		raise Exception('assets and shots')
##
##	if assets:
##		linked = NOTE.assets = assets
##		NOTE.linked_entity_type = 'Asset'
##	elif shots:
##		linked = NOTE.shots = shots
##		NOTE.linked_entity_type = 'Shot'
##	elif tasks:
##		NOTE.link_tasks_to_note(tasks)
##
##		if len(tasks)!=1:
##			raise Exception('Only supporting one task for now')
##		if tasks[0].link_type=='Asset':
##			linked = NOTE.assets = [tasks[0].asset]
##			NOTE.linked_entity_type = 'Asset'
##		elif tasks[0].link_type=='Shot':
##			linked = NOTE.shots = [tasks[0].shot]
##			NOTE.linked_entity_type = 'Shot'
##		else:
##			raise Exception('task or shot, man')
##
##	if not project:
##		projects = list(set([l.project for l in linked]))
##		if len(projects)==1:
##			NOTE.project = projects[0]
##
	if isinstance(author, m.User):
		NOTE.author = author.shortname # temphack
##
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


def resolve_entity(entity_type, things):
	if things is None:
		return []
	if not isinstance(things, (list, tuple)):
		things = [things]
	resolved = []
	table = m.TABLES[entity_type]

	# todo: do one query to get everything, not for each thing
	for thing in things:
		if isinstance(things, m.DeclarativeBase):
			resolved.append(thing)

		elif isinstance(thing, (int, long)):
			resolved.append(table.find_one(table.id==thing))

		elif isinstance(thing, dict):
			if thing['entity_type'] != entity_type:
				raise ValueError("thing['entity_type'] != entity_type")
			resolved.append(table.find_one(table.id==thing['id']))

		else:
			raise TypeError('thing')

	return resolved