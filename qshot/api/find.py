import time
import qshot.config as CONFIG
import qshot.configg.gui as CONFIG2
import qshot.api._base as base
import qshot.sql.model as m
from sqlalchemy.sql.expression import _BinaryExpression
import qshot.sql.helpers as sqh
import qshot.api.query as query
import qshot.config_tasks as config_tasks


from qshot.loggers import register_logger, get_logname
__debug = register_logger(get_logname(__file__)).debug
__critical = register_logger(get_logname(__file__)).critical



"""
S:\pipeline\external\python\site-packages\sqlalchemy\sql\expression.py:1921:
SAWarning: The IN-predicate on "Version.shot_id" was invoked with an empty
sequence. This results in a contradiction, which nonetheless can be expensive
to evaluate. Consider alternative strategies for improved performance.

  return self._in_impl(operators.in_op, operators.notin_op, other)
"""
def find(entity_type,
         conditions = None,  # args to queryset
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
         return_query = True,
         extract = False,
         return2 = False,

         *expressions,
         **kwargs
    ):
	expressions = list(expressions)
	initial_args = locals().copy()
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
	for k in ('conditions', 'text_search', 'columns', 'group_by', 'order_by',
	          'exclude_omitted', 'joinedload', 'expressions'):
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
					ARGS['project'] = base.resolve_entity('Project', ARGS['project'])
					"""
					something really isnt working here:
					DOESNT WORK:
					   QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)
					WORKS:
					   QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)
					"""
					QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)

					ARGS['project'] = base.resolve_entity('Project', ARGS['project'])

				elif k in TABLE.columns()\
				     and not (entity_type == 'Task' and k in ('asset', 'shot', 'project')):
					QUERY_ARGS['expressions'].append(getattr(TABLE, k) == ARGS.pop(k))

	# --------------------------------------------------------------------------
	queryset = query.QuerySet(entity_type, **QUERY_ARGS)
	q = queryset.query
	# --------------------------------------------------------------------------
	if entity_type == 'Task' and ARGS.get('dates'):
		# TASK SPECIFIC, though not really - refactor to work w other date columns
		date_query = query.DateQuery(q, ARGS['dates'])
		date_query.print_()
		q = date_query.query

	queryset.query = q

	if entity_type=='Shot' and ARGS.get('master_versions'):
		assert isinstance(master_versions, basestring)
		shots = q.all()
		import qshot.api.shot as api_shot
		api_shot.add_master_version_to_shot(shots, ARGS['master_versions'], inject=True)
		if extract:
			return [s.extract() for s in shots]
		return shots

	if return2:
		records = queryset.all()
		result = {
		    'query': queryset,
		    'records': records,
		    'data': [r.extract() for r in records],
		    'args': initial_args
		}
		return result

	if query:
		return queryset
	elif extract:
		return [rec.extract() for rec in query]
	else:
		return queryset.all()

