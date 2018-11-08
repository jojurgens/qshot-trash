# 3.0
__all__ = ['QuerySet','validate_fancyfilters']
import os, time
import datetime as dt
from datetime import date, timedelta
from copy import deepcopy

import qshot
from qshot import constants as c
from qshot.core.exceptions import ArgumentError

import qshot.lib.helpers as h
import qshot.sql.helpers as sqh
import qshot.sql.model as m
from qshot.sql.model import AND, OR, NOT
from qshot.sql.schema import SCHEMA
import _base as api_base
import query_debug
import scratch as api_scratch
from qshot.sql.session import SESSION
from qshot.config import default_projects as _default_projects

from qshot.loggers import print_calls
import qshot.loggers2 as loggers
log = loggers.getLogger(loggers.getLogName(__file__))


# ToDo: Check https://github.com/absent1706/sqlalchemy-mixins/blob/master/sqlalchemy_mixins/smartquery.py

# TODO @3404a: API query builder fails if FIRST entry in a condition is another
# condition, and the subsequent entries are simple filters. It works when
# putting a simple filter before the condition.
# See render page getFilters()

# TODO: Stupid conditions dict formatting
##	conditions = {
##        'conditions': {
##            'conditions': {
##                'conditions': [['project_id', 'is', self.pageConfig.project['id']]],
##                'operator': 'all'},
##            'operator': 'all'},
##        'operator': 'all'}

class QuerySet(object):
	def __init__(self,
	             entity_type = '',
	             conditions = None,
	             fancyfilters = None,
	             expressions = None,
	             project = None,
	             columns = None,
	             qq_linked = None,
	             order_by = None,
	             caller = None,
	             query_name = '',
	             print_query = print_calls['sql.find.find_shots - query'],
	             secret_argument = None,

	             # kind'a crappy and somewhat deprecated args:
	             text_search = '',
	             qq_group_by = None,
	             goddamn_linked_task_hack = False,


	             # just like sooooo deprecated, man

	             ##include_ids = None,
	             ##text_search = None,
	             ##custom_filters = None,
	             ##joinedload = None,
	             ##lazyload = None,
	             ##goddamn_linked_task_hack = False,
	             ##qq_group_by = None,
	             ##query_magic = None,
	             **kwargs):
		#-----------------------------------------------------------------------
		# Various debugging stuff
		_initial_args = dict((k,v) for k,v in locals().items() if k!='self')
		query_debug.check_initial_args(_initial_args)
		query_debug.check_initial_args_OLD(_initial_args)
		query_debug.print_at_beginning(**_initial_args)
		query_debug.debug_query_arguments_stupidity(kwargs, secret_argument,
		                                             query_name, entity_type,
		                                             conditions, fancyfilters, columns)
		query_debug.validate_project_argument(project, entity_type,
		                                           query_name, m.TABLES[entity_type])
		columns = columns or []
		#-----------------------------------------------------------------------

		CLS = self.table = m.TABLES[entity_type]
		self._query_name = query_name or caller

		"""
		if columns:
			# User provided list of columns to return. These must all belong to the
			# same table (for the time being, anyway). This argument should be a
			# list of column name string - either ['id','code'],
			# or ['Table.id','Table.code'] or a mix of the two - (task_sidebar_load, add_master_version_to_shot)
			# -- missing coverage
			colums = sqh._get_columns(entity_type, columns, COLUMNS)
			log.nag('Custom columns: %s' % columns)
		else:
			columns = []
		"""
		if conditions:
			# The condition list may be modified by the QuerySet class - to remove
			# hacky StopMotion arguments, for example - so deepcopy it to preserve the original
			conditions = deepcopy(conditions)

		self.args = dict((k,v) for k,v in locals().items() if v is not None)
		del(self.args['self'])
		self._result, self._rows, self._size_total, self._size = None, None, None, None
		self.entity_type = entity_type

		# FANCYFILTERS TO CONDITIONS -------------------------------------------
		# Cleanup fancyfilters and see if any joins are included (amazingly ugly hack)
		joins, joins2 = [], []
		if isinstance(fancyfilters, list) and fancyfilters:
			if not isinstance(fancyfilters[0], list): # pragma: no cover
				# fancyfilters should always be passed as a list containing
				# individual expressions - eg [[id,is,1]]. If user passed a single
				# expression - eg ['id','is',1] just change it quietly
				fancyfilters = [fancyfilters]

			# Debug: fancyfilters shouldn't change
			fancyfilters_unsullied = deepcopy(fancyfilters)

			# look for any joins
			# old crappy code, including ugly backw compat ways
			for i,f in enumerate(fancyfilters[:]):
				if c.JOIN_OPERATOR in f[0]:
					# Used by EntityList._fetch_many_to_many()
					# Don't think it's used by gui
					joins2.append(fancyfilters.pop(i))
					log.info('JOIN query: %s' % joins2[-1])
				##elif '>' in f[0]:
				##	raise ArgumentError('>')
				##elif '>!>' in f[0]:
				##	raise ArgumentError('>!>')
				##	#joins.append(fancyfilters.pop(i))
			if not os.getenv('RUNNING_UNITTEST') and qshot.debug.EXCEPTIONS['api']: # pragma: no cover
				raise RuntimeError('conditions')
			conditions = {
			    'operator': 'and',
			    'conditions': fancyfilters
			}
		elif isinstance(fancyfilters, dict): # pragma: no cover
			conditions = fancyfilters
		elif fancyfilters:
			raise ArgumentError('fancyfilters') # pragma: no cover

		# **********************************************************************
		# PROJECT SPECIFIC
		# We may want to modify the query based on which project it is being done
		# on, mainly to defer/undefer extra columns, but this requires that project
		# is specified when calling find/Query. This is obviously a godawful hack
		# and will most definitively be improved. depending on which project is
		# passed, add or remove columns from result
		"""
		defer, undefer = self._defer_hack(entity_type,
		                                  query_magic.get('project', project),
		                                  query_name = query_name)
		"""
		# **********************************************************************
		# DO INITIAL QUERY
		self.query = CLS.query(*columns)
		##                     defer = defer,
		##                     undefer = undefer,
		##                     joinedload = joinedload,
		##                     lazyload = lazyload
		##                     )
		# **********************************************************************

		# ADD STUFF TO QUERY
		# last edit 2016-05
		"""
		if custom_filters: # this shoulda be done with conditions
			log.rai
			if custom_filters.get('with_thumbnail'):
				self.query = self.query.filter(CLS._thumbnail != None)
			if custom_filters.get('with_path'): # Assetlib hack
				self.query = self.query.filter(CLS.path_root != None)
		"""
		if expressions:
			log.nag('Add expressions to query')
			self.add_expressions(query_name, *expressions)

		if qq_linked: # task filters only
			log.debug('Add qq_linked to query')
			self.add_linked(qq_linked, goddamn_linked_task_hack)

		if joins2: # covered, but is it used by gui?
			log.debug('Add joins2 to query')
			self.add_joins(joins2)

		# Filthy text search hacks - resolve text search string such as
		# ids separated by line breaks, [lists], qshot://, id:, cut_duration: etc
		# Currently not in use, but maybe we'll start using it again
		if text_search and text_search.strip():
			# -- missing coverage
			log.debug('Add text_search to query')
			# Removed method from 2014
			self.query = api_scratch.text_search(self, entity_type, text_search)

		# originally from 2014-07, disabled 2017-04
		"""
		if include_ids:
			log.debug('Add include_ids to query')
			query_debug.RAISE_DEBUG('include_ids')
			self.include_ids(include_ids)
		"""
		# ----------------------------------------------------------------------
		import query_condition as query_condition
		# Some old thing from 2016.
		# Not sure when we stopped using this. Looks like a bad hack
		"""
		try: bli
						# hack bang bang
						if cond['conditions'][0][0] == 'assets' and entity_type=='Shot':
							self.query = query_condition.relational_clause(entity_type,
								                                           self.query,
								                                           cond['conditions'][0])
							# 9786976
							cond['conditions'] = 'RELATIONAL CONDITION HACK'
		except:
			if 'RELATIONAL CONDITION HACK' in unicode(conditions):
				raise qshot.exc.FilterError('RELATIONAL CONDITION HACK')
		"""
		if conditions and not conditions['conditions']:
			log.debug('Empty condition')
		elif conditions:
			# Look for relational filters on the top level of the condition and do those separately
			assert 'conditions' in conditions
			##assert 'operator' in conditions
			assert isinstance(conditions['conditions'], list)
			##for clause in conditions['conditions']:
			##	# We'll do this by checking each column in the schema, but let's just hack this for now
			##
			# 9786976 Any relational clauses have already been removed from
			# condition dict. If there are *no* other conditions, ``do_condition``
			# will return None, instead of a BooleanClauseList
			# TODO: Remove any relational clauses from condition dict first
			cond_joins = []
			vanilla_clauses = query_condition.do_condition(self.table, conditions, cond_joins)
			if vanilla_clauses is not None:
				self.query = self.query.filter(vanilla_clauses)
			if joins:
				assert len(joins)==1
				self.query = self.query
			if cond_joins:
				assert len(cond_joins)==1
				self.query = self.query.join(cond_joins[0])
		# ----------------------------------------------------------------------

		if qq_group_by: # this should be in Base.query()  (task_sidebar_load)
			# -- missing coverage
			log.debug('Add qq_group_by to query')
			self.group_by(*qq_group_by)

		if order_by: # this should be in Base.query()
			log.debug('Add order_by to query')
			if not isinstance(order_by, (list, tuple)):
				order_by = [order_by]
			self.order_by(*order_by)
		else:
			self.order_by(CLS.code)

		if fancyfilters and fancyfilters_unsullied == fancyfilters:
			log.warn('api.QuerySet fail, fancyfilters_unsullied == fancyfilters')

		query_debug.print_at_end(self)
		querystr = self.format_query()
		if '\nFROM' in querystr:
			querystr = 'SELECT [...] FROM ' + querystr.split('\nFROM')[-1].replace('`','')
		log.debug(querystr)

	def group_by(self, *criterion):
		"""apply one or more GROUP BY criterion to the query and return
		the newly resulting :class:`.Query`"""
		# todo: Resolve columns
		self.query = self.query.group_by(*criterion)
		return self

	def order_by(self, *columns):
		#query_debug.RAISE_DEBUG('order_by')
		cols = []
		for c in columns:
			if isinstance(c, (list, tuple)):
				c = list(c)
				assert len(c)==2

				if isinstance(c[0], str):
					col = getattr(self.table, c[0])
				else:
					col = c[0]

				if c[1].lower().startswith('asc'):
					col = col.asc()
				elif c[1].lower().startswith('desc'):
					col = col.desc()
				else:
					raise ArgumentError("Second value in `order_by` entry must be 'asc' or 'desc'")
				cols.append(col)
			else:
				cols.append(c)
		self.query = self.query.order_by(*cols)
		return self

	def add_expressions(self, query_name, *expressions):
		##if not os.getenv('RUNNING_UNITTEST'):
		##	allow = ['q::reader.add_master_version_to_shot',
		##	         ' > api.project.find_project',
		##	         'q::GridLoader._loadProgressively']
		##	if not any([x in query_name for x in allow]):
		##		qshot.RAISE_HELL('expressions')
		self.query = self.query.filter(*expressions)
		return self

	#2014-041
	"""
	def add_text_search(self, entity_type, text):
		self.query = api_scratch.text_search(self, entity_type, text)
		return self
	"""

# Removed 2016-03:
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

	# disabled 2017-04
	"""
	def include_ids(self, ids):
		'''
		List of ids for entities that MUST be loaded, regardless of what other
		entities are returned by the query. This is set by grid.reload(), but
		not sure it's in use'''
		raise RuntimeError('include_ids')
##		self.args['include_ids'].append(ids)
##		query_ids = self.table.query().filter(self.table.id.in_(ids))
##		self.query = self.query.union(query_ids)
##		return self.query
	"""

	def add_linked(self, linked, goddamn_linked_task_hack=False):
		if linked and linked.get('Task'):
			self.query = _find_shots_by_task__NEW_STYLE(self.entity_type,
			                                            self.query, linked['Task'],
			                                            goddamn_linked_task_hack=goddamn_linked_task_hack)
		else: # pragma: no cover
			raise NotImplementedError('tasks only')


	def add_joins(self, joins):
		if self._query_name not in ('q::fetch_many_to_many', 'q::load_takes'): # pragma: no cover
			raise RuntimeError('add_joins')
		if len(joins)>1: # pragma: no cover
			raise ArgumentError('only one join for now')
		#if '>!>' in joins[0][0]:
		# many to many
		attr, other = joins[0][0].split(c.JOIN_OPERATOR)
		attr = getattr(self.table, attr)
		other_type, other_attr = other.split('.')
		other_attr =  getattr(m.TABLES[other_type], other_attr)
		#print '%s > %s' % (attr, other_attr)

		comparison, value = joins[0][1:]
		if comparison != 'is': # pragma: no cover
			raise ArgumentError('only is')
		if not isinstance(value, list): # pragma: no cover
			raise ArgumentError('value must be list')

		self.query = self.query.join(attr)\
	                                 .filter(other_attr.in_(value))\
	                                 .group_by(self.table.id)
		return self.query

	# Disabled 2017-04
	# Latest edit 2015-03
	"""
	def __add_joins(self, joins):
		raise RuntimeError('__add_joins')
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
	"""
	# Disabled 2017-04
	# Latest edit 2015-03
	"""
	def __add_joins2(self, joins):
		raise RuntimeError('__add_joins2')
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
	"""
# disabled 2015-04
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

	# Last edit 2016-06
	"""
	def _defer_hack(self, entity_type, project, query_name):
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
	def print_query(self, pretty=True, separator=''): # pragma: no cover
		if isinstance(pretty, basestring) or isinstance(separator, bool):
			raise TypeError('separator argument goes last')
		formatted = self.format_query(self.query)
		if separator:
			print ('-'*80) + '# 23452'
		print formatted

	def format_query(self, pretty=True):
		return sqh.format_query(self.query, pretty=pretty)

	def query_all(self): # pragma: no cover
		"""Execute all() on SqlAlchemy query instance."""
		# Only used by EntityList.records, but perhaps we want to support it and
		# use it more? Easier to debug with this, since we handle errors in a way
		# that is more useful in the error log.
		tm = time.time()
		self._result = self.query.all()
		self.time = time.time()-tm
		return self._result

	# disabled 2017-04
	# last edit 2014-04
	"""
	def extract(self):
		raise RuntimeError('')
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
	"""
	def add_filter(self, *args): # pragma: no cover
		if '"User".' not in str(args[0]): # 898989871
			qshot.RAISE_HELL('add_filter')
		self.query = self.query.filter(*args)
		return self.query

	def _debug_info(self):
		return {'ERRLOG:querystr': self.format_query()}


def _find_shots_by_task__NEW_STYLE(entity_type, shot_query, task_filters,
                                   SOLAN_TASK_HACK=None,
                                   goddamn_linked_task_hack=False):
	#_LOG.debug(h.unicode_hack(task_filters))
	from sqlalchemy.orm import aliased
	import query_condition as query_condition
	table = m.TABLES[entity_type]

	none_user_clauses = []
	MULTI_ALIAS = True # huh? Must have been trying out something. keep it until we've tested this one last time

	# We need to use aliases of Task when filtering by status on multiple steps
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
			clause  = query_condition.do_condition(aliases[-1], condition_group, cond_joins=None)
		else: # pragma: no cover
			clause  = query_condition.do_condition(m.Task, condition_group, cond_joins=None)
		none_user_clauses.append(clause)

	if none_user_clauses:
		if MULTI_ALIAS:
			# none-Task table last, eg Shot
			aliases.append(table.tasks)

		if task_filters['operator']=='any':
			if MULTI_ALIAS:
				#alias = aliased(m.Task)
				shot_query = shot_query.join(*aliases).filter(OR(*none_user_clauses))
			else: # pragma: no cover
				shot_query = shot_query.join(m.Task, table.tasks).filter(OR(*none_user_clauses))
		else:
			if MULTI_ALIAS:
				#alias = aliased(m.Task)
				shot_query = shot_query.join(*aliases).filter(*none_user_clauses)
			else: # pragma: no cover
				shot_query = shot_query.join(m.Task, table.tasks).filter(*none_user_clauses)

		if not goddamn_linked_task_hack:
			"""
			I'm not really sure if this is correct. If we group by Shot.id, we
			only get ONE task - but query is faster.

			Should probably use grouping when only *filtering* by tasks, and
			not actually fetching them.

			No tasks, records, with grouping: 0.5 sec
			No tasks, records, with grouping: 0.7 sec
			With tasks, both options are 0.75 sec


			# 2015-09-10 - I think this may be an issue when eager loading tasks - that's when  we only get one.
			but the test below doesnt seem to mgive any different results
			"""
			shot_query = shot_query.group_by(table.id)
			##print "Group task query by parent.id"
##		for alias in aliases[:-1]:
##			shot_query = shot_query.group_by(alias.id)
	return shot_query



def validate_fancyfilters(fancyfilters):# move to find
	if fancyfilters is None: # pragma: no cover
		return []
	if len(fancyfilters)==3 \
	   and isinstance(fancyfilters[0], basestring) and isinstance(fancyfilters[1], basestring):
		fancyfilters = [fancyfilters]
	if not isinstance(fancyfilters, list): # pragma: no cover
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
    'Version.movie_path':   m.Version.movie_path,
}

# 2016-08
##if __name__=='__main__':
##	# seriously, does this make any difference at all
##	# it must have done, since I've obviously struggled with it
##	# but can't remember
##	ARGS = {'entity_type': 'Shot',
##	        'goddamn_linked_task_hack': False,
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
##	ARGS['goddamn_linked_task_hack'] = True
##	query2_no_join_noGroup = QuerySet(**ARGS)
##	query2_no_join_noGroup = query2_no_join_noGroup.query.all()
##
##	ARGS.update({'goddamn_linked_task_hack': False,
##	             'joined': ['tasks']})
##	query3_w_join_noGroup = QuerySet(**ARGS)
##	query3_w_join_noGroup = query3_w_join_noGroup.query.all()
##
##
##	ARGS.update({'goddamn_linked_task_hack': True,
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
