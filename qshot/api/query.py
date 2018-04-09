__all__ = [ 'QuerySet' , 'DateQuery' , 'get_days_in_month' , 'get_days_in_week' ]

import time
import pprint
import datetime as dt
from datetime import date, timedelta
import qshot
from qshot.loggers import register_logger, get_logname,print_calls
_LOGNAME = get_logname(__file__)
__debug = register_logger(_LOGNAME).debug
__critical = register_logger(_LOGNAME).critical

from sqlalchemy import or_ as OR, and_ as AND, not_ as NOT
from sqlalchemy.orm import undefer

import qshot.config as CONFIG
import qshot.lib.helpers as h
import qshot.sql.helpers as sqh
import qshot.sql.model as m
import qshot.api as api_init # bah
import qshot.api._base as api
import qshot.api.scratch as api_scratch
from qshot.sql.session import SESSION
import qshot.api.query_condition as query_condition

REFACTOR_RELATION_SHIT = False#'qshot-dev' in __file__

# TODO @3404a: API query builder fails if FIRST entry in a condition is another
# condition, and the subsequent entries are simple filters. It works when
# putting a simple filter before the condition.
# See render page getFilters()


COLUMNS = {
    'Version.id': m.Version.id,
    'Version.code': m.Version.code,
    'Version.projectname': m.Version.projectname,
    'Version.project_id': m.Version.project_id,
    'Version.step': m.Version.step,
    'Version.status': m.Version.status,
    'Version.newest': m.Version.newest,
    'Version.shot_id': m.Version.shot_id,
    'Version.take_id': m.Version.take_id,
    'Version.oldest': m.Version.oldest,
    'Version.days': m.Version.days,
    'Version._thumbnail': m.Version._thumbnail,
    'Version.missing_frameranges': m.Version.missing_frameranges,
    'Version.days': m.Version.days,
    'Version.size': m.Version.size,
    'Version.length': m.Version.length,
    'Version._filetypes': m.Version._filetypes,
    'Version.path_root': m.Version.path_root,
    'Version.path_base': m.Version.path_base,
    'Version.audio': m.Version.audio,
    'Version.audio_offset': m.Version.audio_offset,
    'Version.source_in': m.Version.source_in,
    'Version.source_out': m.Version.source_out,
    'Version.rotate': m.Version.rotate
}

""" SO MUCH SHIT TO TEST AND DOCUMENT

* fancyfilters
['shots>Shot.id', 'is', [21997]]
produces a join query

"""

_PRINT = False
class QuerySet(object):
	__debug = register_logger(_LOGNAME+'.QuerySet').debug

	def __init__(self,
	             entity_type = '',
	             conditions = None,
	             fancyfilters = None,
	             expressions = None,
	             include_ids = None,
	             joinedload = None,
	             lazyload = None,
	             columns = None,
	             column_names = None,
	             group_by = None,
	             order_by = None,
	             linked = None,

	             text_search = None,
	             project = None,
	             all_seqs = False, # SHOT ONLY
	             exclude_omitted = True,
	             print_query = print_calls['sql.find.find_shots - query'],
	             sequences = None,
	             comments = '', # kwargs!
	             **kwargs
                ):
		#__debug('1: %s, %s' % (projectname, seqname
		PRINT = _PRINT
##		try:
##			PRINT = conditions['conditions'][0]['hello'] == 'Box_SmShotData.filters'
##		except:
##			pass
		if not kwargs.get('caller'):
			kwargs # 2.x unimportant
		columns = columns or []
		if column_names:
			for col in column_names:
				columns.append(COLUMNS[col])

		if text_search:
			import fnmatch
			if fnmatch.fnmatch(text_search.replace('\n',' ').replace('  ',' ').strip(), 'select * id from * where *'):
				ids = sqh.execute(text_search)
				ids = map(int, [x['id'] for x in ids])
				if conditions:
					conditions['conditions'].append(['id', 'is', ids])
				else:
					conditions = {'operator': 'and',
						          'conditions': [['id', 'is', ids]]}
				text_search = ''
##				fancyfilters, expressions, linked, text_search, text_search, project, all_seqs, sequences\
##				    = None, None, None, None, None, None, None, None

		if columns and not isinstance(columns, (list, tuple)):
			raise TypeError("'columns' must be list")

		self.args = locals().copy()
		self.args['include_ids'] = []
		self.entity_type = entity_type
		del(self.args['self'])

		self._result, self._rows, self._size_total, self._size = None, None, None, None,

		tm = time.time()

		if PRINT or print_calls['api.query/args']:
			print '*-'*100
			print 'qshot.api.query.QuerySet(**%s)' % pprint.pformat(self.args)

		conditions = conditions or {}
		if not isinstance(conditions, (list, tuple, dict)):
			raise TypeError('conditions')

		if fancyfilters == qshot.NO_VALUE:
			fancyfilters = None
		if fancyfilters and conditions:
			raise Exception('Cannot pass both types of conditions')

		joins = []
		if fancyfilters==-1:
			fancyfilters = None
			'no_value break'
		elif fancyfilters==qshot.NO_VALUE:
			fancyfilters = None
		elif isinstance(fancyfilters, list) and fancyfilters:
			from copy import deepcopy
			fancyfilters = deepcopy(fancyfilters)
			if not isinstance(fancyfilters[0], list):
				# fancyfilters should always be passed as a list containing
				# individual filter expressions - ie [[id,is,1].
				# If it's just a single expression , correct it silently
				fancyfilters = [fancyfilters]

			# look for any joins
			for i,f in enumerate(fancyfilters[:]):
				if isinstance(f, (list,tuple)):
					if '>' in f[0]:
						joins.append(fancyfilters.pop(i))

			conditions = {
			        'operator': 'and',
			        'conditions': fancyfilters
			        }
		elif isinstance(fancyfilters, dict):
			conditions = fancyfilters
		elif fancyfilters:
			raise TypeError('fancyfilters')

		CLS = self.table = m.TABLES[entity_type]
		defer, undefer = self._defer_hack(entity_type, project)

		self.query = CLS.query(*columns, defer=defer, undefer=undefer,
		                       joinedload=joinedload, lazyload=lazyload)

		if expressions:
			self.add_expressions(*expressions)

		if project and entity_type!='Assetfile' \
		   and project not in ('Qvisten Assets','qvisten_assets',
		                       'Qvisten Characters', 'qvisten_characters',
		                       'All', 'NO_PROJECT'):
			self.add_project(project)

		self._stupid_qvisten_assets_hack(project)


		if kwargs.get('with_thumbnail'):
			self.query = self.query.filter(m.Asset._thumbnail != None)

		if kwargs.get('with_path'):
			self.query = self.query.filter(m.Asset.path_root != None)

##		if exclude_omitted:
##			self.query = self.query.filter(self.table.status!='omt')

		if entity_type=='Shot':
			self.shot_add_sequences(all_seqs, sequences) # SHOT ONLY

		QUERY_BF_LINKED_HACKKK = self.query

		if linked:
			self.add_linked(linked, kwargs.get('goddamn_linked_task_cocksucker'))

		if joins:
			self.add_joins(joins)

		if text_search and text_search.strip():
			self.add_text_search(entity_type, text_search)

		if include_ids:
			self.include_ids(include_ids)

		if conditions == -1:
			'no_value break'

		# SOLAN TASK HACK
		if entity_type=='Shot' and conditions and conditions['conditions']:
			for i, c in enumerate(conditions['conditions']):
				if isinstance(c, list) and c[0] == 'SOLAN_QUCKLINK_HACK':
					solan_cond = conditions['conditions']#.pop(i)
					import qshot.api.scratch as scratch
					reload(scratch)
					if linked and linked.get('Task',{})\
					                    .get('operator_above_hackyschmack') is not None:
							query_2 =  scratch.solan_quicklink(QUERY_BF_LINKED_HACKKK, c)
							self.query = self.query.union(query_2)
					else:
						self.query = scratch.solan_quicklink(QUERY_BF_LINKED_HACKKK, c)
##					self.query = _find_shots_by_task__NEW_STYLE('Task',self.query,
##					                                            None,SOLAN_TASK_HACK=c)

		# //////////////////////////////////////////////////////////////////////

		if REFACTOR_RELATION_SHIT:
			self.FANCY_NEW_QUERY(conditions)
		else:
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

		# //////////////////////////////////////////////////////////////////////

		if group_by: # this hould be in Base.query()
			if not isinstance(group_by, (list, tuple)):
				group_by = [group_by]
			self.group_by(*group_by)

		if order_by: # this should be in Base.query()
			if not isinstance(order_by, (list, tuple)):
				order_by = [order_by]
			self.order_by(*order_by)
		else:
			self.order_by(CLS.code)

		#if self.print_query(print_query):
		self.print_query()


	def FANCY_NEW_QUERY(self, conditions):
		if conditions not in (None, qshot.NO_VALUE, {}, -1):
			#for cond in conditions['conditions']:
			# hack bang bang
			relational_clauses = {}

			def recurse_conditions(condition):
				"""Remove all relational clauses from conditions.
				We'll add these to the query separately"""
				if 'conditions' in condition:
					return recurse_conditions(condition['conditions'])
				else:
					for cond2 in condition:
						if 'conditions' in cond2:
							return recurse_conditions(cond2['conditions'])
						if isinstance(cond2, list) and isinstance(cond2[0], dict):
							return recurse_conditions(cond2['conditions'])

						col, operator, values = cond2
						if col == 'assets':
							relational_clauses.setdefault(col, [])
							relational_clauses['assets'].append(cond2)
							cond2 = cond2[:]
							# stupid ugly hack - just rename the column for
							# relational clauses, so that self.do_condition skips them
							cond2[0] = 'RELATIONAL HACK'
##							self.query = query_condition.relational_clause(entity_type,
##						                                                   self.query,
##						                                                   cond['conditions'][0])
			recurse_conditions(conditions)

			# do the straight one-relational conditions
			tm = time.time()
			vanilla_clauses = self.do_condition(self.table, conditions)
			print 'vanilla clauses', round(time.time()-tm, 3)
			tm = time.time()
			self.query = self.query.filter(vanilla_clauses)
			print 'vanilla query', round(time.time()-tm, 3)


	def __iter__(self):
		for record in self.query:
			yield record

	def __len__(self):
		return self.query.count()

	def group_by(self, *columns):
		self.query = self.query.group_by(*columns)
		return self

	def order_by(self, *columns):
		self.query = self.query.order_by(*columns)
		return self

	def add_expressions(self, *expressions):
		self.query = self.query.filter(*expressions)
		return self

	def add_text_search(self, entity_type, text):
		self.query = api_scratch.text_search(self, entity_type, text)
		return self

	def add_project(self, project):
		import qshot.api.scratch
		clause = qshot.api.scratch.make_project_clause(self.table, project)
		self.query = self.query.filter(clause)
		return self

	def include_ids(self, ids):
		self.args['include_ids'].append(ids)
		query_ids = self.table.query().filter(self.table.id.in_(ids))
		self.query = self.query.union(query_ids)
		return self.query


	def shot_add_sequences(self, all_seqs, sequences):
		sequences = sequences or []
		seqnames, seq_ids = [], []
		if sequences:
			if not isinstance(sequences, (list, tuple)):
				sequences = [sequences]
			if all([isinstance(q, basestring) for q in sequences]):
				seqnames = sequences
				sequences = None
			elif all([isinstance(q, int) for q in sequences]):
				seq_ids = sequences
				sequences = None
			elif all([isinstance(q, dict) for q in sequences]):
				seq_ids = [q['id'] for q in sequences]
			else:
				raise TypeError('sequences must be list of strings, ints or dicts')
			sequences = None

		if not all_seqs:
			CLS = self.table
			if seq_ids:
				if len(seq_ids)==1:
					self.query = self.query.filter(CLS.sequence_id==seq_ids[0])
				else:
					# bang in bong
					self.query = self.query.filter(OR(*[CLS.sequence_id==id for id in seq_ids]))

			elif seqnames:
				if CLS.__tablename__ != 'Shot':
					raise ValueError('seqnames can only be used with Shot queries')
				if len(seqnames)==1:
					self.query = self.query.filter(m.Shot.seqname==seqnames[0])
				elif len(seqnames)>1:
					self.query = self.query.filter(OR(*[m.Shot.seqname==seqname for seqname in seqnames]))


	def add_linked(self, linked, goddamn_linked_task_cocksucker=False):
		if linked and linked.get('Task'):
			self.query = _find_shots_by_task__NEW_STYLE(self.entity_type,
		                                                self.query, linked['Task'],
			                                            goddamn_linked_task_cocksucker=goddamn_linked_task_cocksucker)
		else:
			raise NotImplementedError('tasks only')

	def add_joins(self, joins):
		if len(joins)>1:
			raise Exception('only one join for now')

		if '>' in joins[0][0]:
			# many to many
			if '>#>' in joins[0][0]:
				# 3.0 compatibility
				joins[0][0] = joins[0][0].replace('>#>', '>')

			attr, other = joins[0][0].split('>')
			attr = getattr(self.table, attr)
			other_type, other_attr = other.split('.')
			other_attr =  getattr(m.TABLES[other_type], other_attr)
			#print '%s > %s' % (attr, other_attr)

			comparison, value = joins[0][1:]
			if comparison != 'is':
				raise api.QueryError('only is')
			if not isinstance(value, list):
				raise api.QueryError('value must be list')

			self.join([attr], [other_attr.in_(value)])
		else:
			# one to many
			attr = joins[0][0].split('.')[0]
			attr = getattr(self.table, attr)

			comparison, value = joins[0][1:]
			if comparison != 'is':
				raise api.QueryError('only is')
			if not isinstance(value, list):
				raise api.QueryError('value must be list')
			if not all([isinstance(x['id'], (int,long)) for x in value]):
				raise api.QueryError('only ints for one to many queries')
			self.query = self.query.filter(attr.in_(value))
		#q = Take.query(Take, Shot).join(Take.shots).filter(Shot.id.in_([19011]))


	def _defer_hack(self, entity_type, project):
		# UNDEFER HACK 2016-03-14
		# simply add deferred columns here as needed. This wil be made config'able
		defer, undefer = [], []
		if not project:
			#print "API WARNING: project not specified"
			pass
		else:
			projectname = ''
			if isinstance(project, basestring):
				projectname = project
			else:
				projectname = project['code']
			if entity_type=='Shot' and projectname == 'solan2':
				undefer = 'cut_data'
		return defer, undefer

	def print_(self, separator=''):
		if isinstance(separator, bool):
			raise TypeError('separator must be string')
		formatted = sqh.format_query(self.query)
		if separator:
			print ('-'*80) + '# 23452'
		print formatted
	print_query = print_


	def format_query(self):
		return sqh.format_query(self.query)

	def all(self):
		try:
			tm = time.time()
			self._result = self.query.all()
			self.time = time.time()-tm
			return self._result
		except Exception as err:
			# Oops, query failed for some reason. Put it into a string, so that we can
			# see it in the error log, then reraise the exception
			import sys
			__RAW_QUERYSTR = self.format_query()
			raise type(err), err, sys.exc_info()[2]


	def one(self):
		return self.query.one()

	def result(self):
		if not self._result:
			self._result = self.all()
		return self._result

	def size(self):
		return len(self.result())

	def extract(self):
		result = []
		if self.args['columns']:
			for row in self.result():
				##				row_data = {}
				##				for i, f in enumerate(self.args['columns']):
				##					key = '%s.%s' % (f.parententity.mapped_table.key, f.key)
				##					row_data[key] = r[i]
				##			result.append(row_data)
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

	def do_condition(self, E, condition):
		if CONFIG.debug['reload_query_condition']: reload(query_condition)
		return query_condition.do_condition(E, condition)

	def filter(self, *args):
		self.query = self.query.filter(*args)
		return self.query

	def join(self, attrs, filters=None):
		assert isinstance(attrs, list)
		assert filters is None or isinstance(filters, list)
		self.query = self.query.join(*attrs)
		if filters:
			self.query = self.query.filter(*filters)
		return self.query

	def _columns_used_in_query_fix_this(self):
		return self.args['columns']

	def EXECUTE_QUERY_LATENIGHT_HACK(self):
		# only used by taskfilter boxes
		return sqh.execute(sqh.format_query(self.query))

	def _stupid_qvisten_assets_hack(self, project):
		if project in ('Qvisten Assets', 'qvisten_assets'):
			self.query = self.query\
		        .filter(m.not_(m.Asset.projectname.in_(api_init._ASSETLIB_IGNORE)),
		                m.Asset.tagstr!='char',
		                m.Asset.tagstr.notlike('char#%'),
		                m.Asset.tagstr.notlike('%#char#%'),
		                m.Asset.tagstr.notlike('%#char'))
		elif project in ('Qvisten Characters', 'qvisten_characters'):
			self.query = self.query\
		        .filter(m.not_(m.Asset.projectname.in_(api_init._ASSETLIB_CHAR_IGNORE)),
		                m.OR(m.Asset.tagstr=='char',
		                      m.Asset.tagstr.like('char#%'),
		                      m.Asset.tagstr.like('%#char#%'),
		                      m.Asset.tagstr.like('%#char')))


class DateQuery(QuerySet):
	def __init__(self, query, args):
		"""
		{'date': datetime.date(2016, 4, 14), 'what': 'end', 'when': 'on'}
		{'date': datetime.date(2016, 4, 14), 'what': 'ip', 'when': 'after'}
		{'custom': u'Previous Week', 'what': 'ip'}
		"""
		self.args = args
		self.query = query

		date, what, when, custom = (self.args.get('date'), self.args.get('what'),
		                            self.args.get('when'), self.args.get('custom'))

		# todo: make this work w others as well
		start = m.Task.start_date
		end   = m.Task.due_date
		q = self.query

		if custom:
			if custom=='Previous Week':
				days = get_days_in_week(offset=-1)
			elif custom=='This Week':
				days = get_days_in_week()
			elif custom=='Next Week':
				days = get_days_in_week(offset=1)
			elif custom=='Previous Month':
				days = get_days_in_month(offset=-1)
			elif custom=='This Month':
				days = get_days_in_month()
			elif custom=='Next Month':
				days = get_days_in_month(offset=1)

			first,last = map(str, days)
			#if what == 'ip':
			q = q.filter(start<=last, end>=first)


		elif date:
			date = str(date) # for printing
			a = ' 00:00:00'
			b = ' 23:59:99'
			#a,b = '',''

			if what == 'ip':
				if when == 'on':
					# between start and end
					q = q.filter(start <= date+b, end >= date+a)
				elif when == 'before':
					# in progress (start) before date (include date?)
					q = q.filter(start < date+a)
				elif when == 'after':
					# in progress (end) after date (include date?)
					q = q.filter(end > date+b)

			elif what == 'start':
				if when == 'on':
					q = q.filter(start >= date+a, start <= date+b)
				elif when == 'before':
					q = q.filter(start < date+a)
				elif when == 'after':
					q = q.filter(start > date+b)

			elif what == 'end':
				if when == 'on':
					#q = q.filter(end.like(date+'%s'))
					q = q.filter(end >= date+a, end <= date+b)
				elif when == 'before':
					q = q.filter(end < date+a)
				elif when == 'after':
					q = q.filter(end > date+b)

		self.query = q


def get_days_in_month(year=None, month=None, offset=0):
	'''Returns tuple of first and last day in given month. Offsets may be
	applied as number of months. This takes into account 30/31 days per month
	and leap years. ::

	   get_days_in_month(2014, 1)
	   (1, 31)
	   get_days_in_month(2014, 1, -1)
	   (1, 31)
	   get_days_in_month(2014, 1, 1)
	   (1, 28)
	'''
	#import calendar
	year = year or date.today().year
	month = month or date.today().month
	start_date = date(year, month, 1)

	#from datetime import date
	if offset != 0:
		from dateutil.relativedelta import relativedelta
		offset_date = start_date + relativedelta(months=offset)
	else:
		offset_date = start_date

	# http://www.gossamer-threads.com/lists/python/python/712101#712101
	days_in_months = (None, 31, None, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)

	def _leap(y):
		if y % 4: return 0
		if y % 100: return 1
		if y % 400: return 0
		return 1

	if offset_date.month==2:
		last_day = 28 + _leap(offset_date.year)
	else:
		last_day = days_in_months[offset_date.month]

	return (1, last_day)


def get_days_in_week(year=None, week=None, offset=0):
	'''Returns the first and last date in week. Use ``offset`` to get week
	relative to the current one. Default is current week.'''
	def get_week_days(year, week):
		d = date(year,1,1)
		if(d.weekday()>3):
			d = d+timedelta(7-d.weekday())
		else:
			d = d - timedelta(d.weekday())
		dlt = timedelta(days = (week-1)*7)
		days = [d + dlt]
		return d + dlt,  d + dlt + timedelta(days=6)

	year = year or date.today().isocalendar()[0]
	week = week or date.today().isocalendar()[1]
	return get_week_days(year, week+offset)


def _find_shots_by_task__NEW_STYLE(entity_type, shot_query, task_filters,
                                   SOLAN_TASK_HACK=None,
                                   goddamn_linked_task_cocksucker=False):
	#_LOG.debug(h.unicode_hack(task_filters))
	from sqlalchemy.orm import aliased
	table = m.TABLES[entity_type] # qshot.sql.model.Shot
	# moved a whole bunch of failed Solan task code from here
	# this code is godamn hard to undersytand, and it doesnt really work, haha
	none_user_clauses = []
	MULTI_ALIAS = True
	if MULTI_ALIAS: # huh?
		aliases = []
	user_condition = []
	for condition_group in task_filters['conditions']:
		# {'operator': 'and', 'conditions': [['status', 'is', ['apr']], ['step', 'is', 'anim'], ['projectname', 'is', u'big_buck_bunny'], ['link_type', 'is', 'Shot']]}
		for condition in condition_group['conditions']:
			# ['status', 'is', ['apr']]
			# ['step', 'is', 'anim']
			# ['projectname', 'is', u'big_buck_bunny']
			# ['link_type', 'is', 'Shot']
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
##		if task_filters['operator'] == 'all':
##			print "operator should be 'any', not 'all'"
##			task_filters['operator']='any'
		if task_filters['operator']=='any':
			if MULTI_ALIAS:
				#alias = aliased(m.Task)
				shot_query = shot_query.join(*aliases).filter(m.OR(*none_user_clauses))
			else:
				shot_query = shot_query.join(m.Task, table.tasks).filter(m.OR(*none_user_clauses))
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
	#sqh.print_query(shot_query)
	return shot_query




if __name__=='__main__':
	# seriously, does this make any fifference at all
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
	query1_no_join_grouped = query1_no_join_grouped.all()

	ARGS['goddamn_linked_task_cocksucker'] = True
	query2_no_join_noGroup = QuerySet(**ARGS)
	query2_no_join_noGroup = query2_no_join_noGroup.all()

	ARGS.update({'goddamn_linked_task_cocksucker': False,
	             'joined': ['tasks']})
	query3_w_join_noGroup = QuerySet(**ARGS)
	query3_w_join_noGroup = query3_w_join_noGroup.all()


	ARGS.update({'goddamn_linked_task_cocksucker': True,
	             'joined': ['tasks']})
	query4_w_join_grouped = QuerySet(**ARGS)
	query4_w_join_grouped = query4_w_join_grouped.all()

	print 'query1_no_join_grouped %s/%s' % (len(query1_no_join_grouped), len(query1_no_join_grouped[0].tasks))
	print 'query2_no_join_noGroup %s/%s' % (len(query2_no_join_noGroup), len(query2_no_join_noGroup[0].tasks))
	print 'query3_w_join_noGroup %s/%s ' % (len(query3_w_join_noGroup), len(query3_w_join_noGroup[0].tasks))
	print 'query4_w_join_grouped %s/%s ' % (len(query4_w_join_grouped), len(query4_w_join_grouped[0].tasks))

	query4_w_join_grouped