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

"""
The sesion itself will be created the moment we import session.py
Note that the connection to the database is only established once we actually do
something with the session, like querying or committing."""

import qshot.sql.config as config
import qshot.sql.session
import qshot.sql.base as _base
import qshot.sql.model as m
import qshot.sql.helpers as sqh

from qshot.loggers import get_logname, register_logger
_logger = register_logger(get_logname(__file__))
LOG = _logger.debug
CRITICAL = _logger.critical


class UniqueNameError(BaseException):
	pass
class FindOneError(BaseException):
	pass
class FoundNothing(BaseException):
	pass
class IntegrityError(BaseException):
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


def resolve(entity_type, argument, project=None, records=None):
	if argument is None:
		return None
	elif argument in ([], (), set()):
		return argument

	if isinstance(argument, (list, tuple, set)):
		return resolve_entities(entity_type, argument,
		                        project=project, records=records)
	else:
		entities = resolve_entities(entity_type, argument,
		                            project=project, records=records)
		return entities[0]

def resolve_table(table):
	if callable(table) and hasattr(table, '__tablename__'):
		return table
	elif isinstance(table, m.Base):
		return table.__class__
	elif isinstance(table, basestring):
		if table in m.TABLES:
			return m.TABLES[table]
		else:
			raise KeyError("No database table named '%s' exists")
	else:
		raise TypeError('table')


def resolve_columns(table, fields):
	'''Takes a column or list of columns - either actual
	:sqlalchemy.orm.attributes.InstrumentedAttribute: istances or the column names.
	Returns InstrumentedAttribute(s).'''
	from sqlalchemy.orm.attributes import InstrumentedAttribute
	table = resolve_table(table)
	table = table
	def resolve_column(f):
		if isinstance(f, InstrumentedAttribute):
			return f
		elif isinstance(f, basestring):
			return getattr(table, f)
		else:
			raise TypeError(f)

	if isinstance(fields, InstrumentedAttribute):
		return fields
	if isinstance(fields, basestring):
		fields = resolve_column(fields)
	elif isinstance(fields, (list, tuple)):
		fields = map(resolve_column, fields)
	else:
		raise TypeError('fields:%s'%fields)
	return fields


def resolve_entity(entity_type, argument, project=None, records=None):
	"""
	Resolve a single entity. See ``reolsve_entities`` for more.

	:param mixed project:
	   Restrict search to passed ``project`` when resolving
	   entities by name. For example, resolving shot *'seq1_shot1'* may yield
	   multiple shots from different projects with the same name, whereas asking
	   a shot of that name on *'MyMovie'* will result in just one shot.
	:param mixed records:
	  NOT IMPLEMENTED!
	  Try to find entity in a previously fetched list of entities.
	  This will raise an Exception if no match is found in list; the database is *not* queried.
	"""

	if argument in (None, '', -1):
		return argument
	elif argument in ([], (), set()):
		raise TypeError('Expected a single entity, got list')

	entities = resolve_entities(entity_type, argument, project, records)

	if len(entities)>1:
		raise FindOneError('Found more than one matching entity')

	return entities[0]




def resolve_entities(entity_type, things, project=None, records=None):
	if things is None:
		return []
	if not isinstance(things, (list, tuple)):
		things = [things]
	resolved = []
	table = m.TABLES[entity_type]

	project_id = None
	if project:
		if isinstance(project, (int, long)):
			project_id = project
		else:
			project = resolve_entity('Project', project)
			project_id = project.id

	def find_one(table, key, value, project_id):
		query = table.query().filter(key==value)
		if project_id:
			query = query.filter(table.project_id==project_id)
		result = query.all()

		if len(result) != 1:
			clauses = '%s==%s' % (key, value)
			if project_id:
				clauses = 's %s, %s.project_id=%s' % (clauses, table.__tablename__, project_id)
			if len(result) == 0:
				raise FoundNothing('Found no records matching clause' + clauses)
			elif len(result) > 1:
				raise FindOneError('Found more than one record matching clause ' + clauses)
		return result[0]

	# todo: do one query to get everything, not for each thing
	for thing in things:
		if isinstance(thing, m.Base):
			resolved.append(thing)

		elif isinstance(thing, (int, long)):
			resolved.append( find_one(table, table.id, thing, project_id) )

		elif isinstance(thing, dict):
			if thing['entity_type'] != entity_type:
				raise ValueError("thing['entity_type'] != entity_type")
			# handle FoundNothing, FindOneError
			resolved.append( find_one(table, table.id, thing['id'], project_id) )

		elif isinstance(thing, basestring):
			if table.__tablename__=='User':
				if records:
					records_by_name = dict((r.name, r) for r in records)
					records_by_code = dict((r.code, r) for r in records)
					records_by_shortname = dict((r.shortname, r) for r in records)
					if thing in records_by_code:
						resolved.append(records_by_code[thing])
					elif thing in records_by_shortname:
						resolved.append(records_by_shortname[thing])
					elif thing in records_by_name:
						resolved.append(records_by_name[thing])
					else:
						raise Exception("User %s not found in given list of records"%thing)
				else:
					try:
						user = find_one(table, table.name, thing, project_id)
					except:
						try:
							user = find_one(table, table.shortname, thing, project_id)
						except:
							raise FindOneError("No user named '%s' could be found"%thing)
					resolved.append(user)
			else:
				resolved.append( find_one(table, table.code, thing, project_id) )


		else:
			raise TypeError('thing')

	return resolved



def _test_resolve_table():
	from qshot.lib.helpers import assert_raises

	assert resolve_table(m.Asset) == m.Asset
	assert resolve_table(m.Asset(code='xxx')) == m.Asset
	assert resolve_table('Asset')== m.Asset

	assert_raises(KeyError, resolve_table, 'Skakk')
	assert_raises(TypeError, resolve_table, 123)


def _test_resolve_columns():
	a = resolve_columns(m.Shot, 'code')
	assert a.key == 'code'

	a = resolve_columns('Shot', 'code')
	assert a.key == 'code'

	a = resolve_columns(m.Shot, a)
	assert a.key == 'code'

	b = resolve_columns(m.Shot, ['code','id', m.Shot.sg])
	assert [b[0].key,b[1].key,b[2].key] == ['code','id','sg']

	c = resolve_columns(m.Shot, m.Shot.code)
	assert c.key=='code'


def _run_tests(mysql=False):
	_test_resolve_table()
	_test_resolve_columns()

if __name__=='__main__':
	_run_tests()