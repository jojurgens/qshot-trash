# 3.0
__all__ = ['QuerySet','validate_fancyfilters']
import os, time
import pprint
import datetime as dt
from datetime import date, timedelta
from copy import deepcopy

import qshot
from qshot import ArgumentError
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)
__debug = register_logger(_LOGNAME).debug

import qshot.configg.gui as CONFIG2
import qshot.lib.helpers as h
import qshot.sql.helpers as sqh
import query_helpers as qh
import qshot.sql.model as m
from qshot.sql.model import AND, OR, NOT
from qshot.sql.schema import SCHEMA
import _base as api_base
import scratch as api_scratch
from _base import QueryError, FilterError, QueryRefactorError
from qshot.sql.session import SESSION
from qshot.config import default_projects as _default_projects
PRINT = False

RAISE_DEBUG_HACK = False
def RAISE_DEBUG(x):
	"""Make sure that certain methods are never use. Hacky, isnt it?"""
	if RAISE_DEBUG_HACK and not os.getenv('RUNNING_UNITTEST'):
		raise qshot.ArgumentError('Deprecated argument: '+x)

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
	             qq_linked = None,
	             goddamn_linked_task_cocksucker = False,
	             qq_group_by = None,
	             order_by = None,

	             caller = None,
	             query_name = '',
	             print_query = CONFIG2.print_calls['sql.find.find_shots - query'],
	             secret_argument = None,

	             query_magic = None,
	             **kwargs):
		_print_locals = dict((k,v) for k,v in locals().items() if k!='self')
		self.__print_at_beginning(**_print_locals)#print_query=print_query,
		#-----------------------------------------------------------------------

		CLS = self.table = m.TABLES[entity_type]
		self._query_name = query_name or caller
		query_magic = query_magic or {}

		_debug_query_arguments_stupidity(kwargs, secret_argument, query_name,
		                                 entity_type, conditions, fancyfilters, columns)

		if columns:
			# User provided list of columns to return. These must all belong to the
			# same table (for the time being, anyway). This argument should be a
			# list of column name string - either ['id','code'],
			# or ['Table.id','Table.code'] or a mix of the two
			colums = sqh.get_columns(entity_type, columns, COLUMNS)
		else:
			columns = []

		if conditions:
			# The condition list may be modified by the QuerySet class - to remove
			# hacky StopMotion arguments, for example - so deepcopy it to preserve the original
			conditions = deepcopy(conditions)

		self.args = dict((k,v) for k,v in locals().items() if v is not None)
		self.args['include_ids'] = []
		del(self.args['self'])
		self._result, self._rows, self._size_total, self._size = None, None, None, None
		self.entity_type = entity_type

		# FANCYFILTERS TO CONDITIONS -------------------------------------------
		joins, joins2 = [], []
		if isinstance(fancyfilters, list) and fancyfilters:
			if not isinstance(fancyfilters[0], list):
				# fancyfilters should always be passed as a list containing
				# individual expressions - eg [[id,is,1]] - but just fix it quietly
				# if user passed a single expression - eg ['id','is',1]
				# todo: Extract this
				fancyfilters = [fancyfilters]

			# Debug: fancyfilers shouldn't change
			fancyfilters_unsullied = deepcopy(fancyfilters)

			# look for any joins
			# old crappy code, including ugly backw compat ways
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

		# PROJECT SPECIFIC
		# print warning if ``project`` argument isnt passed. Stupid temp hack
		self._validate_project_argument_HACK(project, entity_type, query_name, CLS)

		# depending on which project is passed, add or remove columns from result
		defer, undefer = self._defer_hack(entity_type,
		                                  query_magic.get('project', project))

		# **********************************************************************
		# DO INITIAL QUERY
		self.query = CLS.query(*columns,
		                       defer = defer,
		                       undefer = undefer,
		                       joinedload = joinedload,
		                       lazyload = lazyload,
		                       precommit = precommit)
		# **********************************************************************

##		if project and project['code'] == 'qvisten_assets':
##			conditions = self._asset_library_hack(conditions)

		# ADD STUFF TO QUERY
		if custom_filters: # this shoulda be done with conditions
			if custom_filters.get('with_thumbnail'):
				self.query = self.query.filter(CLS._thumbnail != None)
			if custom_filters.get('with_path'): # Assetlib hack
				self.query = self.query.filter(CLS.path_root != None)

		if expressions:
			self.add_expressions(query_name, *expressions)

		#if project and entity_type!='Assetfile':
		#	self.add_project(project)

##		import qshot.api.scratch as api_scratch
##		reload(api_scratch)
##		api_scratch.do_goddamn_project_shit(project, conditions)

		if qq_linked:
			self.add_linked(qq_linked, goddamn_linked_task_cocksucker)

##		if joins:
##			# eg [['shots>Shot.id', 'is', [24572L]]] (LayersToShoot)
##			self.add_joins(joins) # breakpoint 2015-04-27

		if joins2:
			self.add_joins(joins2)

		if text_search and text_search.strip():
			self.add_text_search(entity_type, text_search)

		if include_ids:
			RAISE_DEBUG('include_ids')
			self.include_ids(include_ids)

		if conditions in (qshot.NO_VALUE, -1):
			raise Exception('no_value break')

# removed 2016-09-04 SOLAN_QUCKLINK_HACK
##			sm_quick = query_helpers.get_sm_quickfilters(conditions)
##			if sm_quick:
##				self.query = query_helpers.do_sm_quicksearch_query(sm_quick, self.query,
##				                                                   qq_linked, QUERY_BF_LINKED_HACKKK)
##				print 'SM HACK FUCK'
##				self.print_query()
####			for i, c in enumerate(conditions['conditions']):
####				if isinstance(c, list) and c[0] == 'SOLAN_QUCKLINK_HACK':
####					solan_cond = conditions['conditions']#.pop(i)
####					import scratch as scratch
####					if linked and linked.get('Task',{})\
####					                    .get('operator_above_hackyschmack') is not None:
####						query_2 =  scratch.solan_quicklink(QUERY_BF_LINKED_HACKKK, c)
####						self.query = self.query.union(query_2)
####					else:
####						self.query = scratch.solan_quicklink(QUERY_BF_LINKED_HACKKK, c)

		# ----------------------------------------------------------------------
		import query_condition as query_condition

		try:
			if conditions not in (None, qshot.NO_VALUE, {}, -1):
				for cond in conditions['conditions']:
					if isinstance(cond, dict):
						# hack bang bang
						if cond['conditions'][0][0] == 'assets' and entity_type=='Shot':
							self.query = query_condition.relational_clause(entity_type,
								                                           self.query,
								                                           cond['conditions'][0])
							# 9786976
							cond['conditions'] = 'RELATIONAL CONDITION HACK'
		except:
			if 'RELATIONAL CONDITION HACK' in unicode(conditions):
				raise qshot.FilterError('RELATIONAL CONDITION HACK')

		if conditions:
			# 9786976 Any relational clauses have already been removed from condition dict.
			# If there are *no* other conditions, ``do_condition`` will return None, instead
			# of a BolleanClauseList
			# TODO: Remove any relational clauses from condition dict first
			vanilla_clauses = query_condition.do_condition(self.table, conditions)
			if vanilla_clauses is not None:
				self.query = self.query.filter(vanilla_clauses)

		# ----------------------------------------------------------------------

		if qq_group_by: # this hould be in Base.query()
			self.group_by(*qq_group_by)

		if order_by: # this hould be in Base.query()
			if not isinstance(order_by, (list, tuple)):
				order_by = [order_by]
			self.order_by(*order_by)
		else:
			self.order_by(CLS.code)

		if fancyfilters and fancyfilters_unsullied == fancyfilters \
		   and qshot.WARNINGS['api']:
			print 'api.QuerySet fail, fancyfilters_unsullied == fancyfilters'

		self.__print_at_end()


	def __iter__(self):
		for record in self.query:
			yield record

	def __len__(self):
		raise Exception('QuerySet.__len__')
		return self.query.count()

	def group_by(self, qq_group_by):
		if not isinstance(qq_group_by, (list, tuple)):
			qq_group_by = [qq_group_by]
		self.query = self.query.group_by(*qq_group_by)
		return self

	def order_by(self, *columns):
		#RAISE_DEBUG('order_by')
		self.query = self.query.order_by(*columns)
		return self

	def add_expressions(self, query_name, *expressions):
		if all([x not in query_name for x in (' > api.project.find',)])\
	       and query_name not in ('q::reader.add_master_version_to_shot',):
			RAISE_DEBUG('expressions')
		self.query = self.query.filter(*expressions)
		return self

	def add_text_search(self, entity_type, text):
		self.query = api_scratch.text_search(self, entity_type, text)
		return self
##	def _asset_library_hack(self, conditions):
##		cleaned = []
##		for cond in conditions['conditions']:
##			if cond != {'operator': 'all', 'conditions': [['project_id', 'is', 0]]}\
##			   and cond != {'operator': 'and', 'conditions': [['id', 'is', []]]}:
##				cleaned.append(cond)
##		if cleaned:
##			conditions['conditions']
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
		"""We may want to modify query based on which project it is being done on,
		mainly to defer/undefer extra columns, but this requires that project is
		specified when calling find/Query. This is obviously a godawfuk hack and
		will most definitively be improved."""
		if not project and QueryRefactorError\
	       and entity_type not in ('Project','Note','Task',qshot.ASSETFILE)\
	       and 'project_id' in CLS.columns()\
	       and query_name not in ('q::add_master_version_to_shot',
	                              'q::fetch_many_to_many',
	                              'q::fetch_children',
	                              'q::_fetch_one_to_many',
	                              'q::TakeList._fetch_one_to_many_2',
	                              'q::reader2.load_takes',
	                              'q::reader2.load_takes>versions',
		                          ):
			#if 'qshot-dev' in __file__:
			#	raise qshot.QueryRefactorError('project is None')
			#else:
			if qshot.WARNINGS['api']:
				print 'Warning: Project not specified in query'


	def __print_at_beginning(self, **kw):
		if PRINT or kw['print_query'] or CONFIG2.print_calls['api.query/args']:
			print '=' * 80
			print '# qshot.api.QuerySet - query_name:', kw['query_name']
			kw.update(kw.pop('kwargs'))
			#prnt = dict((k,v) for k,v in kw.items() if v is not None)
			prnt = kw['conditions']
			print 'QuerySet(**%s)' %  pprint.pformat(prnt)

	def __print_at_end(self):
		if PRINT or self.args['print_query']\
	       or CONFIG2.print_calls['api.query/args']:
			#or self._args['query_name']=='q::GridLoader.load Task':
			print ('-'*80) + '# 03ldkd'
			print __file__.replace('.pyc','.py') + ' # e30e4j'
			self.print_query()
			print '-'*80


def _find_shots_by_task__NEW_STYLE(entity_type, shot_query, task_filters,
                                   SOLAN_TASK_HACK=None,
                                   goddamn_linked_task_cocksucker=False):
	#_LOG.debug(h.unicode_hack(task_filters))
	from sqlalchemy.orm import aliased
	import query_condition as query_condition
	reload(query_condition)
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

# deprecated
##	solan_task_hack = None
##	for c in task_filters['conditions'][0]['conditions']:
##		if c[0] == 'SOLAN_QUCKLINK_HACK':
##			solan_task_hack = c[0][2]
	return shot_query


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


def _debug_query_arguments_stupidity(kwargs, secret_argument, query_name,
                                     entity_type, conditions, fancyfilters, columns):
	for x in ('linked', 'column_names', 'group_by'):
			if x in kwargs:
				raise QueryRefactorError(x)
	if secret_argument != 'this comes from find.do_query':
		raise QueryRefactorError('QuerySet')

	# query_name is used for debug and refactor, to identify all usae of this class
	if not any([query_name.startswith(x) for x in ('q::GridLoader._loadProgressively',
	                                               'q::GridLoader.load')])\
	   and query_name not in ('q::reader2.load_takes',
	                          'q::reader2.load_takes>versions',
	                          'q::user.LoadManager.load',
	                          'q::task.sidebar.BuildBoxQuery',
	                          'q::entgridload2.DataLoader',
	                          'q::reader.add_master_version_to_shot'):
		if qshot.WARNINGS['api']:
			print 'Warning: missing query_name argument (%s)' % entity_type

	if conditions in (qshot.NO_VALUE, -1) or fancyfilters in (qshot.NO_VALUE, -1):
		RAISE_DEBUG('conditions/fancyfilters')

	if columns:
		if query_name not in ('q::task.sidebar.BuildBoxQuery',
	                          'q::reader.add_master_version_to_shot',
	                          'q::reader2.load_takes>versions'):
			# BuildBoxQuery example: [m.func.count(m.Task.status), m.Task.status]
			# add_master_version_to_shot - the main version columns
			RAISE_DEBUG('columns')

	if conditions:
		if not isinstance(conditions, (list, tuple, dict)):
			raise TypeError('conditions (expected list or dict)')
		if fancyfilters:
			raise Exception('Cannot pass both types of conditions')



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
    'Version.movie_path':   m.Version.movie_path,
}

##if __name__=='__main__':
##	# seriously, does this make any difference at all
##	# it must have done, since I've obviously struggled with it
##	# but can't remember
##	ARGS = {'entity_type': 'Shot',
##	        'goddamn_linked_task_cocksucker': False,
##	        'exclude_omitted': True,
##	        'joinedload': [],
##	        'qq_linked': {'Task': {'conditions': [{'conditions': [['status', 'is', ['apr']],
##	                                                           ['step', 'is', 'anim'],
##	                                                           ['projectname', 'is', u'big_buck_bunny'],
##	                                                           ['link_type', 'is', 'Shot']],
##	                                            'operator': 'and'}],
##	                            'operator': 'all'}},
##	        'project': u'big_buck_bunny'}
##	query1_no_join_grouped = QuerySet(**ARGS)
##	query1_no_join_grouped = query1_no_join_grouped.query.all()
##
##	ARGS['goddamn_linked_task_cocksucker'] = True
##	query2_no_join_noGroup = QuerySet(**ARGS)
##	query2_no_join_noGroup = query2_no_join_noGroup.query.all()
##
##	ARGS.update({'goddamn_linked_task_cocksucker': False,
##	             'joined': ['tasks']})
##	query3_w_join_noGroup = QuerySet(**ARGS)
##	query3_w_join_noGroup = query3_w_join_noGroup.query.all()
##
##
##	ARGS.update({'goddamn_linked_task_cocksucker': True,
##	             'joined': ['tasks']})
##	query4_w_join_grouped = QuerySet(**ARGS)
##	query4_w_join_grouped = query4_w_join_grouped.query.all()
##
##	print 'query1_no_join_grouped %s/%s' % (len(query1_no_join_grouped), len(query1_no_join_grouped[0].tasks))
##	print 'query2_no_join_noGroup %s/%s' % (len(query2_no_join_noGroup), len(query2_no_join_noGroup[0].tasks))
##	print 'query3_w_join_noGroup %s/%s ' % (len(query3_w_join_noGroup), len(query3_w_join_noGroup[0].tasks))
##	print 'query4_w_join_grouped %s/%s ' % (len(query4_w_join_grouped), len(query4_w_join_grouped[0].tasks))
##
##	query4_w_join_grouped
