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

from __future__ import print_function, absolute_import
from qshot.qsix import basestring, long, unicode

__all__ = ['find', 'find_one', 'repr_']

import time
import datetime as _dt
import warnings
from qshot.sql import SQA_2
from qshot.sql._sqlalchemy_imports import BinaryExpression
from qshot.core.exceptions import (
	ArgumentError, FilterError, FindOneError, QueryRefactorError
)

import qshot as _qshot
from qshot import loggers as _loggers
from qshot import constants as c
import qshot.sql.model as m
from ._all import REFACTOR
from . import query as _api_query
from . import cache as api_cache
from . import config

_log = _loggers.getLogger(__name__)
NULL = _qshot.NULL


def find_one(entity_type, *args, **kwargs):
	# type: (Any) -> entitylist.Entity
	"""Returns a single ``Entity`` matching filters. Raises ``qshot.exc.FindOneError``
	if no records, or more than one record, is found in database"""
	entitylist = _fnd(entity_type, *args, **kwargs)
	if len(entitylist)==0:
		raise FindOneError('Found no matching %ss' % entity_type.lower())
	if len(entitylist)>1:
		raise FindOneError('Found %i matching %ss'\
		                   % (len(entitylist), entity_type.lower()))
	return entitylist[0]

def _gui_find_one(*args, **kwargs):
	# type: (Any) -> list[dict]
	"""Route all queries from Qshot gui through here, to simplify debugging"""
	kwargs.pop('map_entity', None)
	return _gui_find_one(map_entity=False, *args, **kwargs)


def _fnd(entity_type,
         magic         = None,
         fancyfilters  = None,
         conditions    = None,
         text_search   = '',
         qq_linked     = None,
         expressions   = None,
         include_ids_2021 = None,

         columns        = None,
         qq_group_by    = None,
         order_by       = None,
         project        = NULL,

         load_id        = None,
         extract_thumbnails = None,
         caller         = 'api.find',
         query_name     = '',
         secret         = '',
         map_entity     = None,
         include_retired= False,
         add_custom_columns = False,
         use_api2       = None,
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
	if kwargs.get('qq_order_by'):
		assert not order_by
		order_by = kwargs.pop('qq_order_by')

	if use_api2 or (use_api2 is not False and config.USE_API2):
		api2_strip_args = (
			'include_ids', 'custom_filters', 'precommit', 'kwargs', 'use_api2',
			'joinedload', 'extract_thumbnails', 'column_names', 'api2_strip_args'
		)
		ARGS = {k: v for k, v in locals().copy().items() if k not in api2_strip_args}
		ARGS.update({k: v for k, v in kwargs.items() if k not in api2_strip_args})
		#ARGS['map_entity'] = False
		from qshot.api2.find import find2
		return find2(**ARGS)

	_loggers.shortenedLog(
		_log, _loggers.DEBUG, 'FIND %s, %s, %s, %s',
		(entity_type, magic, fancyfilters, conditions),
	)

	if map_entity is None:
		map_entity = _qshot._QGRID_ENTITY
	# ....................................................

	# Deprecating a whole lot of arguments to this function. Just need to wait a while
	for x in ('precommit', 'asset', 'shot', 'sequences',
	          'custom_filters', 'joinedload', 'retired'):
		if x in kwargs:
			_qshot.RAISE_HELL('Deprecated argument to api.find(): %s' % x)
	del x
	# lazy bastard - remove these args once we know it's safe
	custom_filters = kwargs.get('custom_filters')
	joinedload = kwargs.get('joinedload') # lazy bastard - remove this arg once we know it's safe

	if not REFACTOR['expressions_as_args']:
		# f18: Deprecated passing SqlA expressions as positional args. Too much magic
		for v in locals().copy().values():
			if ('BinaryExpression' in str(type(v))
				or 'BooleanClauseList' in str(type(v))):
				_qshot.exc.ArgumentError(
					'SqlAlchemy expresions must be passed in list,'
					' not as positional arguments'
				)
	tm = time.time()
	if 'operator' in kwargs:
		# conditions dict have been passed wrongly somewhere upstairs
		assert 'operator' not in conditions
		conditions = {
		    'conditions': conditions,
		    'operator': kwargs.pop('operator')
		    }

	magic, expressions, qq_linked, custom_filters = \
	    _check_arguments(magic, expressions, qq_linked, custom_filters, kwargs)
	if not fancyfilters and 'filters' in kwargs:
		fancyfilters = kwargs.pop('filters')
	expressions, fancyfilters, conditions, text_search, include_ids_2021 = \
        _resolve_magic_argument(magic, expressions, fancyfilters, conditions, text_search)

	if conditions and fancyfilters:
		raise Exception('conditions and fancyfilters')

	if conditions and isinstance(conditions['conditions'], dict):
		# Sanitize - condition dict with another condition dict inside
		# should maybe move this to query, or have a cleanup conditions function
		# Shut up, amateur. Conditions should have their own class that do all validation and cleaning
		conditions = conditions['conditions']
		assert 'conditions' in conditions

	if conditions and list(conditions.keys()) == ['conditions']:
		# Move to Query - no, let's have a cleanup conditions function
		conditions['operator'] = 'all'

	if project in (_qshot._NO_VALUE, 0, -1, ''):
		raise ArgumentError('project')
	elif (entity_type!='Skattefunn'
		  and project
		  and project not in ('NO_PROJECT', 'qvisten_assets', 'all_versions',
							  'qvisten_characters', 'qvisten_stopmotion')):
		# Add the project argument to filters or conditions. Note that if neither
		# is passed, this will create a condition with the project filter added.
		# It may also fire off a database query - if user is passing project name
		# and project doesn't exist in ProjectCache
		conditions, fancyfilters, project = \
		    _inject_project_condition_or_filterfucker(project, conditions, fancyfilters)

	if include_ids_2021:
		# Force including matching records regardless of what results filters/conditions will yield
		if fancyfilters:
			conditions = {
				'operator': 'any',
				'conditions': [
					['id', 'is', include_ids_2021],
					{
						'operator': 'all',
						'conditions': [
							fancyfilters
							]
					}
				]
			}
			fancyfilters = None
		else:
			conditions = {
				'operator': 'any',
				'conditions': [
					['id', 'is', include_ids_2021],
					conditions,
				]}

	initial_args = locals().copy()
	initial_args = _sanitize_find_arguments(initial_args)

	if entity_type not in m.TABLES:
		raise _qshot.exc.SchemaError('Unknown entity/table type: %s' % entity_type)
	TABLE = m.TABLES[entity_type]

	ARGS = {}
	for k, v in initial_args.items():
		if k in ('entity_type', 'kwargs', 'use_api2'):
			continue
		elif v == NULL: # 2014-06-22 exclude NULL args immediately
			continue
		elif isinstance(v, BinaryExpression):
			expressions.append(v)
		else:
			ARGS[k] = v
	ARGS.update(kwargs)

	QUERY_ARGS = {}
	for k in ('conditions', 'text_search', 'fancyfilters', 'add_custom_columns',
	          'columns', 'qq_group_by', 'order_by', 'caller', 'query_name',
	          'project', 'expressions', 'qq_linked', 'map_entity', 'include_retired'):
		if k in ARGS:
			QUERY_ARGS[k] = ARGS.pop(k)

	if entity_type == 'Task':
		# TASK SPECIFIC sanity check
		_filter_tasks_by_linked_entity(ARGS, QUERY_ARGS, TABLE)

	if REFACTOR['raise_on_unknown_kwargs']: # default True
		# f18 debug - Make sure we know what args are used by find(), and passed
		#             to _make_binary_expressions_from_keyword_args
		column_kwargs = _raise_on_unknown_kwargs(ARGS, TABLE, k, v)
	else:
		column_kwargs = ARGS

	if REFACTOR['keywords_to_expressions']: # default True
		# f1: Resolve kwargs -ie find(code='blargh')
		_make_binary_expressions_from_keyword_args(column_kwargs, TABLE, QUERY_ARGS, entity_type)
	elif column_kwargs:
		_qshot.RAISE_HELL('Unknown columns: %s' % ','.join(column_kwargs))

	# --------------------------------------------------------------------------
	queryset = _api_query.QuerySet(entity_type,
	                               secret_argument='this comes from find.do_query',
								   **QUERY_ARGS)

	# --------------------------------------------------------------------------
	if entity_type == 'Task' and ARGS.get(c.t_dates):
		# TASK SPECIFIC, though not really - refactor to work w other date columns
		# This shouldnt happen here
		from . import query_condition
		date_query = query_condition.DateQuery(queryset.query, ARGS[c.t_dates])
		date_query.print_query()
		queryset.query = date_query.query

	# Return EntityList
	from . import entitylist # avoid circular import
	queryresult_class = entitylist._get_class(entity_type)
	result = queryresult_class(
		queryset, initial_args, columns,
		load_id, extract_thumbnails,
		map_entity=map_entity
	)

	if add_custom_columns and entity_type in m._HAS_CUSTOM_COLUMNS:
		c.CUSTOM_COLUMNS
		result.fetch_custom_columns()
	return result

def _raise_on_unknown_kwargs(ARGS, TABLE, k, v):
	"""Ugly debug/refactor stupidity"""
	allow_args = ['tm', 'magic', 'secret', 'load_id', 'extract_thumbnails',
	              'goddamn_linked_task_hack','query_magic', 'include_ids',
	              '_secret_arg', 'x', 'v', 'QUERY_ARGS', 'include_ids_2021',
				  'gui_query', 'add_custom_colums', 'custom_filters', 'joinedload' ]
	column_kwargs = dict((k,v) for k, v in ARGS.items() if k not in allow_args)

	for k, v in column_kwargs.items():
		tname = TABLE.__name__
		if (tname,k) not in [('Task',c.t_dates)]:
			if k not in TABLE.columns():
				_qshot.RAISE_HELL("No column named '%s.%s'" % (tname,k))
	return column_kwargs

def find(*args, **kwargs):
	# The public function is `find`, but internally we use `_fnd`.
	# This is to make it easier to locate usages in the code, since `find`
	# is a farly standard word.
	##_qshot.RAISE_HELL('api.find') make a config for this!
	return _fnd(*args, **kwargs)

def _check_arguments(magic, expressions, qq_linked, custom_filters, kwargs):
	# f18: Deprecated passing SqlA expressions as positional args. Too much magic
	if 'expression' in kwargs:
		raise _qshot.exc.ArgumentError("'expressions', not 'expression'")
	elif expressions is None:
		expressions = []
	elif not isinstance(expressions, (list,tuple)):
		raise TypeError("'expressions' must be list")
	# /f18
	for x in ('group_by','linked','column_names'):
		if x in kwargs:
			raise QueryRefactorError(x)

	# The first argument to ``find`` can be, filter, condition, an SqlAlchemy
	# binary expression, etc - so figure out what it is, and set the other
	# filter arguments accordingly.
	if isinstance(magic, dict):
		if 'linked' in magic:
			raise QueryRefactorError('linked')
		if qq_linked and 'qq_linked' in magic:
			raise QueryRefactorError('linked')

		# sometimes first argument is a dict with {'qq_linked':..., 'conditions':...}
		qq_linked = qq_linked or magic.pop('qq_linked', None)

		if custom_filters and 'custom_filters' in magic:
			raise FilterError('custom_filters')
		custom_filters = custom_filters or magic.pop('custom_filters', None)
	return magic, expressions, qq_linked, custom_filters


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

	if 'BinaryExpression' in str(magic): # f18, deprecated. Will be caught upstairs
		expressions.append(magic)

	elif 'BooleanClauseList' in str(type(magic)): # f18, deprecated. Will be caught upstairs
		expressions.append(magic)

	elif isinstance(magic, (int, long)):
		if fancyfilters or conditions or text_search:
			raise ArgumentError('cannot pass fancyfilters, conditions, text_search when first argument is id')
		return ['id','is',magic], None, None, None

	elif isinstance(magic, dict):
		text_search = magic.pop('text_search', None)
		if 'conditions' in magic and ('operator' in magic or len(magic)==1):
			# magic is a single condition
			conditions = {'conditions': magic.pop('conditions'),
			              'operator': magic.pop('operator','all')}
		else:
			conditions = magic.pop('conditions', None)
		fancyfilters = magic.pop('fancyfilters', None)

		if any([x not in ('uuid', 'url') for x in magic.keys()]):
			if not any([expressions, fancyfilters, conditions, text_search]):
				msg = ('Unable to extract text_search, conditions'
				       ' or fancyfilters from first positional argument')
				_qshot.RAISE_HELL(msg)
		include_ids_2021 = magic.pop('include_ids_2021', None)

	elif isinstance(magic, list):
		fancyfilters = magic
		include_ids_2021 = None

	return expressions, fancyfilters, conditions, text_search, include_ids_2021

def _gui_find(*args, **kwargs):
	"""Route all queries from Qshot gui through here, to simplify debugging"""
	kwargs.pop('map_entity', None)
	return _fnd(map_entity = False,
				add_custom_columns = (
					kwargs.pop('add_custom_columns', True)
					and not kwargs.get('columns')
					and not kwargs.get('qq_group_by')
				),
				*args, **kwargs)

def _gui_find_one(*args, **kwargs):
	"""Route all queries from Qshot gui through here, to simplify debugging"""
	#if 'map_entity' in kwargs:
	#	raise _qshot.ArgumentError('Cannot pass map_entity to _gui_find')
	kwargs.pop('map_entity', None)
	return find_one(gui_query=True, *args, **kwargs)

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
		if v==NULL:
			args.pop(k)

	if args['fancyfilters']:
		from . import query_condition
		# Todo: Merge this with query_condition._check_comparision_argument

		# f18: fix_un_nested_filters
		#      Fix wrongly formatted single filters - ie ['a','is',1] > [['a','is',1]]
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


def _inject_project_condition_or_filterfucker(project, conditions, fancyfilters):
	"""
	Add the project argument to filters or conditions. Note that if neither is
	passed, this will create a condition with the project filter added. It
	may also fire off a databasse query, if user is passing project name and
	project doesn't exist in ProjectCache."""
	from . import cache
	if project == 'NO_PROJECT':
		# Dirty gui hack, just pretend that everything is okay
		return conditions, fancyfilters, project

	from .entitylist import Entity
	if not isinstance(project, Entity):
		project = api_cache.ProjectCache.get(project)
	if not project:
		raise FilterError('project')

	project_condition = {'operator': 'all',
	                     'conditions': [['project_id', 'is', project['id']]]}
	if conditions:
		if conditions.get('operator', 'all') == 'all':
			conditions['conditions'].append(project_condition)
		else:
			conditions = {'operator': 'all',
			              'conditions': [project_condition,
			                             conditions]}
	elif fancyfilters:
		fancyfilters = _api_query.validate_fancyfilters(fancyfilters)
		for ff in fancyfilters:
			if ff[0] == 'project_id':
				if ff[2] != project['id']:
					raise FilterError('passing different project_id values in project argument and fancyfilters argument')
				else:
					return conditions, fancyfilters, project
		fancyfilters.append(['project_id', 'is', project['id']])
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
		if value != NULL:
			if k == 'project':
				raise DeprecationWarning('project')
				#import query_helpers as _qh
				#project_id = _qh.resolve_project_argument(v)
				#QUERY_ARGS['expressions'].append(TABLE.project_id==project_id)
			elif not (entity_type == 'Task' and k in ('asset', 'shot', 'project')):
				if isinstance(ARGS[k], (list,tuple,set)):
					# what the hell is this then
					ARGS.pop(k)
					_log.info('Add binary expression: %s=%s' % (k, value))
					QUERY_ARGS['expressions'].append(getattr(TABLE, k).in_(value))
				else:
					# this part can be nicely extracted
					instrumented_attribute = getattr(TABLE, k)
					value = ARGS.pop(k)
					if value in (None,'$NULL', ''):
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
						_log.info('Add NULL binary expression: %s=%s' % (k, value))
						QUERY_ARGS['expressions'].append(
						    m.or_(instrumented_attribute==None,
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



def repr_(entity):
	text = u"%s(code='%s', id=%s)" \
			  % (entity['entity_type'], entity['code'][:20], entity['id'])
	return text
