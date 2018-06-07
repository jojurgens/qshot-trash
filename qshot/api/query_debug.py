import os
import pprint
import qshot
from qshot.loggers import print_calls
from _base import QueryRefactorError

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
	for k, v in locals().items():
		if v in (qshot.NO_VALUE, qshot.NO_VALUE_WHY, -1):
			raise QueryRefactorError('qshot.NO_VALUE')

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
	for k, v in locals().items():
		if v in (qshot.NO_VALUE, qshot.NO_VALUE_WHY, -1):
			raise RuntimeError('qshot.NO_VALUE')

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



def debug_query_arguments_stupidity(kwargs, secret_argument, query_name,
                                     entity_type, conditions, fancyfilters, columns):
	for x in ('linked', 'column_names', 'group_by'):
			if x in kwargs:
				raise QueryRefactorError(x)
	if secret_argument != 'this comes from find.do_query':
		raise QueryRefactorError('QuerySet')

	# query_name is used for debug and refactor, to identify all usage of this class
	if not any([query_name.startswith(x) for x in ('q::GridLoader._loadProgressively',
	                                               'q::GridLoader.load',
	                                               'q::task.sidebar.BuildBoxQuery')])\
	   and query_name not in ('q::reader2.load_takes',
	                          'q::reader2.load_takes>versions',
	                          'q::user.LoadManager.load',
	                          'q::task.sidebar.BuildBoxQuery',
	                          'q::entgridload2.DataLoader',
	                          'q::reader.add_master_version_to_shot',
	                          'q::load_takes'):
		if qshot.debug.WARNINGS['api']:
			print 'Warning: missing query_name argument (%s)' % entity_type

		if qshot.debug.EXCEPTIONS['api'] and not os.getenv('RUNNING_UNITTEST'):
			raise qshot.ArgumentError('missing query_name argument (%s)' % entity_type)

	if conditions in (qshot.NO_VALUE, -1) or fancyfilters in (qshot.NO_VALUE, -1):
		raise qshot.ArgumentError('conditions/fancyfilters')

	if columns:
		# breakpoint 2018-06-06
		if not any([query_name.startswith(x) for x in ('q::task.sidebar.BuildBoxQuery',)])\
		and query_name not in ('q::task.sidebar.BuildBoxQuery',
		                       'q::tripletex',
	                          'q::reader.add_master_version_to_shot',
	                          'q::reader2.load_takes>versions'):
			# BuildBoxQuery example: [m.func.count(m.Task.status), m.Task.status]
			# add_master_version_to_shot - the main version columns
			qshot.RAISE_HELL('columns')
		if not any([query_name.startswith(x) for x in ('q::task.sidebar.BuildBoxQuery',)])\
		   and query_name not in ('q::task.sidebar.BuildBoxQuery',
		                          'x::tripletex',
		                          'q::reader.add_master_version_to_shot',
		                          'q::reader2.load_takes>versions'):
			qshot.RAISE_HELL('columns')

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
       and query_name not in ('q::add_master_version_to_shot',
                              'q::fetch_many_to_many',
                              'q::fetch_children',
                              'q::_fetch_one_to_many',
                              'q::TakeList._fetch_one_to_many_2',
                              'q::reader2.load_takes',
                              'q::reader2.load_takes>versions',
                              ):
		if qshot.debug.EXCEPTIONS['api']:
			raise RuntimeError('project is None')
		##if 'qshot-dev' in __file__:
		##	raise qshot.QueryRefactorError('project is None')
		##else:
		##if qshot.debug.WARNINGS['api']:
		##	print 'Warning: Project not specified in query'


def print_at_beginning(**kw):
	if PRINT or kw['print_query'] or print_calls['api.query/args']:
		print '=' * 80
		print '# qshot.api.QuerySet - query_name:', kw['query_name']
		kw.update(kw.pop('kwargs'))
		#prnt = dict((k,v) for k,v in kw.items() if v is not None)
		prnt = kw['conditions']
		print 'QuerySet(**%s)' %  pprint.pformat(prnt)


def print_at_end(query):
	if PRINT or query.args['print_query']\
       or print_calls['api.query/args']:
		#or self._args['query_name']=='q::GridLoader.load Task':
		print ('-'*80) + '# 03ldkd'
		print __file__.replace('.pyc','.py') + ' # e30e4j'
		query.print_query()
		print '-'*80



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
				raise qshot.FilterError(("Cannot pass filters when also passing "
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