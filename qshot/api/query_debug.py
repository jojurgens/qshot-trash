from __future__ import print_function, absolute_import
from qshot.qsix import basestring

import os
import pprint
import warnings
import qshot
from qshot.config.debug2 import PRINT_CALLS
from qshot.core.exceptions import QueryRefactorError

PRINT = False

def check_initial_args(entity_type = '',
                       conditions = None,
                       fancyfilters = None,
                       expressions = None,
                       project = None,
                       columns = None,
                       qq_linked = None,
                       order_by = None,
                       caller = None,
                       query_name = '',
                       print_query = False,
                       secret_argument = None,
                       text_search = '',
                       **kwargs):
	"""
	Trying to figure out what arguments are actually still in use - and where,
	so just raise an exception if `query_name` is unknown.
	"""
	for k, v in locals().copy().items():
		if v in (qshot._NO_VALUE, -1):
			raise QueryRefactorError('qshot._NO_VALUE')

	if expressions and not os.getenv('RUNNING_UNITTEST')\
	   and 'q::GridLoader._loadProgressively' not in query_name :
		raise QueryRefactorError('expressions')

	if project and not os.getenv('RUNNING_UNITTEST')\
       and 'q::GridLoader._loadProgressively' not in query_name\
       and query_name not in ('q::reader.add_master_version_to_shot',):
		raise QueryRefactorError('project')
	if text_search:
		raise QueryRefactorError('text_search')
	for depr in ('custom_filters','include_ids','joinedload','precommit','lazyload',
	            'query_magic','columns'):
		if depr in kwargs:
			raise QueryRefactorError('deprecated argument: %s' % depr)

	if columns and query_name not in ('q::reader.add_master_version_to_shot',):
		raise QueryRefactorError('columns')
	if qq_linked and not os.getenv('RUNNING_UNITTEST')\
       and 'q::GridLoader._loadProgressively' not in query_name:
		raise QueryRefactorError('qq_linked')
	if order_by and query_name not in ('q::_fetch_one_to_many',):
		raise QueryRefactorError('order_by')

def check_initial_args_OLD(entity_type = '',
                           conditions = None,
                           fancyfilters = None,
                           expressions = None,
                           include_ids = None,
                           text_search = None,
                           custom_filters = None,
                           project = None,

                           columns = None,
                           joinedload = None,
                           lazyload = None,
                           qq_linked = None,
                           goddamn_linked_task_hack = False,
                           qq_group_by = None,
                           order_by = None,

                           caller = None,
                           query_name = '',
                           print_query = False,
                           secret_argument = None,

                           query_magic = None,
                           **kwargs):
	"""
	Trying to figure out what arguments are actually still in use - and where,
	so just raise an exception if `query_name` is unknown.
	"""
	for k, v in locals().copy().items():
		if v in (qshot._NO_VALUE, -1):
			raise RuntimeError('qshot._NO_VALUE')

	if expressions and not os.getenv('RUNNING_UNITTEST')\
	   and 'q::GridLoader._loadProgressively' not in query_name :
		raise RuntimeError('expressions')

	if project and not os.getenv('RUNNING_UNITTEST')\
       and 'q::GridLoader._loadProgressively' not in query_name\
       and query_name not in ('q::reader.add_master_version_to_shot',):
		raise RuntimeError('project')

	if custom_filters:
		raise RuntimeError('custom_filters')
	if include_ids:
		raise RuntimeError('include_ids')
	if joinedload:
		raise RuntimeError('joinedload')
	if 'precommit' in kwargs:
		raise RuntimeError('precommit')
	if lazyload:
		raise RuntimeError('lazyload')
	if text_search:
		raise RuntimeError('text_search')
	if columns and query_name not in ('q::reader.add_master_version_to_shot',):
		raise RuntimeError('columns')
	if qq_linked and not os.getenv('RUNNING_UNITTEST')\
       and 'q::GridLoader._loadProgressively' not in query_name:
		raise RuntimeError('qq_linked')
	if goddamn_linked_task_hack:
		raise RuntimeError('goddamn_linked_task_hack')
	if qq_group_by:
		raise RuntimeError('qq_group_by')
	if order_by and query_name not in ('q::_fetch_one_to_many',):
		raise RuntimeError('order_by')
	if query_magic:
		raise RuntimeError('query_magic')


from ._base import Operators as op
ALL, ANY, IS, IS_NOT, CONDITIONS, FILTER_OPERATOR = (
	op.ALL, op.ANY, op.IS, op.IS_NOT, op.CONDITIONS, op.FILTER_OPERATOR
)

def validate_fancyfilters(fancyfilters):# move to find - 3.5filters
	if fancyfilters is None: # pragma: no cover
		return []
	if len(fancyfilters)==3 \
	   and isinstance(fancyfilters[0], basestring) and isinstance(fancyfilters[1], basestring):
		fancyfilters = [fancyfilters]
	if not isinstance(fancyfilters, list): # pragma: no cover
		raise TypeError('fancyfilters argument must be a list')
	return fancyfilters

def warny_warn(message):
	if os.getenv('RUNNING_UNITTEST'):
		raise Exception(message)
	else:
		warnings.warn(message)
		qshot.RAISE_HELL(message)


def cleanup_and_validate_conditions(condition):
	operator = op.FILTER_OPERATOR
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


def debug_query_arguments_stupidity(kwargs, secret_argument, query_name,
                                    entity_type, conditions, fancyfilters, columns):
	for x in ('linked', 'column_names', 'group_by'):
			if x in kwargs:
				raise QueryRefactorError(x)
	if secret_argument not in ('this comes from find.do_query',
							   'fm_hours',
							   'findVersions_filterShotTasks'):
		#raise QueryRefactorError('QuerySet')
		pass

	# query_name is used for debug and refactor, to identify all usage of this class
	if not any([query_name.startswith(x) for x in ('q::GridLoader._loadProgressively',
	                                               'q::GridLoader.load',
	                                               'q::task.sidebar.BuildBoxQuery')])\
	   and query_name not in ('q::readers.load_takes',
	                          'q::readers.load_takes>versions',
	                          'q::user.LoadManager.load',
	                          'q::task.sidebar.BuildBoxQuery',
	                          'q::entgridload2.DataLoader',
	                          'q::reader.add_master_version_to_shot',
	                          'q::load_takes'):
		if qshot.debug.EXCEPTIONS['api'] and not os.getenv('RUNNING_UNITTEST'):
			raise qshot.exc.ArgumentError('missing query_name argument (%s)' % entity_type)

	if conditions in (qshot._NO_VALUE, -1) or fancyfilters in (qshot._NO_VALUE, -1):
		raise qshot.exc.ArgumentError('conditions/fancyfilters')

	if conditions:
		if not isinstance(conditions, (list, tuple, dict)):
			raise TypeError('conditions (expected list or dict)')
		if fancyfilters:
			raise Exception('Cannot pass both types of conditions')


def validate_project_argument(project, entity_type, query_name, CLS):
	"""
	We may want to modify query based on which project it is being done on,
	mainly to defer/undefer extra columns, but this requires that project is
	specified when calling find/Query. This is a godawful hack and
	will most definitively be improved.
	"""
	if not os.getenv('RUNNING_UNITTEST') \
	   and not project \
       and entity_type not in ('Project','Note','Task',qshot.constants.GALLERY) \
       and 'project_id' in CLS.columns() \
	   and not any([query_name.startswith(x) for x in ('q::GridLoader._loadProgressively',)])\
       and query_name not in ('q::reader.add_latest_version_to_shot',
                              'q::fetch_many_to_many',
                              'q::fetch_children',
                              'q::_fetch_one_to_many',
                              'q::TakeList._fetch_one_to_many_2',
                              'q::readers.load_takes',
                              'q::readers.load_takes>versions',
                              ):
		if qshot.debug.EXCEPTIONS['api']:
			raise RuntimeError('project is None')
		##if qshot.DEV in __file__:
		##	raise qshot.exc.QueryRefactorError('project is None')
		##else:
		##if qshot.debug.WARNINGS['api']:
		##	print 'Warning: Project not specified in query'


def print_at_beginning(**kw):
	if PRINT or kw['print_query'] or PRINT_CALLS['api.query/args']:
		print('=' * 80)
		print('# qshot.api.QuerySet - query_name:', kw['query_name'])
		kw.update(kw.pop('kwargs'))
		#prnt = dict((k,v) for k,v in kw.items() if v is not None)
		prnt = kw['conditions']
		print('QuerySet(**%s)' %  pprint.pformat(prnt))


def print_at_end(query):
	if PRINT or query.args['print_query']\
       or PRINT_CALLS['api.query/args']:
		#or self._args['query_name']=='q::GridLoader.load Task':
		print(('-'*80) + '# 03ldkd')
		print(__file__.replace('.pyc','.py') + ' # e30e4j')
		query.print_query()
		print('-'*80)



def __asset_library_hack(self, conditions):
	cleaned = []
	for cond in conditions['conditions']:
		if cond != {'operator': 'all', 'conditions': [['project_id', 'is', 0]]}\
	       and cond != {'operator': 'and', 'conditions': [['id', 'is', []]]}:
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
