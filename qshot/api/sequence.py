# -*- coding: utf-8-*-
import qshot
import qshot.config as CONFIG
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.api._base as base
Note = m.Note

_logger = base.register_logger(base.get_logname(__file__))
DEBUG = _logger.debug
CRITICAL = _logger.critical

##def find(conditions = None,  # args to queryset
##         #dates      = None,
##         text_search = '',
##         columns    = None,
##         group_by   = None,
##         order_by   = None,
##         joinedload = None,
##         exclude_omitted = True,
##
##         # simple clauses
##         id         = -1,
##         code       = -1,
##         project    = -1,
##
##         # relational clauses
##         asset      = -1,
##         #asset_id   = -1,
##
##         # shot specific clauses
##         master_versions = '',
##
##         #caller = '',
##
##         # what to return
##         return_query = True,
##         extract = False,
##
##         *expressions,
##         **kwargs
##    ):
##	print 'DEPRECATED: api.sequence.find'
##	expressions = list(expressions)
##	initial_args = locals().copy()
##	id
##	ARGS = {}
##	for k, v in initial_args.items():
##		if k == 'kwargs':
##			continue
##		elif v == -1:
##			'no_value break'
##			continue
##		elif v == qshot.NO_VALUE: # 2014-06-22 exclude -1 args immediately
##			continue
##		elif isinstance(v, _BinaryExpression):
##				expressions.append(v)
##				ARGS[k] = -1
##		else:
##			ARGS[k] = v
##
##	QUERY_ARGS = {}
##	for k in ('conditions', 'text_search', 'columns', 'group_by', 'order_by',
##	          'exclude_omitted', 'joinedload', 'expressions'):
##		QUERY_ARGS[k] = ARGS.pop(k)
##
##	"""
##	del(conditions, dates, columns, group_by, order_by, joinedload,
##	    exclude_omitted, id, code, project, asset, shot, expressions,
##	    step, status, usernames, start_date, due_date, duration, link_type)
##	"""
##
##
##	if ENTITY_TYPE == 'Task':
##		# TASK SPECIFIC sanity check
##		if ARGS['asset'] != -1 and ARGS['link_type'] not in ('Asset',-1, None,''):
##			raise ValueError("Cannot filter by asset when 'link_type' is set to '%s'" % link_type)
##		if ARGS['shot'] != -1 and ARGS['link_type'] not in ('Shot',-1, None,''):
##			raise ValueError("Cannot filter by shot when 'link_type' is set to '%s'" % link_type)
##
##		# Resolve links. This may fire off separate queries, so lots of optimisation
##		# to do here. We should cache the entities, and use id if that is whats passed.
##		if isinstance(ARGS['asset'], (int,long)):
##			QUERY_ARGS['expressions'].append(
##				    TABLE.asset_id == ARGS['asset'])
##		elif isinstance(ARGS['shot'], (int,long)):
##			QUERY_ARGS['expressions'].append(
##				    TABLE.shot_id == ARGS['shot'])
##
####	if ARGS['project']  == ----1:
####		ARGS['project'] = None
####	if ARGS['project']:
####		ARGS['project'] = base.resolve_entity('Project', ARGS['project'])
####		"""
####		something really isnt working here:
####		DOESNT WORK:
####		   QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)
####		WORKS:
####		   QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)
####		"""
####		QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)
####
##
### resolve link args. Need big refactor here
###	resolved_shit
####	if ENTITY_TYPE == 'Task':
####		for k in ('shot', 'asset'):
####			if ARGS[k] not in (-1,'',None):
####				ARGS[k] = base.resolve_entity(k.capitalize(), ARGS[k], project=ARGS['project'])
####				QUERY_ARGS['expressions'].append(getattr(TABLE, k+'_id') == ARGS[k].id)
##
###!!! this is already implemented on queryset
####def add_project(self, project):
####	import qshot.api.scratch
####	clause = qshot.api.scratch.make_project_clause(self.table, project)
##
##	if 1:# ENTITY_TYPE == 'Task':
##		for k, v in ARGS.items():
##			if v != -1:
##				if k == 'project':
##					ARGS['project'] = base.resolve_entity('Project', ARGS['project'])
##					"""
##					something really isnt working here:
##					DOESNT WORK:
##					   QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)
##					WORKS:
##					   QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)
##					"""
##					QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)
##
##					ARGS['project'] = base.resolve_entity('Project', ARGS['project'])
##
##				elif k in TABLE.columns()\
##				     and not (ENTITY_TYPE == 'Task' and k in ('asset', 'shot', 'project')):
##					QUERY_ARGS['expressions'].append(getattr(TABLE, k) == ARGS.pop(k))
##
##					#QUERY_ARGS[k] = ARGS.pop(k)
##
####		if k not in ('conditions', 'caller', 'text_search', 'dates', 'columns',
####		             'group_by', 'order_by', 'exclude_omitted', 'joinedload',
####		             'extract', 'execute', 'magic', 'expressions', 'kwargs'):
####			if v != -1:
####				kwargs[k] = v
##
##	# --------------------------------------------------------------------------
##	queryset = query.QuerySet(ENTITY_TYPE, **QUERY_ARGS)
##	q = queryset.query
##	# --------------------------------------------------------------------------
##	if ENTITY_TYPE == 'Task' and ARGS['dates']:
##		# TASK SPECIFIC, though not really - refactor to work w other date columns
##		#reload(query)
##		date_query = query.DateQuery(q, ARGS['dates'])
##		date_query.print_()
##		q = date_query.query
##
##	queryset.query = q
##
##	if ENTITY_TYPE=='Shot' and master_versions:
##		assert isinstance(master_versions, basestring)
##		shots = q.all()
##		add_master_version_to_shot_DEPRECATED(shots, master_versions, inject=True)
##		if extract:
##			return [s.extract() for s in shots]
##		return shots
##
##	if return_query:
##		return queryset
##	elif extract:
##		return [rec.extract() for rec in query]
##	else:
##		return queryset.all()

# used by qshot.gui.create_entities.CreateSequence
def create(
       project     = '',
       code        = '',
       description = '',
       assert_unique = True,
       commit = True):
	'''Create an Sequence record. The ``project`` and ``code`` arguments are required.

	This only sets the main asset data and links to a project. Thunbnails,
	tasks, shots, notes etc must be added to the new asset afterwards.'''

	CRITICAL('create SEQUENCE')

	args = locals().copy()

	if not code:
		raise ValueError('Code field is empty')
	project = base.resolve_entity('Project', project)

	if assert_unique and project.id is not None:
		assets_w_same_code = sqh.execute(
		    "SELECT id, code from Sequence where code='%s' and project_id=%s" % (code, project.id))
		if assets_w_same_code:
			raise base.UniqueNameError("A Sequence named '%s' already exists on project '%s'"
			                           % (code, project.code))

	ARGS = {}
	columns = m.Sequence.columns()
	for k, v in locals().copy().items():
		if k in columns:
			ARGS[k] = v

	ENTITY = m.Sequence(**ARGS)
	ENTITY.add_to_session()

	if commit:
		ENTITY.commit()

	return ENTITY



# ------------------------------------------------------------------------------

import qshot.sql.helpers as sqh
import qshot.sql.events as events
import qshot.sql.config as config
import qshot.api.note as api_note
from qshot.lib.helpers import assert_raises

def _mysql_test_assets_w_same_code():
	events.NO_EVENTS2 = True
	#m.set_sqlite_session('sqlite', in_memory=config.UNITTEST_IN_MEMORY)
	prj = m.Project('a')
	#prj.add_to_session()
	#prj.add_to_session()
	ass1 = create('fish', project=prj, commit=False)
	ass2 = create('fish2', project=prj, commit=False)
	prj.commit()
	try:
		ass3 = create('fish', project=prj)
		raise Exception('Shoulda raised')
	except  base.UniqueNameError:
		return
	raise Exception('Shoulda raised')

