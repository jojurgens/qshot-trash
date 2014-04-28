import time
import pprint
import datetime as dt
from datetime import date, timedelta
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)
__debug = register_logger(_LOGNAME).debug
__critical = register_logger(_LOGNAME).critical

from sqlalchemy import or_, and_

import qshot.config as CONFIG
import qshot.config2 as CONFIG2
import qshot.lib.helpers as h
import qshot.sql.helpers as sqh
import qshot.sql.model as m
import qshot.api._base as api
from qshot.sql.session import SESSION
import qshot.sql._find.helpers as fh

class QuerySet(object):
	__debug = register_logger(_LOGNAME+'.QuerySet').debug

	def __init__(self,
	             entity_type,
	             conditions = None,
	             joinedload = None,
	             lazyload = None,
	             columns = None,
	             group_by = None,
	             order_by = None,
	             linked = None,

	             text_search = None,
	             project = None,
	             all_seqs = False, # SHOT ONLY
	             exclude_omitted = True,
	             print_query = CONFIG2.print_calls['sql.find.find_shots - query'],
	             sequences = None,
	             comments = '', # kwargs!
	             **kwargs
                ):
		#__debug('1: %s, %s' % (projectname, seqname
		columns = columns or []
		if columns and not isinstance(columns, (list, tuple)):
			raise TypeError("'columns' must be list")

# count notes fail
##		if entity_type in ('Asset', 'Shot') and 'tasks' in joinedload:
##			columns = [m.Asset, m.func.count(m.Note.id)]
####			columns.extend(m.Asset.__table__._columns)
####			#session.query(Location, func.count(Work.id)).outerjoin(Work).group_by(Location)
####			columns = [Location, func.count(m.Note.id)]

		self.args = locals().copy()
		self.entity_type = entity_type
		del(self.args['self'])
		self.__debug(str(self.args))

		self._result, self._rows, self._size_total, self._size = None, None, None, None,

		tm = time.time()
		#prinxt 'QuerySet(**%s)#2921' % pprint.pformat(self.args, width=666)

		if CONFIG2.print_calls['sql.find.find_shots - args']:
			print 'qshot.sql._find._FIND_SEQ_SHOT(**%s)' % pprint.pformat(locals())

		conditions = conditions or {}
##		if not isinstance(conditions, (list, tuple, dict)):
##			raise TypeError('conditions')

		CLS = self.entity_class = m.TABLES[entity_type]
		self.table = CLS
		#if columns:

		self.query = CLS.query(*columns, joinedload=joinedload, lazyload=lazyload)
# count notes fail
##		if entity_type in ('Asset', 'Shot') and 'tasks' in joinedload:
##			self.query = self.query.outerjoin(m.Note).group_by(m.Asset)

		#else:
		#	self.query = CLS.query(joinedload=joinedload, lazyload=lazyload)

		if order_by:
			if not isinstance(order_by, (list, tuple)):
				order_by = [order_by]
			self.query = self.query.order_by(*order_by)

		if project and entity_type!='Assetfile' and project!='All':
			self.add_project(project)

		if project=='All':
			"""SELECT id, projectname, TYPE, subtype, CODE, project_id, path_master, path_ref FROM Asset
			WHERE path_root IS NULL AND projectname NOT IN ('assetlib', 'kutoppen', 'assetlib', 'pelle2_animatic1', 'big_buck_bunny', 'pelle1_KILL', 'sintel', 'test_project')
			ORDER BY id, TYPE, subtype, CODE"""
			ignore = ('assetlib', 'kutoppen', 'assetlib', 'pelle2_animatic1', 'solan',
			          'big_buck_bunny', 'pelle1_KILL', 'sintel', 'test_project')
			self.query = self.query.filter(m.not_(m.Asset.projectname.in_(ignore)))

		if kwargs.get('with_thumbnail'):
			self.query = self.query.filter(m.Asset._thumbnail != None)

		if kwargs.get('with_path'):
			self.query = self.query.filter(m.Asset.path_root != None)

##		if exclude_omitted:
##			self.query = self.query.filter(self.entity_class.status!='omt')

		if entity_type=='Shot':
			self.shot_add_sequences(all_seqs, sequences) # SHOT ONLY
		self.add_linked(linked)

##		if entity_type=='Asset':
##			# ASSET SPECIFIC
##			#if linked # clean up that shat
##			if filters.get('filters',{}).get('conditions'): # temp hack; gotta merge Shot and Asset filtering
##				import qshot.sql._find.find_shots_scratch as scratch
##				#reload(scratch)
##				self.query = scratch._add_filters(self.entity_class, self.query, filters['filters'])

		if text_search:
			if entity_type=='Asset':
				clauses, text = [], text_search.replace('*', '%')
				if all([x.isdigit() for x in text]):
					self.query = self.query.filter(m.or_(m.Asset.id==int(text), m.Asset.sg==int(text)))
				elif len(text) < 3:
					self.query = self.query.filter(m.Asset.code.like('{0}%'.format(text)))
				else:
					self.query = self.query.filter(m.Asset.code.like('%{0}%'.format(text)))

		if conditions not in (None, -666, {}, -1):
			self.query = self.query.filter(self.do_condition(
			    self.entity_class, conditions))

		self.query = self.query.order_by(CLS.code) # pass as arg!

		if group_by:
			self.query = self.query.group_by(group_by)
		print_query = True
		if print_query:
			print '-'*80
			print __file__.replace('.pyc','.py') + ' # e30e4j'
			sqh.print_query(self.query)
			print '-'*80
		self.query

	def all(self):
		return self.query.all()

	def __iter__(self):
		for record in self.query:
			yield record


	def add_project(self, project):
		import qshot.api.scratch
		clause = qshot.api.scratch.make_project_clause(self.table, project)
##		condition = None
##		cls__project_id = getattr(self.entity_class, 'project_id')
##
##		if isinstance(project, (int,long)):
##			condition = cls__project_id==project
##		elif isinstance(project, (basestring)):
##			# todo: cache project names - NO, just pass the project id you sucker
##			project = m.Project.query().filter(m.Project.code==project).one()
##			condition = cls__project_id==project.id
##		elif isinstance(project, m.Project):
##			condition = cls__project_id==project.id
##		else:
##			raise TypeError('project argument must be id, code or Project instance')

		self.query = self.query.filter(clause)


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
			CLS = self.entity_class
			if seq_ids:
				if len(seq_ids)==1:
					self.query = self.query.filter(CLS.sequence_id==seq_ids[0])
				else:
					# bang in bong
					self.query = self.query.filter(or_(*[CLS.sequence_id==id for id in seq_ids]))

			elif seqnames:
				if CLS.__tablename__ != 'Shot':
					raise ValueError('seqnames can only be used with Shot queries')
				if len(seqnames)==1:
					self.query = self.query.filter(m.Shot.seqname==seqnames[0])
				elif len(seqnames)>1:
					self.query = self.query.filter(or_(*[m.Shot.seqname==seqname for seqname in seqnames]))


	def add_linked(self, linked):
		if linked and linked.get('Task'):
			import qshot.sql._find.find_tasks as f
			self.query = f._find_shots_by_task__aw_yeah(self.entity_type,
			                                            self.query, linked['Task'])


	def print_(self, separator=''):
		if separator:
			print '-'*80
		sqh.print_query(self.query)

	def all(self):
		#if not self._result:
		tm = time.time()
		self._result = self.query.all()
		self.time = time.time()-tm
		return self._result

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
		import qshot.api.query_condition as query_condition
		if CONFIG.debug['reload_query_condition']:
			reload(query_condition)
		return query_condition.do_condition(self, E, condition)


class DateQuery(object):
	def __init__(self, query, args):
		self.args = args
		self.query = query
##		self.add_dates()
##
##	def add_dates(self):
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

			if what == 'ip':
				if when == 'on':
					q = q.filter(start<=date, end>=date)
				elif when == 'before':
					q = q.filter(end < date)
				elif when == 'after':
					q = q.filter(start > date)

			elif what == 'start':
				if when == 'on':
					q = q.filter(start == date)
				elif when == 'before':
					q = q.filter(start < date)
				elif when == 'after':
					q = q.filter(start > date)

			elif what == 'end':
				if when == 'on':
					q = q.filter(end == date)
				elif when == 'before':
					q = q.filter(end < date)
				elif when == 'after':
					q = q.filter(end > date)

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

##def _add_filters(entity_class, query, filters):
##	from qshot.sql._find.fancy_find import do_condition
##	basj = entity_class.do_condition(entity_class, filters)
##	return query.filter(basj)


