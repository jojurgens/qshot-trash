from __future__ import print_function, absolute_import
from qshot.qsix import basestring

import os
import warnings
import qshot
from qshot.core.exceptions import QueryRefactorError
from qshot import constants as c
from ._base import _REFACTOR
from ._base import Operators as op
ALL, ANY, IS, IS_NOT, CONDITIONS, FILTER_OPERATOR = (
	op.ALL, op.ANY, op.IS, op.IS_NOT, op.CONDITIONS, op.FILTER_OPERATOR
)

PRINT = False

from ._base import Operators as op
ALL, ANY, IS, IS_NOT, CONDITIONS, FILTER_OPERATOR = (
	op.ALL, op.ANY, op.IS, op.IS_NOT, op.CONDITIONS, op.FILTER_OPERATOR
)

def validate_fancyfilters(fancyfilters):# move to find - 3.5filters
	"""
	FixMe: Merge
	    find__sanitize_find_arguments
	    _check_comparision_argument
	    _validate_sub_condition
		validate_fancyfilters
		probably more
	"""
	if fancyfilters is None: # pragma: no cover
		return []
	if len(fancyfilters)==3 \
	   and isinstance(fancyfilters[0], basestring) and isinstance(fancyfilters[1], basestring):
		fancyfilters = [fancyfilters]
	if not isinstance(fancyfilters, list): # pragma: no cover
		raise TypeError('fancyfilters argument must be a list')
	return fancyfilters


"""
filtered_filters = []
for entry in args['fancyfilters']:
	if not isinstance(entry, (list, tuple)): # FixMe 2018
		raise qshot.exc.FilterError("All members of 'filters' must be lists")

	query_condition._check_comparision_argument(entry[1])

	if len (entry) == 4:
		if  entry[3].get('enable', True):
			# Added ability to pass a dict with config settings - currently just `enable`
			# as an optional fourth element in filter list entry.
			# We need this in Retool, and it might be quite useful in any case
			filtered_filters.append(entry[:3])
	elif not len(entry)==3:
		raise qshot.exc.FilterError("'filters' entry has wrong length")
	else:
		filtered_filters.append(entry)
	args['fancyfilters'] = filtered_filters
"""

def find__check_map_entity(map_entity, entity_type, query_name): # 2019
	if map_entity==qshot.constants.DONT_MAP_ENTITY:
		# This should always be False when call originates from gui
		map_entity = False
	elif map_entity is None:
		map_entity = True

	if (map_entity and getattr(qshot, '_RUNNING_GUI', None)
	    and not getattr(qshot, '_RUNNING_QLOAD_FILTHY_MAP_ENTITY_HACK', None)
		and query_name not in (
			'ProjectCache2._fetch', 'get_taskgroups_with_filters', 'fetch_taskworks_pivot',
			'fetch_raw_taskworks'
			)):
		qshot.RAISE_HELL('map_entity is True, but running gui')

	return map_entity

def find__ugly_debug(**kwargs): # 3.5filters
	# Enable this when debugging gui:
	gui_query = kwargs.pop('gui_query', None)
	if not gui_query and getattr(qshot, '_RUNNING_GUI', None):
		if kwargs['map_entity'] not in (False, qshot.constants.DONT_MAP_ENTITY):
			qshot.RAISE_HELL('should have been gui query')

	# Deprecating a whole lot of arguments to this function. Just need to wait a while
	for x in ('asset', 'shot', 'sequences',
	          'retired', 'linked','column_names'):
		if x in kwargs:
			qshot.RAISE_HELL(x)

	# f18: Deprecated passing SqlA expressions as positional args. Too much magic
	for v in kwargs.values():
		if ('BinaryExpression' in str(type(v)) or 'BooleanClauseList' in str(type(v))):
			raise qshot.exc.ArgumentError(
				'SqlAlchemy expressions must be passed in list, not as positional arguments')

def find__sanitize_find_arguments(args):
	"""
	FixMe: Merge
	    find__sanitize_find_arguments
	    _check_comparision_argument
	    _validate_sub_condition
		validate_fancyfilters
		probably more
	"""
	for k, v in args.copy().items():
		if v == -1:
			raise ArgumentError('-1')
		if v != qshot.NULL:
			args[k] = v

	if args['fancyfilters']:
		from . import query_condition
		# Todo: Merge this with query_condition._check_comparision_argument

		# f18: fix_un_nested_filters
		#      Fix wrongly formatted single filters - ie ['a','is',1] > [['a','is',1]]
		if (len(args['fancyfilters'])==3
		    and isinstance(args['fancyfilters'][0],basestring)
		    and isinstance(args['fancyfilters'][1],basestring)):
			if _REFACTOR.fix_un_nested_filters:# default True
				args['fancyfilters'] = [args['fancyfilters']]
				qshot.RAISE_HELL('filters should be a list of lists')
			else:
				raise qshot.exc.FilterError('fix_un_nested_filters')

		for entry in args['fancyfilters']:
			if not isinstance(entry, (list, tuple)): # FixMe 2018
				raise qshot.exc.FilterError("All members of 'filters' must be lists")
			if not len(entry)==3:
				raise qshot.exc.FilterError("'filters' entry has wrong length")
			query_condition._check_comparision_argument(entry[1])
	return args

def find__raise_on_unknown_kwargs(ARGS, TABLE, k, v): # 3.5filters
	"""Ugly debug/refactor stupidity"""
	allow_args = ['magic', 'QUERY_ARGS', 'secret', 'tm',
	              'load_id', 'table', 'include_ids_2021',
				  'k', 'timing']
	column_kwargs = dict((k,v) for k, v in ARGS.items() if k not in allow_args)

	for k, v in column_kwargs.items():
		tname = TABLE.__name__
		if (tname, k) not in [('Task', c.t_dates)]:
			if k not in TABLE.columns():
				qshot.RAISE_HELL("No column named '%s.%s'" % (tname,k))
	return column_kwargs


def _validate_query_args(
	_initial_args, # type: dict
	kwargs,        # type: dict
	conditions,    # type: dict | None
	fancyfilters,  # type: list | None
	query_name,    # type: str
	expressions    # type: list | None
	):
	"""
	Run various type checks and assert that no deprecated args are passed
	"""
	if getattr(qshot, '_RUNNING_GUI', None) and not query_name:
		# Trying to figure out what arguments are actually still in use - and where,
		# so deal with it if `query_name` is unknown.
		qshot._BREAKPOINT

	for k, v in locals().copy().items():
		if v in (qshot._NO_VALUE, qshot.NULL, -1):
			raise QueryRefactorError('qshot._NO_VALUE')

	for x in (
		'linked', 'column_names', 'group_by', 'order_by', 'qq_order_by',
		'columns', 'secret_argument', 'project', 'retired'
		):
		# deprecated crap
		if x in kwargs:
			raise QueryRefactorError(x)

	_loadProgressively = 'q::GridLoader._loadProgressively PISS'
	add_master_version_to_shot = 'PISS q::reader.add_master_version_to_shot'
	"""
	if expressions and not os.getenv('RUNNING_UNITTEST'):
		# this happens when find() is called with keyword arguments for filters
		# will be refactored so that we convert such args to filter clauses,
		# so this is just to keep track of things
		if ('q::GridLoader._loadProgressively' not in query_name
		   and query_name not in (
			   'q::GridLoader.load Project > api.project.find_project',
			   'qload.requests.find_one'
		   )):
			qshot.RAISE_HELL("QueryRefactorError('expressions')")
	"""

from ._base import Operators as op
ALL, ANY, IS, IS_NOT, CONDITIONS, FILTER_OPERATOR = (
	ALL, ANY, IS, IS_NOT, CONDITIONS, FILTER_OPERATOR
)


def warny_warn(message):
	if os.getenv('RUNNING_UNITTEST'):
		raise Exception(message)
	else:
		warnings.warn(message)
		qshot.RAISE_HELL(message)


def cleanup_and_validate_conditions(condition):
	operator = FILTER_OPERATOR
	if operator not in condition:
		# Silently add default operator to condition
		condition[operator] = ALL

	elif condition[operator] == 'and':
		# just fix quietly in 3x - more strict in 4x
		# warny_warn("filter_operator should be 'all', not 'and': %s" % condition)
		condition[operator] = ALL

	elif condition[operator] == 'or':
		# just fix quietly in 3x - more strict in 4x
		# warny_warn("filter_operator should be 'all', not 'and': %s" % condition)
		condition[operator] = ANY

	elif condition[operator] not in (ALL, ANY):
		raise qshot.exc.FilterError(
			"filter_operator is '%s' - must be '%s' or '%s'"
			% (condition[operator], ALL, ANY)
		)
	_validate_sub_condition(condition[CONDITIONS])
	#return condition

def _validate_sub_condition(condition):  # type: (dict) -> dict
	"""
	FixMe: Merge
	    find__sanitize_find_arguments
	    _check_comparision_argument
	    _validate_sub_condition
		validate_fancyfilters
		probably more
	"""
	if isinstance(condition, list):
		for x in condition:
			if (
				isinstance(x, list)
				and isinstance(x[0], basestring)
				and isinstance(x[1], basestring)
			):
				if x[1] not in op._operators:
					qshot.RAISE_HELL(
						"filter operator is '%s' - must be one of %s"
						% (', '.join(op._operators))
					)
			else:
				_validate_sub_condition(x)
		return

"""
def __asset_library_hack(self, conditions):
	cleaned = []
	for cond in conditions[CONDITIONS]:
		if cond != {'operator': 'all', 'conditions': [['project_id', 'is', 0]]}\
	       and cond != {'operator': 'all', 'conditions': [['id', 'is', []]]}:
			cleaned.append(cond)
	if cleaned:
		conditions['conditions']

def __merge_fancyfilters_w_conditions(conditions, fancyfilters):# move to find
	if fancyfilters: # 2015-10-04
		if not isinstance(fancyfilters[0], list):
			fancyfilters = [fancyfilters]
		if conditions:
			if conditions['operator'] == 'all':
				conditions['conditions'].extend(fancyfilters)
				conditions['conditions'] = list(set(conditions['conditions']))
			else:
				raise qshot.exc.FilterError(("Cannot pass filters when also passing "
				                         "condition group where operator is 'any'"))
		else:
			conditions = {'operator': 'all', 'conditions': fancyfilters}
	return conditions

def __defer_hack(self, entity_type, project, query_name):
	if not any([query_name.startswith(x) for x in ('q::task.sidebar.BuildBoxQuery',
                                                   'q::GridLoader.load Task')]):
		raise RuntimeError('_defer_hack')
	# UNDEFER HACK 2016-03-14
	# simply add deferred columns here as needed. This will be made config'able

	if entity_type != 'Shot':
		return [], []

	if not project:
		#print 'Warning: No project specified. cannot apply project specific query settings'
		return [], []

	defer, undefer = [], []

	projectname = ''
	if isinstance(project, basestring):
		projectname = project
	else:
		projectname = project['code']
	if projectname == 'solan2':
		undefer = 'cut_data'

	return defer, undefer
"""

def ugly_args__order_by(order_by, kwargs):
	if qshot.__version__.startswith('4'):
		if order_by and kwargs.get('qq_order_by'):
			raise Exception('order_by/qq_order_by')
		if order_by and getattr(qshot, '_RUNNING_GUI', None):
			qshot.RAISE_HELL('order_by')
	return kwargs.pop('qq_order_by', None) or order_by

def ugly_args__group_by(group_by, kwargs):
	if group_by and kwargs.get('qq_group_by'):
		raise Exception('group_by/qq_group_by')
		qshot.RAISE_HELL('group_by')
	return kwargs.pop('qq_group_by', None) or group_by

def ugly_args__columns(columns, kwargs):
	if columns and kwargs.get('qq_columns'):
		raise Exception('columns/qq_columns')
		qshot.RAISE_HELL('columns')
	return kwargs.pop('qq_columns', None) or columns