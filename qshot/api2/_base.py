import six
from qshot.qsix import basestring, long, map2

__all__ = [
    'DEFAULT_PROJECT_COLUMNS', 'DEFAULT_USER_COLUMNS', 'Operators',
    'Keywords', 'check_unique_code', 'resolve_entities2', 'resolve_entities_by_id',
    'resolve', 'resolve_columns', 'resolve_entities',
    'resolve_one', 'resolve_table', 'resolve_user', 'get_entity_type',
    '_return_entitity', 'verbose_name', 'resolve_one_strict', 'Operators',
     'ReturnTypes', 'Result', 'schema',

    # deprecated:
    'resolve_entity'
]

import sys
import re
import six
import sqlalchemy
from sqlalchemy.orm.base import instance_state


import qshot
if qshot._API2 and 'api2' not in __file__:
	from qshot.api import WrongApi
	raise WrongApi('Wrong api')

import qshot.constants as c
import qshot.sql
from qshot.lib.qdebug import typecheck

if qshot.TYPE_CHECKING:
	from typing import Optional as Op
	from . import typehint_helpers as tp
	from qshot._typing import filterable_type
	from qshot.sql.model import EntityBase

DEFAULT_PROJECT_COLUMNS = (
    'Project.id', 'Project.code', 'Project.status',
    'Project.path_root', 'Project.path_unc', 'Project.path_template',
    'Project.name', 'Project.project_type',
    'Project.technique', 'Project.fps', 'Project.department',
    'Project.properties', 'Project.tb',
    'Project._thumbnail', 'Project.resolution', 'Project.url'
)

DEFAULT_USER_COLUMNS = (
    "id",  "tb",
    "code", "name", "shortname", "login", "email",
    "active", "assign_tasks", "location", "payment_type"
)


class Keywords:
	is_              = 'is'
	isnot            = 'is_not'
	is_not           = isnot
	in_              = 'in'
	not_in           = 'not_in'

	contains         = 'contains'
	not_contains     = 'not_contains'

	startswith       = 'startswith'
	not_startswith   = 'not_startswith'
	endswith         = 'endswith'
	not_endswith     = 'not_endswith'
	smaller          = 'smaller'
	larger           = 'larger'
	smaller_or_equal = 'smaller_or_equal'
	larger_or_equal  = 'larger_or_equal'
	on_date          = 'on_date'

	all_             = 'all'
	any_             = 'any'

	conditions       = 'conditions'
	operator         = 'operator'

	no_value         = '$NULL'
	any_value        = '$ANY'

	# @81423 Too much magic. Let's just be very strict for the time being,
	# but keep this list for providing better error messsages
	_allowed = {
	    'starts_with': 'startswith',
	    'ends_with':   'endswith',
	    'not_starts_with': 'not_startswith',
	    'not_ends_with':   'not_endswith',
	    #<=': 'smaller_or_equal',
	    #>=': 'larger_or_equal',
	}

	_like_operators = (startswith, not_startswith, contains,
	                   not_contains, endswith, not_endswith)

	_is_like_operators = (startswith, contains, endswith)
	_not_like_operators = (not_startswith, not_contains, not_endswith)

	_operators = []
Keywords._operators = [getattr(Keywords, x) for x in dir(Keywords) if not x.startswith('_')]


 # 3.5filters
class Operators: # refactor of above KeyWords class
	CONDITIONS      = 'conditions' # debug
	FILTER_OPERATOR = 'operator' # debug
	CUSTOM_SEARCH   = 'custom_search'
	ALL             = 'all'
	ANY             = 'any'

	IS              = 'is'
	IS_NOT          = 'is_not'
	_IN              = 'in' # tag queries only at this point
	_NOT_IN          = 'not_in' # tag queries only at this point

	CONTAINS        = 'contains'
	NOT_CONTAINS    = 'not_contains'

	STARTSWITH       = 'startswith'
	NOT_STARTSWITH   = 'not_startswith'
	ENDSWITH         = 'endswith'
	NOT_ENDSWITH     = 'not_endswith'

	SMALLER          = 'smaller'
	LARGER           = 'larger'
	SMALLER_OR_EQUAL = 'smaller_or_equal'
	LARGER_OR_EQUAL  = 'larger_or_equal'

	BETWEEN          = 'between'
	NOT_BETWEEN      = 'not_between'

	ON               = 'on'
	ON_DATE          = 'on_date'

	_like_operators = (STARTSWITH, NOT_STARTSWITH, ENDSWITH, NOT_ENDSWITH,
	                   CONTAINS, NOT_CONTAINS)
	_size_operators = (SMALLER, LARGER, SMALLER_OR_EQUAL, LARGER_OR_EQUAL)
	_operators = [] # stupid PyLance

Operators._operators = [
	getattr(Operators, _x)
	for _x in dir(Operators)
	if not _x.startswith('_') or _x in ('ALL', 'ANY')
]  # type: ignore
Operators._operators.extend([Operators._NOT_IN, Operators._IN])


_UGLY_FIND_DEBUG = False

class _REFACTOR: # 3.5filters
	die_on_map_entity = False
	keywords_to_expressions = True # Resolve kwargs -ie find(code='blargh')

    # Make sure we know what args are used by find(), and passed to
    # _make_binary_expressions_from_keyword_args()
	raise_on_unknown_kwargs = True

    # Fix wrongly formatted single filters - ie ['a','is',1] > [['a','is',1]]
	fix_un_nested_filters = True

"""
 # 3.5filters - moved or deleted - re introduced in 3.x
class Operators: # refactor of above KeyWords class
	CONDITIONS      = 'conditions' # debug
	FILTER_OPERATOR = 'operator' # debug
	CUSTOM_SEARCH   = 'custom_search'
	ALL             = 'all'
	ANY             = 'any'
	CONDITIONS      = 'conditions'

	IS              = 'is'
	IS_NOT          = 'is_not'

	CONTAINS        = 'contains'
	NOT_CONTAINS    = 'not_contains'

	STARTSWITH       = 'startswith'
	NOT_STARTSWITH   = 'not_startswith'
	ENDSWITH         = 'endswith'
	NOT_ENDSWITH     = 'not_endswith'

	SMALLER          = 'smaller'
	LARGER           = 'larger'
	SMALLER_OR_EQUAL = 'smaller_or_equal'
	LARGER_OR_EQUAL  = 'larger_or_equal'

	BETWEEN          = 'between'
	NOT_BETWEEN      = 'not_between'

	ON               = 'on'
	ON_DATE          = 'on_date'

	_like_operators = (STARTSWITH, NOT_STARTSWITH, ENDSWITH, NOT_ENDSWITH,
	                   CONTAINS, NOT_CONTAINS)
	_size_operators = (SMALLER, LARGER, SMALLER_OR_EQUAL, LARGER_OR_EQUAL)

Operators._operators = [getattr(Operators, x) for x in dir(Operators)
                        if not x.startswith('_') or x in ('ALL', 'ANY')]
del x
"""
import qshot
import qshot.sql
import qshot.sql.base as _base
import qshot.sql.model as m


def resolve_table(table):
	'''When given a qshot model class or instance, or the name of one,
	returns the corresponding class.
    ::

      >>> project = m.Project.find_one(m.Project.code=='big_buck_bunny')
      >>> resolve_table(project)
      <class 'qshot.sql.model.Project'>
      >>> resolve_table('Asset')
      <class 'qshot.sql.model.Asset'>
	'''
	if callable(table) and hasattr(table, '__tablename__'):
		return table
	elif isinstance(table, m.DeclarativeBase):
		return table.__class__
	elif isinstance(table, basestring):
		if table in m.TABLES:
			return m.TABLES[table]
		else:
			raise KeyError("No database table named '%s' exists" % table)
	else:
		raise TypeError('could not resolve %s' % table)


def resolve_columns(table, fields):
	'''Takes a column or list of columns - either actual
    :sqlalchemy.orm.attributes.InstrumentedAttribute: istances or the column names.
    Returns InstrumentedAttribute(s).
    ::

       >>> resolve_columns(m.Project, 'code')
       <sqlalchemy.orm.attributes.InstrumentedAttribute object at 0x033BB3D0>
       >>> print resolve_columns(m.Project, 'code')
       Project.code
       >>>
       >>> resolve_columns(m.Project, ['code', 'id'])
       [<sqlalchemy.orm.attributes.InstrumentedAttribute object at 0x033BB3D0>,
        <sqlalchemy.orm.attributes.InstrumentedAttribute object at 0x033BB2F0>]
'''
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
		fields = map2(resolve_column, fields)
	else:
		raise TypeError('fields:%s'%fields)
	return fields


def resolve(entity_type, patterns,
            project=None,
            records=None,
            errors='strict',
            joinedload=None,
            precommit = c.precommit,
            connection = None,
            force_return_list=False):
	if patterns is None:
		qshot.RAISE_HELL('patterns is None')
		return []
	elif patterns in ([], (), set()):
		return []
	args = locals().copy()
	del args['force_return_list']

	entities = resolve_entities(**args)

	from .entitylist_base import EntityList
	if isinstance(patterns, (list, tuple, set, EntityList)):
		return entities
	elif entities:
		if force_return_list:
			return entities
		else:
			print('Use resolve_one if you want a single entity')
			return entities[0]
	elif force_return_list:
		return []
	return None

resolve_db = resolve

def resolve_one(entity_type, patterns, project=None, records=None, errors='strict',
                joinedload=None, precommit=c.precommit, connection=None, **swallow):
	"""
    Resolve a single entity.

    :param mixed project:
       Restrict search to passed ``project`` when resolving
       entities by name. For example, resolving shot *'seq1_shot1'* may yield
       multiple shots from different projects with the same name, whereas asking
       a shot of that name on *'MyMovie'* will result in just one shot.

	This function resolves and returns a single entity based on patterns, swallowing
	extra kwargs. It handles various types or empty patterns gracefully, either returning
	the input directly or raising specific exceptions.
	"""
	args = locals().copy()
	args.pop('swallow','')
	from qshot.sql.model import Base
	from .entitylist_base import Entity, EntityList
	if isinstance(patterns, Base):
		if patterns.__tablename__ != entity_type:
			raise AssertionError(
			    "%s.__tablename__ != entity_type ('%s'/%s')"
			    % (patterns.__class__.__name__, patterns.__tablename__, entity_type)
			)
		return patterns

	if patterns in (None, '', -1):
		qshot.RAISE_HELL('Expected a resolvable object, got None')
		return patterns
	elif patterns in ([], (), set()):
		raise TypeError('Expected a single entity, got list')
	elif isinstance(patterns, list):
		if all([isinstance(p, (Base, Entity, EntityList)) for p in patterns]):
			raise TypeError('`resolve_one` can only take a single entity/record as argument')

	entities = resolve_entities(**args)

	if len(entities)>1:
		raise qshot.exc.FindOneError('Found more than one matching entity')

	return entities[0]


def resolve_one_strict(
	    entity_type,  # type: str
	    patterns,  # type: tp.ResolvableEntity | str | tp.table_types
	    project=None,  # type: Op[tp.ResolvableProject]
	    records=None,  # type: Op[list[EntityBase]]
	    errors='strict',
	    joinedload=None,  # type: list[str] | None
	    precommit=c.precommit,
	    connection=None,
    ):
	# type: (...) -> tp.table_types
	"""
    Stupid Visual Studio Code type checker

    Strictly resolves and return a single entity based on patterns. It enforces
    type integrity, raising a TypeError for invalid inputs and ensuring a single
    entity match.

	"""
	args = locals().copy()
	from .entitylist_base import EntityList

	# User may actually be passing an SqlAlchemy object in the first place...
	if any([isinstance(patterns, table) for table in m.TABLE_LIST]):
		return patterns

	if patterns in (None, '', -1):
		raise TypeError('Expected a resolvable object, got None')
	if isinstance(patterns, (list, tuple, set, EntityList)):
		raise TypeError('Expected a single entity, got list or list-like object')

	entities = resolve_entities(**args)

	if len(entities) > 1:
		raise qshot.exc.FindOneError('Found more than one matching entity')

	return entities[0]


def resolve_entities_by_id(entity_type, ids, joinedload):
	if not isinstance(ids, (list, tuple)):
		ids = [ids]
	if not all([isinstance(x, (int,long)) for x in ids]):
		raise TypeError('ids must be int')
	table = m.TABLES[entity_type]
	result = table.find(table.id.in_(ids), joinedload=joinedload)
	return result


def resolve_entity(*args, **kwargs):
	qshot.RAISE_HELL('`resolve_entity` renamed to `resolve_one`')
	return resolve_one(*args, **kwargs)


def resolve_entities(entity_type, patterns, project=None, records=None,
                     errors='strict', joinedload=None, precommit=c.precommit,
                     connection=None):
	"""
    Get database records for a list of entities, by record instance, name, or id.

    ``patterns`` can be an entity's *code* or *id*. For convenience, if ``patterns``
    is an SqlAlchemy instance, the same instance is returned.
    ::

       >>> prj = resolve_one('Project', 'big_buck_bunny')
       >>> prj
       Project(name='Big Buck Bunny', code='big_buck_bunny', id=98)
       >>> resolve_one('Project', 98)
       Project(name='Big Buck Bunny', code='big_buck_bunny', id=98)
       >>> resolve_one('Project', prj)
       Project(name='Big Buck Bunny', code='big_buck_bunny', id=98)

    If more than one matching record is found, raises ``FindOneError``.
    If you're trying to resolve an entity that is guaranteed to be uniquely named
    *within* each project - such as Shot, Sequence, and Asset - but
    where multiple entities belonging to different projects have that same name,
    pass ``project`` as an extra argument.

       >>> resolve_one('Asset', 'rabbit')
       ...
       qshot.core.exceptions.FindOneError: Found more than one record matching clause `Asset.code=='rabbit'`. Try specifying the parent project as well
       >>> resolve_one('Asset', 'rabbit', project='big_buck_bunny')
       Asset(code='rabbit', id=1367)
       >>>
       >>> resolve_one('Asset', 1367)
       Asset(code='rabbit', id=1367)
       >>>
       >>> resolve_one('Task', 'rabbit_model', project_id=98)
       Task(code='rabbit_model', id=3426)
	   >>> resolve_one('Task', 'rabbit_model', project=98) # this is much faster with a big database
       Task(code='rabbit_model', id=3426)


    User can be resolved by *code, name* and *email* (no, that's a
    lie; email isn't implemented yet.
    ::

       >>> resolve_one('User', 'jo')
       User(name='Jo Jurgens', code='Jo_Jurgens', id=15)
       >>> resolve_one('User', 'jo jurgens')
       User(name='Jo Jurgens', code='Jo_Jurgens', id=15)
       >>> resolve_one('User', 'jo@qvisten.no')
       qshot.exc.FindOneError: No user named 'jo@qvisten.no' could be found

    :param mixed records:
      NOT IMPLEMENTED!
      Try to find entity in a previously fetched list of entities.
      This will raise an Exception if no match is found in list; the database is *not* queried.
	"""
	# check input types
	_typecheck(**locals())

	# import locally to avoid circular imports
	from . import entitylist, cache
	entity_type = next((k for k in m.TABLES if k.lower()==entity_type.lower()), None)

	table = m.TABLES[entity_type]

	# If no pattern, return an empty list
	if patterns is None:
		## if patterns in (None, '', [], (), {}):
		return []

	# If pattern is a qshot.api.EntityList, fetch the corresponding SqlA records
	if isinstance(patterns, entitylist.EntityList):
		return table.find(table.id.in_([x['id'] for x in patterns]),
		                  joinedload=joinedload)

	# Ensure `pattern` is a list (AFTER checking if it's EntityList!)
	if not isinstance(patterns, (list, tuple)):
		patterns = [patterns]

	resolved = []

	if all([isinstance(x, entitylist.Entity) for x in patterns]):
		return table.find(table.id.in_([x['id'] for x in patterns]),
		                  joinedload=joinedload)

	project_id = None
	if project:
		if isinstance(project, (int, long)):
			project_id = project
		else:
			project = resolve_one_strict('Project', project) # type: m.Project
			project_id = project['id']

	for pattern in patterns:
		if isinstance(pattern, _base.Base):
			# The pattern is an SQLAlchemy record
			if pattern.__tablename__ != entity_type:
				raise TypeError('Wrong table type - expected %s; got %s' % (entity_type, pattern.__tablename__))

			if instance_state(pattern).session:
				# Use given SqlA object if it has has an associated session
				resolved.append(pattern)
			else:
				if pattern.__dict__.get('id') is None:
					# The SqlA record has no id, so we're going to assume that it is a
					# newly created record that hasn't been committed yet. This can
					# sometimes happen when batch creating and linking multiple records
					resolved.append(pattern)
				else:
					# sqa record unbound from session, so need to fetch it over
					# again. We can tell this by the fact that the record has
					# been emptied, except for the ID attr that is added by
					# qshot.sql.base.init_on_load
					try:
						record_id = pattern.ID['id'] # get the id of the object
					except:
						# Shit got sick
						from sqlalchemy.orm.exc import DetachedInstanceError
						raise DetachedInstanceError("Record instance <%s %s> is not bound"
							                        " to a Session. Failed to re-fetch the data."
							                        % (pattern, hex(id(pattern))))
					ent = table.find_one(table.id==record_id, precommit=c.precommit)
					qshot.report_message('Re-fetched dead sqa record',
						                 level = 'debug',
						                 payload_data=pattern.ID)
					resolved.append(ent)

		elif isinstance(pattern, (int, long))\
		     or isinstance(pattern, (entitylist.Entity, cache.CachedEntity)):
			if isinstance(pattern, (entitylist.Entity, cache.CachedEntity)):
				pattern = pattern.id
			# assuming that pattern is an actual database id
			ent = _find_one(table, table.id, pattern, project_id,
			                errors, joinedload, precommit, connection)
			resolved.append(ent)

		elif isinstance(pattern, (dict, qshot.odict, qshot.sdict)):
			if pattern.get('entity_type')=='Taskgroupdefault':
				pattern['entity_type'] = 'TaskGroupDefault' # fuuuck
			if pattern.get('entity_type') not in (None, entity_type, 'Taskwork'):
				raise ValueError("pattern['entity_type'] != entity_type")
			# handle qshot.exc.NothingFoundError, FindOneError
			ent = _find_one(table, table.id, pattern['id'], project_id,
			                errors, joinedload, precommit, connection)
			resolved.append(ent)

		elif isinstance(pattern, basestring):
			if table.__tablename__=='User':
				usr = resolve_user(pattern, records, errors)
				resolved.append(usr)
			else:
				ent = _find_one(
				    table, table.code, pattern, project_id,
				    errors, joinedload, precommit, connection
				)
				resolved.append(ent)

		else:
			try:
				# maybe CachedEntity - handle later
				ent = _find_one(
				    table, table.id, pattern['id'], project_id,
				    errors, joinedload, precommit, connection
				)
				resolved.append(ent)
			except:
				raise TypeError('pattern')

	return resolved

def _typecheck(entity_type=None, records=None, connection=None,  project_id=None,
               errors=None, joinedload=None, precommit=None, **swallow):
	typecheck(records, (list,tuple))
	typecheck(errors, str)
	typecheck(joinedload, (str, list, tuple))
	typecheck(precommit, bool)
	typecheck(project_id, (int, long))

	if entity_type and entity_type not in m.TABLES.keys():
		if entity_type.lower() not in [x.lower() for x in m.TABLES.keys()]:
			# TaskWork/Taskwork error - so check lowercase as well to avoid erroneous errors
			raise qshot.ArgumentError('Unknown entity type: %s' % entity_type)

	if isinstance(connection, (list, tuple, dict, basestring, bool)):
		raise TypeError('connection')

# Only used in a couple of places
def resolve_entities2(entity_type, patterns, project=None, records=None,
                      errors='strict', joinedload=None, precommit=c.precommit,):
	_typecheck(**locals())
	skdjskdjskjdkjsd

	table = m.TABLES[entity_type]
	if patterns is None:
		return []
	if not isinstance(patterns, (list, tuple)):
		patterns = [patterns]

	if isinstance(patterns[0], (int,long)):
		if not all([isinstance(x, (int,long)) for x in patterns]):
			raise TypeError('All entries must be int')
		ids = patterns
	elif isinstance(patterns[0], dict):
		if not all([isinstance(x, dict) for x in patterns]):
			raise TypeError('All entries must be dict')
		if any(['id' not in x for x in patterns]):
			raise qshot.ArgumentError('All dict entries must contain id')
		ids = [x['id'] for x in patterns]
	else:
		raise TypeError('int only')

	resolved = table.find(table.id.in_(ids))
	return resolved

	# huh, not sure about this:
	"""
	resolved = []

	project_id = None
	if project:
		if isinstance(project, (int, long)):
			project_id = project
		else:
			project = resolve_entity('Project', project)
			project_id = project.id

	# todo: do one query to get everything, not for each pattern
	for pattern in patterns:
		if isinstance(pattern, _base.Base):
			# argument already is record
			if pattern.__tablename__ != entity_type:
				raise TypeError('Wrong table type - expected %s; got %s' % (entity_type, pattern.__tablename__))
			resolved.append(pattern)

		elif isinstance(pattern, (int, long)):
			# assuming that pattern is an actual database id
			resolved.append( _find_one(table, table.id, pattern, project_id,
			                           errors, joinedload, precommit) )

		elif isinstance(pattern, dict):
			if pattern.get('entity_type') not in (None, entity_type):
				raise ValueError("pattern['entity_type'] != entity_type")
			# handle FindNothing, FindOneError
			resolved.append( _find_one(table, table.id, pattern['id'], project_id,
			                           errors, joinedload, precommit) )

		elif isinstance(pattern, basestring):
			if table.__tablename__=='User':
				usr = resolve_user(pattern, records, errors)
				resolved.append(usr)
			else:
				resolved.append(_find_one(table, table.code, pattern, project_id,
				                          errors, joinedload, precommit) )

		else:
			raise TypeError('pattern')

	return resolved
	"""
def _find_one(
        table, # type: m.EntityBase
        key, # type: str
        value, # type: filterable_type
        project_id = None, # type: int | None
        errors = '', # type: str # strict, warn
        joinedload = None,  # type: list[str] | None
        precommit = c.precommit, # type: bool
        connection = None, # type: sqlalchemy.engine.base.Connection | None
        include_retired = False
    ):
	# type: (...) -> EntityBase
	if qshot.sql.SQA_1_4:
		if key.__class__.__bases__[0] != sqlalchemy.orm.attributes.Mapped:
			# not sure about this
			raise TypeError('key must be sqlalchemy.orm.attributes.Mapped')
	else:
		if key.__class__.__bases__[0] != sqlalchemy.orm.attributes.QueryableAttribute:
			raise TypeError('key must be QueryableAttribute')
	_typecheck(**locals())

	query = table.query(
	    joinedload=joinedload,
	    include_retired=include_retired
	).filter(key==value)

	if project_id:
		query = query.filter(table.project_id==project_id) # type: ignore
	result = query.all()  ## sqh.print_query(query)

	if len(result) != 1:
		print_clauses = '%s=%s' % (
		    key, "'%s'"%value if isinstance(value, basestring) else value
		)
		if project_id:
			print_clauses = '%s, %s.project_id=%s' % (
			    print_clauses, table.__tablename__, project_id
			)
		if len(result) == 0:
			if errors=='strict':
				raise qshot.exc.NothingFoundError('Found no records matching clause ' + print_clauses)
			elif errors=='warn':
				print('Found no records matching clause ' + print_clauses)
			return None

		elif len(result) > 1:
			msg = 'Found more than one record matching clause `%s`' % print_clauses
			if not project_id and table.__tablename__ != 'Project':
				msg += '. Try specifying the parent project as well'
			raise qshot.exc.FindOneError(msg)
	return result[0]

def resolve_user(pattern, records=None, errors='strict'):
	"""
    Resolve a user from string, id or dict. Returns a User record.

    If ``pattern`` is a string, this uses the same logic as ``qshot.api.user.resolve_username()``, where we search for matches on several columns, as defined in ``qshot.api.user.USERNAME_RESOLVE_ORDER``. The default order is ``('aliases', 'shortname', 'login', 'name', 'name_os')``, so that if we have the following users...


        +------------+------------+-----------+
        | shortname   | aliases   | login     |
        +============+============+===========+
        | bobby.bang | bobby      | bang      |
        +------------+------------+-----------+
        | bobby.bing |            | bing      |
        +------------+------------+-----------+

    ...then searching for *'bobby'* gives us user ``bobby.bang``, since the alias takes precendence.

    If two users with the same name exists, a ``qshot.exc.ResolveError`` is raised. This can be avoided by adding the name to ``aliases``, since by default, that column takes precedence.
	"""
	if pattern is qshot.NULL:
		return None

	if isinstance(pattern, m.User):
		return pattern
	if isinstance(pattern, (int, long)):
		return m.User.find_one(m.User.id==pattern)
	if isinstance(pattern, dict):
		return m.User.find_one(m.User.id==pattern['id'])
	else:
		from . import user
		try:
			user_entity = user.resolve_username(pattern)
		except Exception as err:
			if errors=='strict':
				six.reraise(*sys.exc_info())
			else:
				return None

		if user_entity:
			return m.User.find_one(m.User.id==user_entity['id'])
		if errors=='strict':
			raise qshot.exc.FindOneError("No user matching pattern '%s' could be found"%pattern)
		else:
			return None



def check_unique_code(entities):
	names =	dict((x['code'], []) for x in entities)
	for x in entities:
		names[x['code']].append(x)
	dupes = []
	for key, values in names.items():
		if len(values)>1:
			dupes.append((key,values))
	return dupes


def get_entity_type(entities): # only used once
	if not entities:
		raise qshot.exc.ArgumentError('No entities specified')
	try:
		typ = [e['entity_type'] for e in entities]
	except:
		typ = [entities['entity_type']]

	if len(set(typ)) > 1:
		raise qshot.exc.ArgumentError('More than one entity type in list')
	return typ[0]

def schema(entity_type, simplified=True, python_types=True, names_only=False):
	from qshot.sql.util.introspect import get_table_metadata, cleanup, DATA_TYPES
	schema = get_table_metadata(entity_type)
	if names_only:
		return list(sorted(schema.keys()))
	cleanup(schema)
	for entry in schema.values():
		if simplified:
			for k in ('nullable', 'relationship', 'relationship_type'):
				if entry.get(k, -1) is None:
					entry.pop(k, None)
			if entry.get('relationship'):
				entry['relationship'].pop('primaryjoin_str')
		if python_types:
			entry['type'] = DATA_TYPES.get(entry['type'], entry['type'])
	schema.pop('_thumbnail2', None)
	return schema

def _return_entitity(entity, return_type='record'):
	if not return_type:
		qshot.RAISE_HELL('return_type not specified')
		return_type = 'record'
	if isinstance(entity, m.Base):
		if return_type=='record':
			return entity
		elif return_type=='entity':
			from .find import find_one
			return find_one(entity.__tablename__, id=entity.id)
		elif return_type=='dict':
			return entity.extract()
		else:
			raise NotImplemented('return type: %s' % return_type)
	else:
		raise NotImplemented('return type: %s' % return_type)

def verbose_name(entity_type, plural=False, default='row', spaces=False):
	from qshot.lib.helpers import str_plural
	try:
		table = resolve_table(entity_type)

		if hasattr(table, 'Meta'):
			if plural:
				if hasattr(table.Meta, 'verbose_name_plural'):
					return table.Meta.verbose_name_plural
				elif hasattr(table.Meta, 'verbose_name'):
					return str_plural(table.Meta.verbose_name)
			elif hasattr(table.Meta, 'verbose_name'):
				return table.Meta.verbose_name

		if plural:
			text = str_plural(entity_type)
		else:
			text = entity_type
	except:
		text = str_plural(default) if plural else default

	if spaces:
		try:
			def camel_case_split(identifier):
				matches = re.finditer('.+?(?:(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])|$)', identifier)
				return ' ' .join([m.group(0) for m in matches])
			text = camel_case_split(text)
		except:
			pass
	return text





from qshot.sql.model import TABLES as _TABLES


class ReturnTypes:
	dict       = 'dict'
	entity     = 'entity'
	entitylist = 'entitylist'
	record     = 'record'
	id         = 'id'
ReturnTypes._all = {getattr(ReturnTypes, x) for x in dir(ReturnTypes) if not x.startswith('_')}



class Result(object):
	def __init__(self, return_type, data):
		if return_type not in ReturnTypes._all:
			raise qshot.exc.ArgumentError(
			    'return_type must be one of %s' % ', '.join(ReturnTypes._all)
			)

		self.data = data
		self.return_type = return_type

		if isinstance(data, (list, tuple)):
			self.result = self._get_list(data)
		elif isinstance(data, m.Base):
			self.result = self._get_result_from_record(data)
		else:
			self.result = self._get_whatever(data)

	def _get_list(self, data):
		entity_type = get_entity_type(data)
		if all([isinstance(x, (int, long)) for x in data]):
			ids = data
		else:
			ids = [x['id'] for x in data]

		if self.return_type == ReturnTypes.record:
			table = _TABLES[entity_type]
			return table.find(table.id.in_(ids))

		elif self.return_type == ReturnTypes.entitylist:
			return self._api_find(entity_type, id=ids, one=False)

		elif self.return_type == ReturnTypes.entity:
			return self._api_find(entity_type, id=ids[0], one=True)

		else:
			return [self._get_whatever(x) for x in data]

	def _get_result_from_record(self, data):
		"""Prepare result from SqlAlchemy record"""

		if self.return_type==ReturnTypes.record:
			# data already is an SqlA record
			return data

		# data is an SqlAlchemy record, but we want to return result of different type...

		if self.return_type in (ReturnTypes.entity, ReturnTypes.entitylist):
			# Re-fetch data through api.
			return self._api_find(
				data.entity_type, id=data.id,
			    one = self.return_type==ReturnTypes.entity
			)

		elif self.return_type==ReturnTypes.dict:
			return data.serialize()

		else:
			raise qshot.exc.ArgumentError('return_type: %s' % self.return_type)

	def _get_whatever(self, data):
		from .entitylist_base import Entity, EntityList
		if self.return_type==ReturnTypes.dict:
			if isinstance(data, dict):
				return data
			elif isinstance(data, m.Base):
				return data.serialize()
			elif isinstance(data, (Entity, EntityList)):
				from .rest.util import cleanup_entities
				"""
				if qshot.__version__.startswith('4'):
					if isinstance(data, Entity):
						data = data.DATA.copy()
					else:
						data = [x.DATA.copy() for x in data]
				else:
					if isinstance(data, Entity):
						data = data.__dict__.copy()
					else:
						data = [x.__dict__.copy() for x in data]
				"""
				if isinstance(data, Entity):
					data = data.DATA.copy()
				else:
					data = [x.DATA.copy() for x in data]
				return cleanup_entities(data)

		if self.return_type==ReturnTypes.record:
			return self._model_find(data['entity_type'], data['id'])

		elif self.return_type in (ReturnTypes.entity, ReturnTypes.entitylist):
			return self._api_find(
		        data['entity_type'], id=data['id'],
		        one = self.return_type == ReturnTypes.entity
		    )
		else:
			qshot.RAISE_HELL('Da fok waaaat')
			return data

	def _api_find(self, entity_type, id, one):
		from .find import find_one, find
		if one:
			return find_one(entity_type, id=id)
		else:
			return find(entity_type, id=id)

	def _model_find(self, entity_type, id):
		table = _TABLES[entity_type]
		return table.find_one(table.id==id)
