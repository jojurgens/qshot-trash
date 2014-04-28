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
		if config.AUTO_COMMIT:
			record.session.commit()

		return record
	return wrapper

@_auto_session
def create_project(code, product='', type='', technique='', commit=True, **kwargs):
	kwargs.update(locals())
	kwargs.pop('kwargs')
	entity = m.Project(**kwargs)
	return entity

@_auto_session
def create_user(firstname, lastname='', code='', commit=True, **kwargs):
	kwargs.update(locals())
	kwargs.pop('kwargs')
	entity = m.User(**kwargs)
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

##	for cls in m.taskable_entity_classes:
##		if isinstance(entity, cls):
##			#print (m.Task, cls.__tablename__.lower(), entity)
##			getattr(m.Task, cls.__tablename__.lower()) = entity
##			break
##	else:
##		raise b.SchemaError('%s does not have tasks'%cls.__tablename__)

	return task