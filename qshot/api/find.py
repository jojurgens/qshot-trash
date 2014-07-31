import time
import datetime as _dt
import qshot.api._base as _base
import qshot.sql.model as m
from sqlalchemy.sql.expression import _BinaryExpression
import qshot.api.query as _api_query

import qshot.loggers as _loggers
__debug    = _loggers.register_logger(_loggers.get_logname(__file__)).debug
__critical = _loggers.register_logger(_loggers.get_logname(__file__)).critical



"""
S:\pipeline\external\python\site-packages\sqlalchemy\sql\expression.py:1921:
SAWarning: The IN-predicate on "Version.shot_id" was invoked with an empty
sequence. This results in a contradiction, which nonetheless can be expensive
to evaluate. Consider alternative strategies for improved performance.

  return self._in_impl(operators.in_op, operators.notin_op, other)
"""
def find(entity_type,
         FANCY_ARGUMENT = None,
         fancyfilters = None,
         conditions = None,
         text_search = '',

         columns    = None,
         group_by   = None,
         order_by   = None,
         joinedload = None,
         exclude_omitted = True,

         # simple clauses
         id         = -1,
         code       = -1,
         project    = -1,

         # relational clauses
         asset      = -1, # Task, Shot
         shot       = -1, # Task

         # shot specific clauses
         master_versions = '',

         # task specific clauses
         step       = -1,
         status     = -1,
         usernames  = -1,
         start_date = -1,
         due_date   = -1,
         duration   = -1,
         link_type  = -1,

         # what to return
         load_id        = None,
         return_old      = None,
         return_new      = None,
         return_query    = None,
         extract_results = None,
         extract_thumbnails = None,

         *expressions,
         **kwargs
    ):
	# RESOLVE FANCYFILTERS
	if isinstance(FANCY_ARGUMENT, dict):
		text_search = FANCY_ARGUMENT.pop('text_search', None)
		conditions   = FANCY_ARGUMENT.pop('conditions', None)
		fancyfilters = FANCY_ARGUMENT.pop('fancyfilters', None)
		if FANCY_ARGUMENT:
			raise ValueError('FANCY_ARGUMENT')
	elif isinstance(FANCY_ARGUMENT, list):
		fancyfilters = FANCY_ARGUMENT
	del(FANCY_ARGUMENT)

	return_settings = {}
	for k in ('load_id','return_old','return_new','return_query',
	          'extract_results','extract_thumbnails'):
		return_settings[k] = locals().pop(k)

	total_time = time.time()
	query_start_date = _dt.datetime.now()
	if (return_old,return_new,return_query,extract_results) == (None,None,None):
		raise ArithmeticError('Must specify return2,return_query,extract')
	expressions = list(expressions)
	initial_args = locals().copy()

	for k,v in initial_args.items():
		if v==-1:
			initial_args.pop(k)
		if k in ('load_id', 'return_old', 'return_new',
		         'return_query', 'extract_results'):
			initial_args.pop(k)

	TABLE = m.TABLES[entity_type]

	ARGS = {}
	for k, v in initial_args.items():
		if k in ('entity_type', 'kwargs'):
			continue
		elif v == -1: # 2014-06-22 exclude -1 args immediately
			continue
		elif isinstance(v, _BinaryExpression):
				expressions.append(v)
				#ARGS[k] = -1
		else:
			ARGS[k] = v
	ARGS.update(kwargs)

	QUERY_ARGS = {}
	for k in ('conditions', 'fancyfilters', 'text_search', 'columns', 'group_by',
	          'order_by', 'exclude_omitted', 'joinedload', 'expressions'):
		if k in ARGS:
			QUERY_ARGS[k] = ARGS.pop(k)

	if entity_type == 'Task':
		# TASK SPECIFIC sanity check
		if ARGS.get('asset') and ARGS.get('link_type', '') not in ('Asset', ''):
			raise ValueError("Cannot filter by asset when 'link_type' is set to '%s'" % link_type)
		if ARGS.get('shot') and ARGS.get('link_type', '') not in ('Shot', ''):
			raise ValueError("Cannot filter by shot when 'link_type' is set to '%s'" % link_type)

		# Resolve links. This may fire off separate queries, so lots of optimisation
		# to do here. We should cache the entities, and use id if that is whats passed.
		# This ONLY works for one2many, eg tasks
		if isinstance(ARGS.get('asset'), (int,long)):
			QUERY_ARGS['expressions'].append(
				    TABLE.asset_id == ARGS['asset'])
		elif isinstance(ARGS.get('shot'), (int,long)):
			QUERY_ARGS['expressions'].append(
				    TABLE.shot_id == ARGS['shot'])

#!!! this is already implemented on queryset
##def add_project(self, project):
##	import qshot.api.scratch
##	clause = qshot.api.scratch.make_project_clause(self.table, project)

	if 1:# ENTITY_TYPE == 'Task':
		for k, v in ARGS.items():
			if v != -1:
				if k == 'project':
					ARGS['project'] = _base.resolve_entity('Project', ARGS['project'])
					"""
					something really isnt working here:
					DOESNT WORK:
					   QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)
					WORKS:
					   QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)
					"""
					QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)

					ARGS['project'] = _base.resolve_entity('Project', ARGS['project'])

				elif k in TABLE.columns()\
				     and not (entity_type == 'Task' and k in ('asset', 'shot', 'project')):
					QUERY_ARGS['expressions'].append(getattr(TABLE, k) == ARGS.pop(k))

	# --------------------------------------------------------------------------
	queryset = _api_query.QuerySet(entity_type, **QUERY_ARGS)
	q = queryset.query
	# --------------------------------------------------------------------------
	if entity_type == 'Task' and ARGS.get('dates'):
		# TASK SPECIFIC, though not really - refactor to work w other date columns
		date_query = _api_query.DateQuery(q, ARGS['dates'])
		date_query.print_()
		q = date_query._api_query

	queryset.query = q

	if entity_type=='Shot' and ARGS.get('master_versions'):
		assert isinstance(master_versions, basestring)
		shots = q.all()
		import qshot.api.shot as api_shot
		api_shot.add_master_version_to_shot(shots, ARGS['master_versions'], inject=True)
		if extract:
			return [s.extract() for s in shots]
		return shots

	return _do_return(queryset, return_settings, columns, total_time, query_start_date, initial_args)

def _do_return(queryset, return_settings, columns, total_time, query_start_date, initial_args):
		if return_settings['return_old']:
			return queryset.all()

		elif return_settings['return_new']:
			records = queryset.all()
			if columns:
				# When ``columns`` are specified, result is a named tuple; not a
				# DeclarativeBase instance with Columns. This is much faster, but we loose
				# any relational magic and loose all the functionality for setting values
				# on and committing database records

				# todo: implement deferred loading, load_only etc
				# http://docs.sqlalchemy.org/en/latest/orm/mapper_config.html#load-only-cols
				data = []
				for rec in records:
					data.append(rec.__dict__)
					del(data[-1]['_labels'])
				timed = time.time()-total_time
			else:
				data = [r.extract(extract_thumbnails=return_settings['extract_thumbnails'])\
			            for r in records]
				timed = time.time()-total_time
				for d in data:
					d['load_id'] = '%s\n%s' % (round(timed,3), return_settings['load_id'])
			result = {
		        'query':      queryset,
		        'load_id':    return_settings['load_id'],
		        'datatype':   'dict',
		        'records':    records,
		        'data':       data,
		        'count':      len(data),
		        'args':       initial_args,
		        'time':       timed,
		        'start_date': query_start_date,
		        'end_date':   _dt.datetime.now()
		    }
			return result

		elif return_settings['return_query']:
			return queryset

		elif return_settings['extract_results']:
			return [rec.extract() for rec in _api_query]



