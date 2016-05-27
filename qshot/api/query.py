# 3.0
__all__ = ['QuerySet']

import time
import pprint
import datetime as dt
from datetime import date, timedelta
from copy import deepcopy

import qshot
from qshot import ArgumentError, QueryError, FilterError
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)
__debug = register_logger(_LOGNAME).debug
__critical = register_logger(_LOGNAME).critical

import qshot.configg.gui as CONFIG2
import qshot.lib.helpers as h
import qshot.sql.helpers as sqh
import query_helpers as qh
import qshot.sql.model as m
from qshot.sql.model import AND, OR, NOT
from qshot.sql.schema import SCHEMA
import _base as api_base
import scratch as api_scratch
from qshot.sql.session import SESSION
from qshot.config import default_projects as _default_projects
PRINT = False

class QuerySet(object):
	#__debug = register_logger(_LOGNAME+'.QuerySet').debug

	def __init__(self,
	             entity_type = '',
	             conditions = None,
	             fancyfilters = None,
	             expressions = None,
	             include_ids = None,
	             text_search = None,
	             custom_filters = None,
	             project = None,

	             columns = None,
	             precommit = False,
	             joinedload = None,
	             lazyload = None,
	             linked = None,
	             goddamn_linked_task_cocksucker = False,
	             group_by = None,
	             order_by = None,

	             caller = None,
	             query_name = '',
	             print_query = CONFIG2.print_calls['sql.find.find_shots - query'],
	             secret_argument = None,
	             **kwargs):
		CLS = self.table = m.TABLES[entity_type]
		self._query_name = query_name or caller

		if 'column_names' in kwargs:
			raise qshot.QueryRefactor('column_names')
		if secret_argument != '30e3jd9ea211' and qshot.QueryRefactor:
			raise qshot.QueryRefactor('QuerySet')
		if not query_name and qshot.QueryRefactor:
			print "qshot.QueryRefactor('query_name')"
		if conditions in (qshot.NO_VALUE, -1) or fancyfilters in (qshot.NO_VALUE, -1):
			raise_debug_error('conditions/fancyfilters')

		self._validate_project_argument_HACK(project, entity_type, query_name, CLS)

		columns = columns or []
		if columns:
			if not isinstance(columns, (list, tuple)):
				columns = [columns]
			for i,c in enumerate(columns):
				if isinstance(c, basestring):
					columns[i] = COLUMNS[c]

		#if not conditions:
		#	conditions = {}
		if conditions:
			# The condition list may be modified by the QuerySet class - to remove
			# hacky StopMotion arguments, for example - so deepcopy it to preserve the original
			conditions = deepcopy(conditions)
			if not isinstance(conditions, (list, tuple, dict)):
				raise TypeError('conditions (expected list or dict)')
			if fancyfilters:
				raise Exception('Cannot pass both types of conditions')

		self.args = locals().copy()
		self.args['include_ids'] = []
		del(self.args['self'])
		self._result, self._rows, self._size_total, self._size = None, None, None, None
		self.entity_type = entity_type

		if PRINT or CONFIG2.print_calls['api.query/args']:
			print 'query.QuerySet(**%s)' % pprint.pformat(self.args)

		# FANCYFILTERS TO CONDITIONS -------------------------------------------
		joins, joins2 = [], []
		if isinstance(fancyfilters, list) and fancyfilters:
			if not isinstance(fancyfilters[0], list):
				# fancyfilters dhould always be passed as a list containing
				# individual expressions - eg [[id,is,1]] - but just fix it quietly
				# if user passed a single expression - eg ['id','is',1]
				fancyfilters = [fancyfilters]

			# Debug: fancyfilers shouldnt change
			fancyfilters_unsullied = deepcopy(fancyfilters)

			# look for any joins
			for i,f in enumerate(fancyfilters[:]):
				if '>#>' in f[0]:
					# Used by EntityList._fetch_many_to_many()
					joins2.append(fancyfilters.pop(i))
				elif '>' in f[0]:
					raise ArgumentError('>')
				elif '>!>' in f[0]:
					raise ArgumentError('>!>')
					#joins.append(fancyfilters.pop(i))

			conditions = {
			    'operator': 'and',
			    'conditions': fancyfilters
			}
		elif isinstance(fancyfilters, dict):
			conditions = fancyfilters
		elif fancyfilters:
			raise ArgumentError('fancyfilters')

		defer, undefer = self._defer_hack(entity_type, project)
		# ----------------------------------------------------------------------

		# DO INITIAL QUERY
		self.query = CLS.query(*columns,
		                       defer = defer,
		                       undefer = undefer,
		                       joinedload = joinedload,
		                       lazyload = lazyload,
		                       precommit = precommit)
		# ----------------------------------------------------------------------
		# ADD STUFF TO QUERY

		if custom_filters: # this shoulda be done with conditions
			if custom_filters.get('with_thumbnail'):
				self.query = self.query.filter(CLS._thumbnail != None)
			if custom_filters.get('with_path'): # Assetlib hack
				self.query = self.query.filter(CLS.path_root != None)

		if expressions:
##			if qshot.QueryError\
##			   and query_name not in ('q:add_master_version_to_shot',):
##				raise qshot.QueryError('expressions')
			self.add_expressions(*expressions)

		#if project and entity_type!='Assetfile':
		#	self.add_project(project)

##		import qshot.api.scratch as api_scratch
##		reload(api_scratch)
##		api_scratch.do_goddamn_project_shit(project, conditions)

		QUERY_BF_LINKED_HACKKK = self.query # huh?

		if linked:
			self.add_linked(linked, goddamn_linked_task_cocksucker)

##		if joins:
##			# eg [['shots>Shot.id', 'is', [24572L]]] (LayersToShoot)
##			self.add_joins(joins) # breakpoint 2015-04-27

		if joins2:
			self.add_joins(joins2)

		if text_search and text_search.strip():
			self.add_text_search(entity_type, text_search)

		if include_ids:
			self.include_ids(include_ids)

		if conditions in (qshot.NO_VALUE, -1):
			raise Exception('no_value break')

		# SOLAN TASK HACK
		if entity_type=='Shot' and conditions and conditions['conditions']:
			for i, c in enumerate(conditions['conditions']):
				if isinstance(c, list) and c[0] == 'SOLAN_QUCKLINK_HACK':
					solan_cond = conditions['conditions']#.pop(i)
					import scratch as scratch
					reload(scratch)
					if linked and linked.get('Task',{})\
					                    .get('operator_above_hackyschmack') is not None:
						query_2 =  scratch.solan_quicklink(QUERY_BF_LINKED_HACKKK, c)
						self.query = self.query.union(query_2)
					else:
						self.query = scratch.solan_quicklink(QUERY_BF_LINKED_HACKKK, c)

		# ----------------------------------------------------------------------
		import query_condition as query_condition
		try:
			if conditions not in (None, qshot.NO_VALUE, {}, -1):
				for cond in conditions['conditions']:
					# hack bang bang
					if cond['conditions'][0][0] == 'assets' and entity_type=='Shot':
						self.query = query_condition.relational_clause(entity_type,
						                                               self.query,
						                                               cond['conditions'][0])
						# 9786976
						cond['conditions'] = 'RELATIONAL CONDITION HACK'
		except:
			pass
		if conditions:
			# 9786976 Any relational clauses have already been removed from condition dict.
			# If there are *no* other conditions, ``do_condition`` will return None, instead
			# of a BolleanClauseList
			# TODO: Remove any relational clauses from condition dict first
			vanilla_clauses = query_condition.do_condition(self.table, conditions)
			if vanilla_clauses is not None:
				self.query = self.query.filter(vanilla_clauses)

		# ----------------------------------------------------------------------

		if group_by: # this hould be in Base.query()
			if not isinstance(group_by, (list, tuple)):
				group_by = [group_by]
			self.group_by(*group_by)

		if order_by: # this hould be in Base.query()
			if not isinstance(order_by, (list, tuple)):
				order_by = [order_by]
			self.order_by(*order_by)
		else:
			self.order_by(CLS.code)

		if PRINT or print_query:
			print ('-'*80) + '# 03ldkd'
			print __file__.replace('.pyc','.py') + ' # e30e4j'
			self.print_query(self.query)
			print '-'*80

		if fancyfilters and fancyfilters_unsullied == fancyfilters:
			print 'api.QuerySet fail, fancyfilters_unsullied == fancyfilters'

	def __iter__(self):
		for record in self.query:
			yield record

	def __len__(self):
		raise_debug_error('__len__')
		return self.query.count()

	def group_by(self, *columns):
		raise_debug_error('group_by')
		self.query = self.query.group_by(*columns)
		return self

	def order_by(self, *columns):
		raise_debug_error('order_by')
		self.query = self.query.order_by(*columns)
		return self

	def add_expressions(self, *expressions):
		self.query = self.query.filter(*expressions)
		return self

	def add_text_search(self, entity_type, text):
		self.query = api_scratch.text_search(self, entity_type, text)
		return self

##	def add_project(self, project):
##		# GIGA REFACTOR
##		# Always add project to conditions, BUT preserve project argument!
##		project
##		if project == _default_projects['no_project']['code']:
##			return self
##		elif project==_default_projects['qvisten_assets']['code']:
##			expression = AND(NOT(m.Asset.projectname.in_(api_base._ASSETLIB_IGNORE)),
##			                 m.Asset.tagstr!='char',
##			                 m.Asset.tagstr.notlike('char#%'),
##			                 m.Asset.tagstr.notlike('%#char#%'),
##			                 m.Asset.tagstr.notlike('%#char'))
##			self.query = self.query.filter(expression)
##			return self
##		elif project==_default_projects['qvisten_characters']['code']:
##			expression = AND(NOT(m.Asset.projectname.in_(api_base._ASSETLIB_CHAR_IGNORE)),
##			                 OR(m.Asset.tagstr=='char',
##			                    m.Asset.tagstr.like('char#%'),
##			                    m.Asset.tagstr.like('%#char#%'),
##			                    m.Asset.tagstr.like('%#char')))
##			self.query = self.query.filter(expression)
##			return self
##
##		clause = qh.make_project_clause(self.table, project)
##		self.query = self.query.filter(clause)
##		return self


	def include_ids(self, ids):
		"""List of ids for entities that MUST be loaded, regardless of what other
		entities are returned by the query. This is set by grid.reload(), nuit not
		sure it's in use"""
		self.args['include_ids'].append(ids)
		query_ids = self.table.query().filter(self.table.id.in_(ids))
		self.query = self.query.union(query_ids)
		return self.query


	def add_linked(self, linked, goddamn_linked_task_cocksucker=False):
		if linked and linked.get('Task'):
			self.query = _find_shots_by_task__NEW_STYLE(self.entity_type,
			                                            self.query, linked['Task'],
			                                            goddamn_linked_task_cocksucker=goddamn_linked_task_cocksucker)
		else:
			raise NotImplementedError('tasks only')


	def add_joins(self, joins):
		if len(joins)>1:
			raise ArgumentError('only one join for now')
		#if '>!>' in joins[0][0]:
		# many to many
		attr, other = joins[0][0].split('>#>')
		attr = getattr(self.table, attr)
		other_type, other_attr = other.split('.')
		other_attr =  getattr(m.TABLES[other_type], other_attr)
		#print '%s > %s' % (attr, other_attr)

		comparison, value = joins[0][1:]
		if comparison != 'is':
			raise ArgumentError('only is')
		if not isinstance(value, list):
			raise ArgumentError('value must be list')

		self.query = self.query.join(attr)\
	                                 .filter(other_attr.in_(value))\
	                                 .group_by(self.table.id)
		return self.query

	def __add_joins(self, joins):
		#print('deprecating Query.add_joins()') # BREAKPOINT! 2015-04-27
		if len(joins)>1:
			raise ArgumentError('only one join for now')

		if '>!>' in joins[0][0]:
			# many to many
			attr, other = joins[0][0].split('>!>')
			attr = getattr(self.table, attr)
			other_type, other_attr = other.split('.')
			other_attr =  getattr(m.TABLES[other_type], other_attr)
			#print '%s > %s' % (attr, other_attr)

			comparison, value = joins[0][1:]
			if comparison != 'is':
				raise ArgumentError('only is')
			if not isinstance(value, list):
				raise ArgumentError('value must be list')

			self.join([attr], [other_attr.in_(value)])
		else:
			# one to many
			raise Exception('faen')
			attr = joins[0][0].split('.')[0]
			attr = getattr(self.table, attr)

			comparison, value = joins[0][1:]
			if comparison != 'is':
				raise ArgumentError('only is')
			if not isinstance(value, list):
				raise ArgumentError('value must be list')
			if not all([isinstance(x['id'], (int,long)) for x in value]):
				raise ArgumentError('only ints for one to many queries')
			self.query = self.query.filter(attr.in_(value))
		#q = Take.query(Take, Shot).join(Take.shots).filter(Shot.id.in_([19011]))


	def __add_joins2(self, joins):
		if '>' in joins[0][0]:
			# many to many
			attr, other = joins[0][0].split('>#>')
			attr = getattr(self.table, attr)
			other_type, other_attr = other.split('.')
			other_attr =  getattr(m.TABLES[other_type], other_attr)
			#print '%s > %s' % (attr, other_attr)

			comparison, value = joins[0][1:]
			if comparison != 'is':
				raise ArgumentError('only is')
			if not isinstance(value, list):
				raise ArgumentError('value must be list')

			#self.query = self.query.join(Take.shots).filter(Shot.id.in_(shot_ids)).all()
			self.query = self.query.join(attr)\
			    .filter(other_attr.in_(value))\
			    .group_by(self.table.id)
			#self.join([attr], [other_attr.in_(value)])
		else:
			raise Exception('join fail haha')
##			# one to many
##			attr = joins[0][0].split('.')[0]
##			attr = getattr(self.table, attr)
##
##			comparison, value = joins[0][1:]
##			if comparison != 'is':
##				raise ArgumentError('only is')
##			if not isinstance(value, list):
##				raise ArgumentError('value must be list')
##			if not all([isinstance(x['id'], (int,long)) for x in value]):
##				raise ArgumentError('only ints for one to many queries')
##			self.query = self.query.filter(attr.in_(value))
##		#q = Take.query(Take, Shot).join(Take.shots).filter(Shot.id.in_([19011]))





	def _defer_hack(self, entity_type, project):
		# UNDEFER HACK 2016-03-14
		# simply add deferred columns here as needed. This wil be made config'able

		if entity_type!='Shot':
			return [], []

		if not project:
			print 'Warning: No project specified. cannot apply project specific query settings'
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

	def print_query(self, pretty=True, separator=''):
		if isinstance(pretty, basestring) or isinstance(separator, bool):
			raise TypeError('separator argument goes last')
		formatted = self.format_query(self.query)
		if separator:
			print ('-'*80) + '# 23452'
		print formatted

	def format_query(self, pretty=True):
		return sqh.format_query(self.query, pretty=pretty)

	def query_all(self):
		#if not self._result:
		tm = time.time()
		self._result = self.query.all()
		self.time = time.time()-tm
		return self._result

	def result(self):
		if not self._result:
			self._result = self.query_all()
		return self._result

	def extract(self):
		result = []
		if self.args['columns']:
			for row in self.result():
				row_data = {}
				for i, f in enumerate(self.args['columns']):
					#if isinstance(f, sqlalchemy.sql.functions
					if hasattr(f, 'parententity'):
						key = '%s.%s' % (f.parententity.mapped_table.key, f.key)
					elif hasattr(f, 'name'):
						key = str(f).replace('"','')
					row_data[key] = row[i]
				result.append(row_data)
		else:
			result = self.result()
			result = [row.extract() for row in result]
		return result

	def add_filter(self, *args):
		self.query = self.query.filter(*args)
		return self.query


	def _validate_project_argument_HACK(self, project, entity_type, query_name, CLS):
		if not project and qshot.QueryRefactor\
	       and entity_type not in ('Project','Note','Task','Assetfile')\
	       and 'project_id' in CLS.columns()\
	       and query_name not in ('q::add_master_version_to_shot',
	                              'q::fetch_many_to_many',
	                              'q::fetch_children',
	                              'q::fetch_other_side',
	                              'q::TakeList._fetch_one_to_many_2',
	                              'q::reader2.load_takes',
	                              'q::reader2.load_takes>versions',
		                          ):
			#if 'qshot-dev' in __file__:
			#	raise qshot.QueryRefactor('project is None')
			#else:
			print 'Warning: Project not specified in query'


def _find_shots_by_task__NEW_STYLE(entity_type, shot_query, task_filters,
                                   SOLAN_TASK_HACK=None,
                                   goddamn_linked_task_cocksucker=False):
	#_LOG.debug(h.unicode_hack(task_filters))
	from sqlalchemy.orm import aliased
	import query_condition as query_condition
	table = m.TABLES[entity_type]

	none_user_clauses = []
	MULTI_ALIAS = True
	if MULTI_ALIAS: # huh? Must have been trying out sonething
		aliases = []
	user_condition = []
	for condition_group in task_filters['conditions']:
		# {'operator': 'and', 'conditions': [['status', 'is', ['apr']], ['step', 'is', 'anim'], ['projectname', 'is', u'big_buck_bunny'], ['link_type', 'is', 'Shot']]}
		for condition in condition_group['conditions']:
			# eg [['status', 'is', ['apr']],
			#     ['step', 'is', 'anim'],
			#     ['projectname', 'is', u'big_buck_bunny'],
			#     ['link_type', 'is', 'Shot']]
			if condition[0] == 'task_assignees':
				condition[0] = 'usernames'
				condition[2] = [condition[2][0]['shortname']]

		if MULTI_ALIAS:
			aliases.append(aliased(m.Task))
			clause  = query_condition.do_condition(aliases[-1], condition_group)
		else:
			clause  = query_condition.do_condition(m.Task, condition_group)
		none_user_clauses.append(clause)

	if none_user_clauses:
		if MULTI_ALIAS:
			# none-Task table last, eg Shot
			aliases.append(table.tasks)
# why the FUCK did i put this here:
##		if task_filters['operator'] == 'all':
##			raise FilterError("operator should be 'any', not 'all'")
##			task_filters['operator']='any'
		if task_filters['operator']=='any':
			if MULTI_ALIAS:
				#alias = aliased(m.Task)
				shot_query = shot_query.join(*aliases).filter(OR(*none_user_clauses))
			else:
				shot_query = shot_query.join(m.Task, table.tasks).filter(OR(*none_user_clauses))
		else:
			if MULTI_ALIAS:
				#alias = aliased(m.Task)
				shot_query = shot_query.join(*aliases).filter(*none_user_clauses)
			else:
				shot_query = shot_query.join(m.Task, table.tasks).filter(*none_user_clauses)

		if not goddamn_linked_task_cocksucker:
			"""
			I'm not really sure if this is correct. If we group by Shot.id, we
			only get ONE task - but query is faster.

			Should probably use grouping when NOT fetching linked tasks at the same time.

			No tasks, records, with grouping: 0.5 sec
			No tasks, records, with grouping: 0.7 sec
			With tasks, both options are 0.75 sec


			# 2015-09-10 - I think this may be an issue when eager loading tasks - that's when  we only get one.
			but the test below doesnt seem to mgive any different results
			"""
			shot_query = shot_query.group_by(table.id)
			print "Group task query by parent.id"
##		for alias in aliases[:-1]:
##			shot_query = shot_query.group_by(alias.id)

	solan_task_hack = None
	for c in task_filters['conditions'][0]['conditions']:
		if c[0] == 'SOLAN_QUCKLINK_HACK':
			solan_task_hack = c[0][2]
	return shot_query

def raise_debug_error(x):
	"""Make sure that certain methods are never use. Hacky, isnt it?"""
	qshot.ArgumentError('Deprecated argument: '+x)

def _merge_fancyfilters_w_conditions(conditions, fancyfilters):# move to find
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

def validate_fancyfilters(fancyfilters):# move to find
	if fancyfilters is None:
		return []
	if len(fancyfilters)==3 \
	   and isinstance(fancyfilters[0], basestring) and isinstance(fancyfilters[1], basestring):
		fancyfilters = [fancyfilters]
	if not isinstance(fancyfilters, list):
		raise TypeError('fancyfilters argument must be a list')
	return fancyfilters


COLUMNS = {
    'Version.id':          m.Version.id,
    'Version.code':        m.Version.code,
    'Version.projectname': m.Version.projectname,
    'Version.project_id':  m.Version.project_id,
    'Version.step':        m.Version.step,
    'Version.status':      m.Version.status,
    'Version._filetypes':  m.Version._filetypes,
    'Version.shot_id':     m.Version.shot_id,
    'Version.take_id':     m.Version.take_id,
    'Version._thumbnail':  m.Version._thumbnail,
    'Version.path_root':   m.Version.path_root,
    'Version.path_base':   m.Version.path_base,

    'Version.newest':      m.Version.newest,
    'Version.oldest':      m.Version.oldest,
    'Version.days':        m.Version.days,
    'Version.missing_frameranges': m.Version.missing_frameranges,
    'Version.days':        m.Version.days,
    'Version.size':        m.Version.size,
    'Version.length':      m.Version.length,

    'Version.audio':        m.Version.audio,
    'Version.audio_offset': m.Version.audio_offset,
    'Version.source_in':    m.Version.source_in,
    'Version.source_out':   m.Version.source_out,
    'Version.rotate':       m.Version.rotate,
    'Version.movie_path':   m.Version.movie_path
}

if __name__=='__main__':
	# seriously, does this make any difference at all
	# it must have done, since I've obviously struggled with it
	# but can't remember
	ARGS = {'entity_type': 'Shot',
	        'goddamn_linked_task_cocksucker': False,
	        'exclude_omitted': True,
	        'joinedload': [],
	        'linked': {'Task': {'conditions': [{'conditions': [['status', 'is', ['apr']],
	                                                           ['step', 'is', 'anim'],
	                                                           ['projectname', 'is', u'big_buck_bunny'],
	                                                           ['link_type', 'is', 'Shot']],
	                                            'operator': 'and'}],
	                            'operator': 'all'}},
	        'project': u'big_buck_bunny'}
	query1_no_join_grouped = QuerySet(**ARGS)
	query1_no_join_grouped = query1_no_join_grouped.query.all()

	ARGS['goddamn_linked_task_cocksucker'] = True
	query2_no_join_noGroup = QuerySet(**ARGS)
	query2_no_join_noGroup = query2_no_join_noGroup.query.all()

	ARGS.update({'goddamn_linked_task_cocksucker': False,
	             'joined': ['tasks']})
	query3_w_join_noGroup = QuerySet(**ARGS)
	query3_w_join_noGroup = query3_w_join_noGroup.query.all()


	ARGS.update({'goddamn_linked_task_cocksucker': True,
	             'joined': ['tasks']})
	query4_w_join_grouped = QuerySet(**ARGS)
	query4_w_join_grouped = query4_w_join_grouped.query.all()

	print 'query1_no_join_grouped %s/%s' % (len(query1_no_join_grouped), len(query1_no_join_grouped[0].tasks))
	print 'query2_no_join_noGroup %s/%s' % (len(query2_no_join_noGroup), len(query2_no_join_noGroup[0].tasks))
	print 'query3_w_join_noGroup %s/%s ' % (len(query3_w_join_noGroup), len(query3_w_join_noGroup[0].tasks))
	print 'query4_w_join_grouped %s/%s ' % (len(query4_w_join_grouped), len(query4_w_join_grouped[0].tasks))

	query4_w_join_grouped