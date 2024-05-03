"""


# qshot3

find('User', [
		['status', 'is' 'active'],
		['info', 'is_not', 'Service User']
	]
)

find('User', {
	'conditions': [
		['status', 'is' 'active'],
		['info', 'is_not', 'Service User']
	],
	'operator': 'any'
	}
)
# .....................................................

# qshot4
find('User', [
	['or', [
		['status', 'is' 'active'],
		['info', 'is_not', 'Service User']
	]]]
)


find('User', [
	['or', [
		'status is active',
		'info is_not "Service User"'
	]]]
)
"""

from qshot.qsix import basestring, long, unicode

__all__ = ['find', '_fnd', 'find_one']

import time as _time
from qshot.sql._sqlalchemy_imports import BinaryExpression as _BinaryExpression, or_ as _or
from qshot.core.exceptions import (
	ArgumentError, FilterError, FindOneError, QueryRefactorError
)

import qshot as _qshot
from qshot import constants as _c
import qshot.sql.model as _m

from . import query as _api_query
from . import query_debug as _query_debug
from . import cache as _api_cache
from ._base import _REFACTOR, _UGLY_FIND_DEBUG
from . import config

from ._base import Operators as _op
ALL, ANY, IS, IS_NOT, CONDITIONS, FILTER_OPERATOR = (
	_op.ALL, _op.ANY, _op.IS, _op.IS_NOT, _op.CONDITIONS, _op.FILTER_OPERATOR
)

from qshot import loggers as _loggers
_log = _loggers.getLogger(__name__)

_NULL = _qshot.NULL

from ._base import Operators as op
ALL, ANY, IS, IS_NOT, CONDITIONS, FILTER_OPERATOR = (
	op.ALL, op.ANY, op.IS, op.IS_NOT, op.CONDITIONS, op.FILTER_OPERATOR
)
_QSHOT_VERSION = _qshot.__version__

def find_one(entity_type, *args, **kwargs):
	# type: (Any) -> entitylist.Entity
	"""Returns a single ``Entity`` matching filters. Raises ``_qshot.exc.FindOneError``
	if no records, or more than one record, is found in database"""
	entitylist = _fnd(entity_type, *args, **kwargs)
	if entitylist._listcount()==0:
		raise FindOneError('Found no matching %ss' % entity_type.lower())
	if entitylist._listcount()>1:
		raise FindOneError('Found %i matching %ss'\
		                   % (entitylist._listcount(), entity_type.lower()))

	result = entitylist._raw[0]
	from .entitylist_base import Entity
	isinstance(result, Entity) # WingIDE completion helper
	return result

def _gui_find_one(*args, **kwargs):
	# type: (Any) -> list[dict]
	"""Route all queries from Qshot gui through here, to simplify debugging"""
	kwargs.pop('map_entity', None)
	return _gui_find_one(map_entity=False, *args, **kwargs)

def find2(*args, **kwargs):
	# Same as find(), this is just to differentiate specific api2 usage
	return find(*args, **kwargs)

def find(entity_type,
         magic         = None,
         fancyfilters  = None,
         conditions    = None,
         text_search   = '',
         qq_linked     = None,
         expressions   = None,
         include_ids_2021 = None,

         columns        = None,
         group_by       = None,
         order_by       = None,
         project        = _NULL,

         load_id        = None,
         caller         = 'api.find',
         query_name     = '',
         secret         = '',
         map_entity     = None,
         include_retired= False,
         add_custom_columns = False,
         timing = None,
         **kwargs
         ):
	# type: (Any) -> entitylist.EntityList
	"""
    Search for and return records of the specified entity type.

	+---------------------+----------------+----------------------------------------------------------------------------------------+
	| Name                | Type           | Description                                                                            |
	+=====================+================+========================================================================================+
	| entity_type         | str            | The type of entity to search for - Shot, Asset, etc                                    |
	+---------------------+----------------+----------------------------------------------------------------------------------------+
	| filters             | dict or list   | Either a list of simple filters, or a dict of conditions.                              |
	+---------------------+----------------+----------------------------------------------------------------------------------------+
	| text_search         | str            | A string to search for within specific columns - usually `code`.                       |
	+---------------------+----------------+----------------------------------------------------------------------------------------+
	| linked              | dict           | A dict representing relational search conditions. Deprecating...                       |
	+---------------------+----------------+----------------------------------------------------------------------------------------+
	| expressions         | list           | A list of SqlAlchemy expressions to use as search conditions.                          |
	+---------------------+----------------+----------------------------------------------------------------------------------------+
	| include_ids_2021    | list of ints   | A list of IDs to include in the search results.                                        |
	+---------------------+----------------+----------------------------------------------------------------------------------------+
	| columns             | list of str    | A list of columns to include in the search results. Default is to return all columns.  |
	+---------------------+----------------+----------------------------------------------------------------------------------------+
	| group_by            | str            | A column to group the search results by.                                               |
	+---------------------+----------------+----------------------------------------------------------------------------------------+
	| order_by            | list of str    | A list of columns to order the search results by.                                      |
	+---------------------+----------------+----------------------------------------------------------------------------------------+
	| project             | str or Project | The project to which the entities being searched belong. Probably deprecating.         |
	+---------------------+----------------+----------------------------------------------------------------------------------------+
	| include_retired     | bool           | Include retired records in the search results. Default False.                          |
	+---------------------+----------------+----------------------------------------------------------------------------------------+
	| add_custom_columns  | bool           | Add custom columns to the search results. Default False.                               |
	+---------------------+----------------+----------------------------------------------------------------------------------------+
	| caller              | str            | The name of the function calling this method. Used for debugging purposes.             |
	+---------------------+----------------+----------------------------------------------------------------------------------------+
	| query_name          | str            | The name of the search query. Used for debugging purposes.                             |
	+---------------------+----------------+----------------------------------------------------------------------------------------+
	| secret              | str            | Used for debugging purposes.                                                           |
	+---------------------+----------------+----------------------------------------------------------------------------------------+
	| map_entity          | bool           | Blablabla                                                                              |
	+---------------------+----------------+----------------------------------------------------------------------------------------+

    Returns a list-like `EntityList` object (`ShotList`,  `AssetList`, etc) containing records
	matching the search criteria. If `map_entity` is True, these are `Entity` instances,
	otherwise, they're dicts.
    """
	#
	
	if (
		_QSHOT_VERSION.startswith('3')
		and 'api2' not in __file__
		and (use_api2 or (use_api2 is not False and config.USE_API2))
		):
		api2_strip_args = (
			'include_ids', 'custom_filters', 'precommit', 'kwargs', 'use_api2',
			'joinedload', 'extract_thumbnails', 'column_names', 'api2_strip_args'
		)
		ARGS = {k: v for k, v in locals().copy().items() if k not in api2_strip_args}
		ARGS.update({k: v for k, v in kwargs.items() if k not in api2_strip_args})
		#ARGS['map_entity'] = False
		from qshot.api2.find import find2
		return find2(**ARGS)

	if not fancyfilters and 'filters' in kwargs:
		fancyfilters = kwargs.pop('filters')

	_loggers.shortenedLog(
		_log, _loggers.DEBUG, 'FIND %s, %s, %s, %s',
		(entity_type, magic, fancyfilters, conditions),
	)
	#if columns:
	#	_qshot.RAISE_HELL('qq_columns, not columns')
	columns = kwargs.pop('qq_columns', columns)

	if _UGLY_FIND_DEBUG: # 3.5filters
		# A lot of ugly debug code, that will eventually be removed. This is mainly
		# to ensure there are no remnants of older, no longer supported arguments
		loc = locals().copy(); loc.update(loc.pop('kwargs'))
		_query_debug.find__ugly_debug(**loc)
		del loc

	# deprecated args 2022-07
	if config.USE_API2:
		assert not kwargs.pop('include_ids', None)
	for k in ('include_ids', 'custom_filters', 'precommit',
			  'joinedload', 'extract_thumbnails', 'column_names'):
		if k in kwargs:
			raise ArgumentError('Deprecated argument to api.find(): %s' % k)

	QUERY_ARGS = {
		'q_order_by': _query_debug.ugly_args__order_by(order_by, kwargs),
		'q_group_by': _query_debug.ugly_args__group_by(group_by, kwargs),
		'q_columns':  _query_debug.ugly_args__columns(columns, kwargs)
		}
	del order_by, group_by, columns

	kwargs.pop('gui_query', None)

	# By default, Qshot casts query results to instances of Entity and its
	# subclasses, but when running in gui, we normally don't do this. Here's and
	# ugly debug function that ensures this is done correctly.
	if _UGLY_FIND_DEBUG:
		map_entity = _query_debug.find__check_map_entity(map_entity, entity_type, query_name)

	table = _m.TABLES[entity_type]
	timing = [] if timing is None else timing
	tm = _time.time()
	# ....................................................

	expressions = expressions or []

	if FILTER_OPERATOR in kwargs:
		# There's a lot of cases in Qshot's gui where arguments are passed incorrectly.
		# We'll wed these out eventually... (2020-09-20)
		##_qshot.RAISE_HELL('conditions dict have been passed wrongly somewhere upstairs')
		assert FILTER_OPERATOR not in conditions
		conditions = {
		    CONDITIONS: conditions,
		    FILTER_OPERATOR: kwargs.pop(FILTER_OPERATOR)
		    }

	# Do some housekeeping on the first argument to ``find``
	if _UGLY_FIND_DEBUG:
		magic, expressions, qq_linked = \
		    _check_arguments(magic, expressions, qq_linked, kwargs)

	# Figure out what the first argument is, and set the other filter arguments accordingly
	expressions, fancyfilters, conditions, text_search, include_ids_2021 = \
        _resolve_magic_argument(magic, expressions, fancyfilters, conditions, text_search)

	if conditions and fancyfilters:
		raise ArgumentError("Can't pass conditions and filters at the same time")

	if conditions and isinstance(conditions[CONDITIONS], dict):
		# Sanitize - condition dict with another condition dict inside
		conditions = conditions[CONDITIONS]
		assert CONDITIONS in conditions

	if conditions and list(conditions.keys()) == [CONDITIONS]:
		conditions[FILTER_OPERATOR] = ALL

	if project in (_qshot._NO_VALUE, 0, -1, ''):
		raise ArgumentError('project')
	elif (
		entity_type!='Skattefunn' and project
		and project not in (
			'NO_PROJECT', 'qvisten_assets', 'all_versions', 'qvisten_characters', 'qvisten_stopmotion'
		)):
		# Add the project argument to filters or conditions. Note that if neither
		# is passed, this will create a condition with the project filter added.
		# It may also fire off a database query - if user is passing project name
		# and project doesn't exist in ProjectCache
		conditions, fancyfilters, project = \
		    _inject_project_clause(table, project, conditions, fancyfilters)

	if include_ids_2021:
		# Force including matching records regardless of what results filters/conditions will yield
		if fancyfilters:
			conditions = {
				FILTER_OPERATOR: ANY,
				CONDITIONS: [
					['id', IS, include_ids_2021],
					{FILTER_OPERATOR: ALL, CONDITIONS: [fancyfilters]},
				],
			}
			fancyfilters = None
		else:
			conditions = {
				op.FILTER_OPERATOR: 'any',
				CONDITIONS: [
					['id', IS, include_ids_2021],
					conditions,
				]}

	# ..................................................................................
	# Comstruct dict of args that will be passed to QuerySet. No, wait, that's QUERY_ARGS
	# Which is what?
	"""
	initial_args = {
		k: v for k, v in locals().copy().items()
		if k not in (
			'k', 'tm', 'timing', 'kwargs', 'entity_type', 'QUERY_ARGS', 'project'
		)
	}
	"""
	initial_args = locals().copy()
	initial_args = _query_debug.find__sanitize_find_arguments(initial_args)

	if entity_type not in _m.TABLES:
		raise _qshot.exc.SchemaError('Unknown entity/table type: %s' % entity_type)

	ARGS = {}
	for k, v in initial_args.items():
		if k in ('entity_type', 'kwargs', 'QUERY_ARGS', 'project', 'timing', 'k', 'v'):
			continue
		elif v == _NULL:
			# qshot._NULL really means None. When filtering by ''/_NULL in db, we use None. Confused?
			_qshot.RAISE_HELL("qshot._NULL")
			continue
		elif isinstance(v, _BinaryExpression):
			expressions.append(v)
		else:
			ARGS[k] = v
	ARGS.update(kwargs)

	for k in (CONDITIONS, 'text_search', 'sequences', 'fancyfilters',
	          'columns', 'caller', 'query_name',
			  'expressions', 'qq_linked',
	          'map_entity', 'include_retired', 'add_custom_columns'):
		if k in ARGS:
			QUERY_ARGS[k] = ARGS.pop(k)

	if entity_type == 'Task':
		# TASK SPECIFIC sanity check
		_filter_tasks_by_linked_entity(ARGS, QUERY_ARGS, table)

	if _REFACTOR.raise_on_unknown_kwargs: # default True
		# f18 debug - Make sure we know what args are used by find(), and passed
		#             to _make_binary_expressions_from_keyword_args
		column_kwargs = _query_debug.find__raise_on_unknown_kwargs(ARGS, table, k, v)
	else:
		column_kwargs = ARGS

	if _REFACTOR.keywords_to_expressions: # default True
		# Resolve kwargs - ie find(code='blargh')
		_make_binary_expressions_from_keyword_args(column_kwargs, table, QUERY_ARGS, entity_type)
	elif column_kwargs:
		_qshot.RAISE_HELL('Unknown columns: %s' % ','.join(column_kwargs))

	# --------------------------------------------------------------------------
	timing.append('api.find: Prepare query: {0:.4f}'.format(_time.time()-tm)); tm = _time.time()
	queryset = _api_query.QuerySet(entity_type, **QUERY_ARGS)
	timing.append('api.find: Build query: {0:.4f}'.format(_time.time()-tm)); tm = _time.time()

	# --------------------------------------------------------------------------
	if entity_type == 'Task' and ARGS.get(_c.t_dates):
		# TASK SPECIFIC, though not really - refactor to work w other date columns
		# This shouldnt happen here
		from . import query_condition
		date_query = query_condition.DateQuery(queryset.query, ARGS[_c.t_dates])
		date_query.print_query()
		queryset.query = date_query.query

	# Return EntityList
	from . import entitylist # avoid circular import
	queryresult_class = entitylist._get_class(entity_type)
	result = queryresult_class(
		queryset,
		initial_args,
		columns = QUERY_ARGS['q_columns'], # not in use?
		load_id = load_id,
		#extract_thumbnails=extract_thumbnails,
		map_entity=map_entity
	) # type: entitylist.EntityList
	timing.append('Wrap up shit: {0:.4f}'.format(_time.time()-tm)); tm = _time.time()


	if add_custom_columns and entity_type in _m._HAS_CUSTOM_COLUMNS:
		_c.CUSTOM_COLUMNS
		result.fetch_custom_columns()
	timing.append('Add custom columns: {0:.4f}'.format(_time.time()-tm)); tm = _time.time()
	return result # type entitylist.EntityList
_fnd = find

def _check_arguments(magic, expressions, qq_linked, kwargs):
	"""
	Do some housekeeping on the first argument to ``find``. This can be a filter,
	condition, an SqlAlchemy binary expression, etc - so figure out what it is,
	and set the other filter arguments accordingly.
	"""
	if not isinstance(expressions, (list, tuple)):
		raise TypeError("'expressions' must be list")

	if isinstance(magic, dict):
		if 'linked' in magic:
			raise QueryRefactorError('linked')
		if qq_linked and 'qq_linked' in magic:
			raise QueryRefactorError('linked')

		# sometimes first argument is a dict with {'qq_linked':..., 'conditions':...}
		qq_linked = qq_linked or magic.pop('qq_linked', None)
	return magic, expressions, qq_linked

def _resolve_magic_argument(magic, expressions, fancyfilters, conditions, text_search):
	"""
	To make life easy, the first argument to ``find`` can be...
	 * filter
	 * fancyfilter
	 * condition
	 * An SqlAlchemy binary expression
	... so figure out what it argument is, and set the other filter arguments accordingly."""
	expressions = list(expressions)
	include_ids_2021 = None
	if magic is None or magic=={'custom_search_filter': False}:
		return expressions, fancyfilters, conditions, text_search, None

	if isinstance(magic, basestring):
		# Trying to query by code. This is safe for some entity types that have
		# unique codes, such as Project. With other types, it will yield all shots
		# named s01 from all projects, for example. But I guess we'll either have
		#to allow it in all cases, or completely forbid it
		if expressions or fancyfilters or conditions or text_search:
			raise ArgumentError('cannot pass fancyfilters, conditions, text_search when first argument is code')
		return None, [['code', IS, magic]], None, None, None

	elif isinstance(magic, (int, long)):
		if expressions or fancyfilters or conditions or text_search:
			raise ArgumentError('cannot pass fancyfilters, conditions, text_search when first argument is id')
		return None, [['id', IS, magic]], None, None, None

	elif 'BinaryExpression' in str(magic): # f18, deprecated. Will be caught upstairs
		expressions.append(magic)

	elif 'BooleanClauseList' in str(type(magic)): # f18, deprecated. Will be caught upstairs
		expressions.append(magic)

	elif isinstance(magic, dict):
		text_search = magic.pop('text_search', None)
		if CONDITIONS in magic and (FILTER_OPERATOR in magic or len(magic)==1):
			# magic is a single condition
			conditions = {CONDITIONS: magic.pop(CONDITIONS),
			              FILTER_OPERATOR: magic.pop(FILTER_OPERATOR, ALL)}
		else:
			conditions = magic.pop(CONDITIONS, None)
		fancyfilters = magic.pop('fancyfilters', None)

		if any([x not in ('uuid', 'url') for x in magic.keys()]):
			if not any([expressions, fancyfilters, conditions, text_search]):
				_qshot.RAISE_HELL(
					'Unable to extract text_search, conditions'
					' or fancyfilters from first positional argument'
				)
		include_ids_2021 = magic.pop('include_ids_2021', None)

	elif isinstance(magic, list):
		fancyfilters = magic
		include_ids_2021 = None

	return expressions, fancyfilters, conditions, text_search, include_ids_2021

def _gui_find(*args, **kwargs):
	"""Route all queries from Qshot gui through here, to simplify debugging"""
	if 'map_entity' in kwargs:
		# Deprecated, but allowing this in order to provide diff compatibility with dev branch
		##raise _qshot.ArgumentError('Cannot pass map_entity to _gui_find')
		kwargs.pop('map_entity', None)
	return _fnd(map_entity = False,
				add_custom_columns = (
					kwargs.pop('add_custom_columns', True)
					and not kwargs.get('columns')
					and not kwargs.get('qq_group_by') and not kwargs.get('group_by')
				),
				*args, **kwargs)

def _gui_find_one(*args, **kwargs):
	"""Route all queries from Qshot gui through here, to simplify debugging"""
	#if 'map_entity' in kwargs:
	#	raise _qshot.ArgumentError('Cannot pass map_entity to _gui_find')
	kwargs.pop('map_entity', None)
	return find_one(gui_query=True, *args, **kwargs)
"""
def _sanitize_find_arguments(args):
	for k in ('exclude_omitted', 'master_versions', 'return_old', 'return_new',
              'return2', 'return_query', 'extract_results'):
		# Just ensuring that no old deprecated arguments have snuck in.
		# It's probably safe to remove this now.
		if k in args['kwargs']:
			raise ArgumentError("Deprecated argument: '%s'" % k)

	for k,v in args.copy().items():
		if v == -1:
			raise ArgumentError('-1')
		if v==_NULL:
			args.pop(k)

	if args['fancyfilters']:
		from . import query_condition
		# Todo: Merge this with query_condition._check_comparision_argument

		# f18: fix_un_nested_filters
		#      Fix wrongly formatted single filters - ie ['a',IS,1] > [['a',IS,1]]
		if (len(args['fancyfilters'])==3
		    and isinstance(args['fancyfilters'][0],basestring)
		    and isinstance(args['fancyfilters'][1],basestring)):
			if REFACTOR['fix_un_nested_filters']: # default True
				args['fancyfilters'] = [args['fancyfilters']]
				warnings.warn('filters should be a list of lists')
			else:
				raise _qshot.exc.FilterError('fix_un_nested_filters')

		filtered_filters = []
		for entry in args['fancyfilters']:
			if not isinstance(entry, (list, tuple)): # FixMe 2018
				raise _qshot.exc.FilterError("All members of 'filters' must be lists")

			query_condition._check_comparision_argument(entry[1])

			if len (entry) == 4:
				if  entry[3].get('enable', True):
					# Added ability to pass a dict with config settings - currently just `enable`
					# as an optional fourth element in filter list entry.
					# We need this in Retool, and it might be quite useful in any case
					filtered_filters.append(entry[:3])
			elif not len(entry)==3:
				raise _qshot.exc.FilterError("'filters' entry has wrong length")
			else:
				filtered_filters.append(entry)
			args['fancyfilters'] = filtered_filters
	return args
"""
def _inject_project_clause(table, project, conditions, fancyfilters):
	"""
	Add the project argument to filters or conditions. Note that if neither is
	passed, this will inject the project clause into any existing condition or
	fancyfilter. It may also fire off a database query - if user is passing
	project name and project doesn't exist in ProjectCache."""
	if project == 'NO_PROJECT':
		# Dirty gui hack, just pretend that everything is okay
		return conditions, fancyfilters, project

	if not hasattr(table, 'project_id'):
		# User passed project, but entity type isn't actually related to projects.
		# Even so, we may want to use the project argument for selecting which
		# columns to return, so pretend everythuing is fine.
		return conditions, fancyfilters, project

	from .entitylist import Entity
	if not isinstance(project, Entity):
		project = _api_cache.ProjectCache.get(project)
	if not project:
		raise FilterError('project')

	project_condition = {
		FILTER_OPERATOR: ALL,
		CONDITIONS: [['project_id', IS, project['id']]]
	}

	# What if condition already includes project?
	# Should maybe check top condition (as long as operator is all)
	if conditions:
		if conditions.get(FILTER_OPERATOR, ALL) == ALL:
			conditions[CONDITIONS].append(project_condition)
		else:
			conditions = {
				FILTER_OPERATOR: ALL,
				CONDITIONS: [project_condition, conditions]
			}
	elif fancyfilters:
		fancyfilters = _query_debug.validate_fancyfilters(fancyfilters)
		for ff in fancyfilters:
			if ff[0] == 'project_id':
				if ff[2] != project['id']:
					raise FilterError('passing different project_id values in project argument and fancyfilters argument')
				else:
					return conditions, fancyfilters, project
		fancyfilters.append(['project_id', IS, project['id']])
	else:
		conditions = project_condition
	return conditions, fancyfilters, project


def _make_binary_expressions_from_keyword_args(ARGS, TABLE, QUERY_ARGS, entity_type):
	# move/merge to api.query
	# BUG f387: Match against empty list
	for k, value in ARGS.copy().items():
		if k not in TABLE.columns():
			continue
		if value == -1:
			raise ArgumentError('-1')
		if value != _NULL:
			if not (entity_type == 'Task' and k in ('asset', 'shot', 'project')):
				if isinstance(ARGS[k], (list,tuple,set)):
					# what the hell is this then
					ARGS.pop(k)
					_log.info('Add binary expression: %s=%s' % (k, value))
					QUERY_ARGS['expressions'].append(getattr(TABLE, k).in_(value))
				else:
					# this part can be nicely extracted
					instrumented_attribute = getattr(TABLE, k)
					value = ARGS.pop(k)
					if value in (None,'$_NULL', ''):
						# todo: check properly this is a text column
						"""
						>>> TABLE.dialogue.property.columns[0].type
						Unicode(length=512)
						>>> str(TABLE.dialogue.property.columns[0].type)
						'VARCHAR(512)'
						>>> TABLE.sched_anim.property.columns[0].type
						String(length=32)
						>>> str(TABLE.sched_anim.property.columns[0].type)
						'VARCHAR(32)'
						"""
						_log.info('Add _NULL binary expression: %s=%s' % (k, value))
						QUERY_ARGS['expressions'].append(
						    _or(instrumented_attribute==None,
						        instrumented_attribute==''))
					else:
						_log.nag('Add binary expression: %s=%s' % (k, value))
						QUERY_ARGS['expressions'].append(instrumented_attribute==value)


def _filter_tasks_by_linked_entity(ARGS, QUERY_ARGS, TABLE):
	if ARGS.get('asset') and ARGS.get('link_type', '') not in ('Asset', ''):
		raise FilterError("Cannot filter by asset when 'link_type' is set to '%s'" % ARGS['link_type'])
	if ARGS.get('shot') and ARGS.get('link_type', '') not in ('Shot', ''):
		raise FilterError("Cannot filter by shot when 'link_type' is set to '%s'" % ARGS['link_type'])

	# Resolve links. This may fire off separate queries, so lots of optimisation
	# to do here. We should cache the entities, and use id if that is what's passed.
	# This ONLY works for one2many, eg tasks
	if isinstance(ARGS.get('asset'), (int,long)):
		_log.info('Filter by linked entity (asset)')
		QUERY_ARGS['expressions'].append(
		    TABLE.asset_id == ARGS['asset'])
	elif isinstance(ARGS.get('shot'), (int,long)):
		_log.info('Filter by linked entity (shot)')
		QUERY_ARGS['expressions'].append(
		    TABLE.shot_id == ARGS['shot'])
