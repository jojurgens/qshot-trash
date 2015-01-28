import time
import qshot
import qshot.config as CONFIG
import qshot.configg.gui as CONFIG2
import qshot.api._base as base
import qshot.sql.model as m
from sqlalchemy.sql.expression import _BinaryExpression
import qshot.sql.helpers as sqh
import qshot.api.query as api_query
import qshot.api.find as api_find
import qshot.config_tasks as config_tasks

ENTITY_TYPE = 'Shot'
TABLE = m.Shot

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
def find(*args, **kwargs): # i hink qshot calls reader.find_shots most of the time
	import qshot.api.find as api_find
	return api_find.fancyfind('Shot', *args, **kwargs)
##	if kwargs.get('api2'):
##		import qshot.api.find as api_find
##		return api_find.find('Shot', *args, **kwargs)
##	else:
##		return _find(*args, **kwargs)


def create(
       code        = '',
       project = None,
       sequence = None,
       assert_unique = True,
       commit = True,
       **kwargs):

	args = kwargs.copy()
	args['code'] = code

	if not code:
		raise ValueError('Code field is empty')
	project = base.resolve_entity('Project', project)
	sequence = base.resolve_entity('Sequence', sequence, project)
	args['project'] = project
	args['sequence'] = sequence

	if assert_unique:
		if not project or project.id is None:
			# project must be comitted in order to check uniqueness. Probably stupid
			raise Exception('Cannot check uniqueness of asset name when no project '
			                'specified, or project hasn\'t been comitted yet')
		assets_w_same_code = sqh.execute(
		    "SELECT id, code from Shot where code='%s' and project_id=%s" % (code, project.id))
		if assets_w_same_code:
			raise base.UniqueNameError("A Shot named '%s' already exists in project '%s'"
			                           % (code, project.code))

	ARGS = {}
	columns = m.Shot.columns()
	for k, v in args.items():
		if k in columns:
			ARGS[k] = v

	ENTITY = m.Shot(**ARGS)
	ENTITY.add_to_session()

	if commit:
		ENTITY.commit()

	return ENTITY

##if __name__=='__main__':
##	create('q666.0_s000.0', 'kongsberg_uae', 'q666.0', title='TestRenders')

##def _find(conditions = None,  # args to queryset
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
##	print 'DEPRECATED: api.shot.find'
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
##	ARGS.update(kwargs)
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
##	queryset = api_query.QuerySet(ENTITY_TYPE, **QUERY_ARGS)
##	q = queryset.query
##	# --------------------------------------------------------------------------
##	if ENTITY_TYPE == 'Task' and ARGS['dates']:
##		# TASK SPECIFIC, though not really - refactor to work w other date columns
##		date_query = api_query.DateQuery(q, ARGS['dates'])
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


def add_master_version_to_shot_DEPRECATED(shots, step, inject=False):
	import qshot.api.version as api_version
	tm = time.time()
	ids = [s['id'] for s in shots]
	versions = m.Version.find(m.Version.shot_id.in_(ids),
	                          m.Version.step==step,
	                          m.Version.master==True)
	print 'VERSION QUERY',round(time.time()-tm, 4)
	#versions = [v.extract() for v in versions]
	versions = map(api_version._add_version_data, versions)
#	for v in version:
	#versions = [v.extract() for v in versions]
##	if not versions:
##		for s in shots:
##			s['version_latest'] = None
##			s['versions'] = []
##	else:
	versions_by_shot_id = dict((v['shot_id'],v) for v in versions)
	versions = {}
	for s in shots:
		versions[s['id']] = versions_by_shot_id.get(s['id'])
		if inject:
			s['version_latest'] = versions[s['id']]
##		version =  versions_by_shot_id.get(s['id'])
##		if not version:
##			s['version_latest'] = None
##			s['versions'] = []
##		else:
##			version = version.extract()
##			version = _add_version_data(version)
##			s['version_latest'] = version
##			s['versions'] = []

	return versions

def _check_records(records):
	if not records:
		return {}
	elif isinstance(user_records, (list, tuple)):
		return dict((x.id, x) for x in records)
	elif isinstance(records, dict):
		return records
	else:
		raise TypeError("'records' must be dict or list")


class ShotQueryResult(api_find.QueryResult2):
	def __init__(self, *args, **kwargs):
		super(ShotQueryResult, self).__init__(*args, **kwargs)

	def fetch_master_versions(self, step, all_columns = True,
	                          inject=True, inject_thumbnail=None):
		import qshot.reader_new as rd
		versions = rd.add_master_version_to_shot(self.raw, step,
		                                         all_columns = all_columns,
		                                         inject = inject,
		                                         inject_thumbnail = inject_thumbnail,
		                                         caller = 'ShotQueryResult.fetch_master_versions')
		return versions

	def fetch_versions(self):
		versions = api_find.find('Version',
		                         ['shot_id', 'is', [s['id'] for s in self.shit]])
		versions_by_shot = {}
		for v in versions.shit:
			versions_by_shot.setdefault(v['shot_id'], [])
			versions_by_shot[v['shot_id']].append(v)
		for s in self.shit:
			s['versions'] = versions_by_shot.get(s['id'], [])


if __name__=='__main__':
	shots = api_find.fancyfind('Shot', projectname='solan2')
	shots.fetch_versions()
	shots.expire()
	shots
