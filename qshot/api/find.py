#__all__ = ['find', 'fancyfind', 'find_one', 'repr_']

import time
import datetime as _dt
import qshot as _qshot
from qshot import ArgumentError, QueryError, FilterError, FindOneError
import qshot
import qshot.config as _CONFIG
import qshot.config_tasks as _config_tasks
import qshot.sql.model as m
from qshot.sql.model import _or, _not, _and
import qshot.api.db as db
import qshot.api.query as _api_query
import qshot.api.query_condition as _api_query_condition
from sqlalchemy.sql.expression import _BinaryExpression
import qshot.api.cache as api_cache

import qshot.loggers as _loggers
__debug    = _loggers.register_logger(_loggers.get_logname(__file__)).debug
__critical = _loggers.register_logger(_loggers.get_logname(__file__)).critical

_NO_VALUE = _qshot.NO_VALUE
_DEFAULT_EXPIRE = True

def fancyfind(*args, **kwargs):
	kwargs.setdefault('caller', 'fancyfind')
	return find(*args, **kwargs)


def find_one(entity_type, *args, **kwargs):
	entitylist = find(entity_type, *args, **kwargs)
	if len(entitylist)==0:
		raise FindOneError('Found no matching %ss' % entity_type.lower())
	if len(entitylist)>1:
		raise FindOneError('Found %i matching %ss'\
		                   % (len(entitylist), entity_type.lower()))
	return entitylist[0]


def find(entity_type,
         magic = None,
         fancyfilters = None,
         conditions = None,
         text_search = '',
         linked = None,

         columns    = None,
         column_names = None,
         group_by   = None,
         order_by   = None,
         joinedload = None,

         # simple clauses
         id         = _NO_VALUE,
         code       = _NO_VALUE,
         project    = _NO_VALUE,

         # hacky clauses
         sequences  = _NO_VALUE,

         # relational clauses
         asset      = _NO_VALUE, # Task, Shot
         shot       = _NO_VALUE, # Task

         # what to return
         load_id        = None,
         extract_thumbnails = None,
         caller = 'api.find',
         query_name = '',

         *expressions,
         **kwargs
         ):
	tm = time.time()
	for k in ('exclude_omitted', 'master_versions', 'return_old', 'return_new',
	          'return2', 'return_query', 'extract_results'):
		if k in kwargs:
			raise qshot.ArgumentError("Deprecated argument: '%s'" % k)

	# Resolve diferent ways of calling, with first arg a fancyfilter
	# or an SqlALchemy binary expression. NOTE - some of this overlaps a but with QuerySet
	expressions = list(expressions)
	if 'BinaryExpression' in str(magic):
		expressions.append(magic)
	elif magic is not None:
		fancyfilters, conditions, text_search = \
			_resolve_magic_argument(magic, fancyfilters, conditions, text_search)

	if conditions and conditions.keys() == ['conditions']:
		conditions['operator'] = 'all'

	if conditions and fancyfilters:
		raise Exception('conditions and fancyfilters')


# Merge fancyfilters into conditions - but why here?
# NO YOU SHITHEAD, DONT DO IT
##	conditions = _api_query._merge_fancyfilters_w_conditions(conditions, fancyfilters)

	if project not in (None,'',_NO_VALUE):
		conditions, fancyfilters = \
		    _inject_project_condition_or_filterfucker(project, conditions, fancyfilters)
		del(project)

	initial_args = locals().copy()

	for k,v in initial_args.items():
		if v == -1:
			raise qshot.ArgumentError('-1')
		if v==_NO_VALUE:
			initial_args.pop(k)

	TABLE = m.TABLES[entity_type]

	ARGS = {}
	for k, v in initial_args.items():
		if k in ('entity_type', 'kwargs'):
			continue
		elif v == _NO_VALUE: # 2014-06-22 exclude _NO_VALUE args immediately
			continue
		elif isinstance(v, _BinaryExpression):
			expressions.append(v)
		else:
			ARGS[k] = v
	ARGS.update(kwargs)

	QUERY_ARGS = {}
	for k in ('conditions', 'precommit', 'text_search', 'sequences','fancyfilters',
		      'columns', 'column_names', 'group_by', 'order_by', 'caller', 'query_name',
	          'project', 'joinedload', 'expressions', 'linked',
	          'goddamn_linked_task_cocksucker'):
		if k in ARGS:
			QUERY_ARGS[k] = ARGS.pop(k)

	if entity_type == 'Task':
		# TASK SPECIFIC sanity check
		_filter_tasks_by_linked_entity(ARGS, QUERY_ARGS, TABLE)

	_make_binary_expressions_from_keyword_args(ARGS, TABLE, QUERY_ARGS, entity_type)

	#print ' -- TIME find()', round(time.time()-tm, 3)
	tm = time.time()
	queryset = _do_query(entity_type, QUERY_ARGS, ARGS)
	#print ' -- TIME queryset', round(time.time()-tm, 3)

	return _return_entitylist(entity_type, queryset, initial_args, columns,
	                          load_id, extract_thumbnails)


def _return_entitylist(entity_type, queryset,
                       initial_args, columns,
                       load_id, extract_thumbnails):

	import qshot.api.entitylist as entitylist # avoid circular import
	queryresult_class = entitylist._get_class(entity_type)
	if load_id:
		load_id
	result = queryresult_class(queryset, initial_args, columns,
	                           load_id, extract_thumbnails)
	return result


def _resolve_magic_argument(magic, fancyfilters, conditions, text_search):
	if isinstance(magic, (int, long)):
		if fancyfilters or conditions or text_search:
			raise qshot.ArgumentError('cannot pass fancyfilters, conditions, text_search when first argument is id')
		return ['id','is',magic], None, None
	if isinstance(magic, dict):
		text_search = magic.pop('text_search', None)
		conditions   = magic.pop('conditions', None)
		fancyfilters = magic.pop('fancyfilters', None)
		if any([x!='uuid' for x in magic.keys()]):
			raise ArgumentError('Unable to extract text_search, conditions or fancyfilters from first positional argument')
	elif isinstance(magic, list):
		fancyfilters = magic
	del(magic)
	return fancyfilters, conditions, text_search

def _inject_project_condition_or_filterfucker(project, conditions, fancyfilters):
	projectcache = api_cache.ProjectCache()
	project = projectcache.get(project)
	if not project:
		raise qshot.FilterError('project')
	project_condition = {'operator': 'all', # this suuuucks - need dict for this too
	                     'conditions': [['project_id', 'is', project['id']]]}
	if conditions:
		#project_condition = [['project_id', 'is', project['id']]]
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
					return conditions, fancyfilters
		fancyfilters.append(['project_id', 'is', project['id']])
	else:
		conditions = project_condition
	return conditions, fancyfilters


def _make_binary_expressions_from_keyword_args(ARGS, TABLE, QUERY_ARGS, entity_type):
	# move/merge to api.query
	# BUG f387: Match against empty list
	for k, v in ARGS.items():
		if k not in TABLE.columns():
			continue
		if v == -1:
			raise ArgumentError('-1')
		if v != _NO_VALUE:
			if k == 'project':
				raise DeprecationWarning('project')
				#import qshot.api.query_helpers as _qh
				#project_id = _qh.resolve_project_argument(v)
				#QUERY_ARGS['expressions'].append(TABLE.project_id==project_id)
			elif not (entity_type == 'Task' and k in ('asset', 'shot', 'project')):
				if isinstance(ARGS[k], (list,tuple,set)):
					# what the hell is this then
					QUERY_ARGS['expressions'].append(getattr(TABLE, k).in_(ARGS.pop(k)))
				else:
					# this part can be nicely extracted
					instrumented_attribute = getattr(TABLE, k)
					value = ARGS.pop(k)
					if value in (None,'$NULL'):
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
						if value is None:
							print ValueError("None value; should use '$NULL'")
						QUERY_ARGS['expressions'].append(
					        _or(instrumented_attribute==None,
					              instrumented_attribute==''))
					else:
						QUERY_ARGS['expressions'].append(
					        instrumented_attribute==value)


def _filter_tasks_by_linked_entity(ARGS, QUERY_ARGS, TABLE):
	if ARGS.get('asset') and ARGS.get('link_type', '') not in ('Asset', ''):
		raise FilterError("Cannot filter by asset when 'link_type' is set to '%s'" % link_type)
	if ARGS.get('shot') and ARGS.get('link_type', '') not in ('Shot', ''):
		raise FilterError("Cannot filter by shot when 'link_type' is set to '%s'" % link_type)

	# Resolve links. This may fire off separate queries, so lots of optimisation
	# to do here. We should cache the entities, and use id if that is whats passed.
	# This ONLY works for one2many, eg tasks
	if isinstance(ARGS.get('asset'), (int,long)):
		QUERY_ARGS['expressions'].append(
			TABLE.asset_id == ARGS['asset'])
	elif isinstance(ARGS.get('shot'), (int,long)):
		QUERY_ARGS['expressions'].append(
			TABLE.shot_id == ARGS['shot'])


def _do_query(entity_type, QUERY_ARGS, ARGS):
	# --------------------------------------------------------------------------
	queryset = _api_query.QuerySet(entity_type, **QUERY_ARGS)
	q = queryset.query
	# --------------------------------------------------------------------------
##	import qshot.sql.helpers as _sqh;_sqh.print_query(q)
	if entity_type == 'Task' and ARGS.get('dates'):
		# TASK SPECIFIC, though not really - refactor to work w other date columns
		date_query = _api_query_condition.DateQuery(q, ARGS['dates'])
		date_query.print_()
		q = date_query._api_query

	queryset.query = q

	if entity_type=='Take':# and ARGS.get('master_versions'):
		import qshot.api
		if qshot.api.RETURN_TYPE == 1: # stupid old way of getting the shots and tasks on takes
			from sqlalchemy.orm import joinedload
			queryset.query = q.options(joinedload('shots').joinedload('tasks'))
	return queryset



def _cleanup_(func):
	def wrapper(selfie, *args, **kw):
		if getattr(selfie, '_expired', False):
			raise Exception('Expired')
		res = func(selfie, *args, **kw)
		selfie._records = None
		selfie._data = None
		selfie._raw = None
		selfie._count = None
		return res
	return wrapper



def repr_(entity):
	print "%s(code='%s', id=%s)" \
		  % (entity['entity_type'], entity['code'][:20], entity['id'])



##	def to_dict(self, key):
##		"""Returns an ordered dict of records by key"""
##		from qshot.lib.dicts import odict
##		records = odict()
##		for rec in self.records:
##			value = getattr(rec, key)
##			if value in records:
##				raise KeyError('Multiple ocurrennenenen')
##			records[key] = value
##		return records
##
##	def to_dictlist(self, key):
##		"""Returns an ordered dict with lists of records by key"""
##		from qshot.lib.dicts import odict
##		records = odict()
##		for rec in self.records:
##			value = getattr(rec, key)
##			if value in records:
##				raise KeyError('Multiple ocurrennenenen')
##			records[key] = value
##		return records