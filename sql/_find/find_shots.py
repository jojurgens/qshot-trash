import time
import pprint
from datetime import date, timedelta
from qshot.loggers import register_logger
__debug = register_logger('qshot.sql.find').debug
__critical = register_logger('qshot.sql.find').critical

from sqlalchemy import or_, and_
import qshot.config2 as CONFIG2
import qshot.lib.helpers as h
import qshot.sql.helpers as sqh
import qshot.sql.model as m
from qshot.sql.session import SESSION
import qshot.sql._find.helpers as fh

import pprint




def find_seqs(project, fields=None):
	return QuerySet('Sequence', project, fields)
find_sequences = find_seqs

def find_tasks(conditions=None, dates=None):
	if not dates: # TEMP HACK - DONT LOAD ALL
		if len(conditions['conditions'])==2\
		   and sorted([conditions['conditions'][0][0],conditions['conditions'][1][0]]):
			conditions['conditions'].append(['status', 'is', ['ip','rev','apr','rej']])

	queryset = QuerySet('Task', conditions)
	q = queryset.query

	start = m.Task.start_date
	end   = m.Task.due_date

	if dates:
		date, what, when, custom = \
		    dates.get('date'), dates.get('what'), dates.get('when'), dates.get('custom')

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



	sqh.print_query(q)
	print '\n\n'

	rows = q.all()
	result = [e.extract() for e in rows]
	count = {'total': len(result), 'returned': len(result), 'limit': None} # not implemented
	return count, result
##
##def find_shots2(*args, **kwargs):
##	return _FIND_SEQ_SHOT('Shot', *args, **kwargs)
##
##def _FIND_SEQ_SHOT(entity_type, project, db_filters=None,
##                   exclude_omitted=True,
##                   return_query=False,
##                   print_query = CONFIG2.sql_prettyprint_seoect):
##	#__debug('1: %s, %s' % (projectname, seqname))
##	tm = time.time()
##	if CONFIG2.print_calls['sql.find.find_shots']:
##		print 'qshot.sql._find._FIND_SEQ_SHOT(**%s)' % pprint.pformat(locals())
##
##	if db_filters is not None and not isinstance(db_filters, dict):
##		raise TypeError('db_filters')
##
##	db_filters = db_filters or {}
##	db_filters = db_filters.copy()
##
##	CLASS = [m.Sequence, m.Shot][entity_type=='Shot']
##	query = CLASS.query()
##
##	if project:
##		query = query.filter(fh.filter_project(m.Shot, project))
##
##	if not exclude_omitted:
##		raise NotImplementedError('exclude_omitted')
##		query = query.filter(or_(CLASS.status!='omt', CLASS.status==None))
##
##	if entity_type=='Shot' and not db_filters.get('all_seqs'):
##		#if seqname: # shot only
##		#	query = query.filter(m.Shot.seqname==seqname)
##		seqnames = db_filters.get('seqnames', [])
##		if len(seqnames)==1:
##			query = query.filter(m.Shot.seqname==seqnames[0])
##		elif len(seqnames)>1:
##			query = query.filter(or_(*[m.Shot.seqname==seqname for seqname in seqnames]))
##
##		if db_filters.get('comments'): # kwargs
##			query = query.filter(m.Shot.comments==db_filters['comments'])
##
##		if db_filters.get('tasks'):
##			query = find_shots_by_task(project, db_filters['tasks'],
##			                           query=query, return_query=True)
##
##	query = query.order_by(m.Shot.code)
##
##	if print_query:
##		print '-'*80
##		sqh.print_query(query)
##
##	if return_query:
##		return query
##
##	db_entities = query.order_by(CLASS.code).all()
##
##	message = ('found %i entities in %s seconds' \
##	           % (len(db_entities), round(time.time()-tm, 3)))
##	__debug(message)
#import pprint
#print pprint.pformat

##def find_shots(*args, **kwargs):
##	tm = time.time()
##	builder = QuerySet('Shot', *args, **kwargs)
##
##	if kwargs.get('print_query'):
##		builder.print_()
##
##	if kwargs.get('return_query'):
##		return builder
##
##	if kwargs.get('return_query'):
##		return builder
##
##	db_entities = builder.query.all()
##
##	message = ('found %i entities in %s seconds' \
##	           % (len(db_entities), round(time.time()-tm, 3)))
##	__debug(message)
##
##	return db_entities




import sqlalchemy.orm
sqlalchemy.orm.query.Query
class QuerySet(object):

	def __init__(self,
	             entity_type,
	             conditions = None,
	             linked = None,
	             text_search = None,
	             project = None,
	             all_seqs = False, # SHOT ONLY
	             exclude_omitted = True,
	             fuck_bang_boing = None,
	             print_query = CONFIG2.print_calls['sql.find.find_shots - query'],
	             sequences = None,
	             comments = '', # kwargs!
	             joinedload = None,
	             lazyload = None,
	             **kwargs
                ):
		#__debug('1: %s, %s' % (projectname, seqname))
		self.args = locals().copy()
		self.entity_type = entity_type
		tm = time.time()
		#print 'QuerySet(**%s)#2921' % pprint.pformat(self.args, width=666)
		del(self.args['self'])

		if CONFIG2.print_calls['sql.find.find_shots - args']:
			print 'qshot.sql._find._FIND_SEQ_SHOT(**%s)' % pprint.pformat(locals())

		conditions = conditions or {}
##		if not isinstance(conditions, (list, tuple, dict)):
##			raise TypeError('conditions')

		CLS = self.entity_class = m.TABLES[entity_type]
		self.query = CLS.query(joinedload=joinedload, lazyload=lazyload)

		if project:
			self.add_project(project)

		self.exlude_omitted(exclude_omitted)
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

		if conditions not in (None, -666, {}):
			self.query = _add_filters(self.entity_class, self.query, conditions)

		self.query = self.query.order_by(CLS.code)

		if print_query:
			print '-'*80
			print __file__ + ' # e30e4j'
			sqh.print_query(self.query)
			print '-'*80

	def all(self):
		return self.query.all()

	def exlude_omitted(self, exclude_omitted):
		if not exclude_omitted:
			raise NotImplementedError('exclude_omitted')
		#if hasattr(self.entity_class, 'status'):
		self.query = self.query.filter(or_(self.entity_class.status!='omt',
		                                   self.entity_class.status==None))


	# bump to super
	def add_project(self, project):
		condition = None
		cls__project_id = getattr(self.entity_class, 'project_id')

		if isinstance(project, (int,long)):
			condition = cls__project_id==project
		elif isinstance(project, (basestring)):
			# todo: cache project names - NO, just pass the project id you sucker
			project = m.Project.query().filter(m.Project.code==project).one()
			condition = cls__project_id==project.id
		elif isinstance(project, m.Project):
			condition = cls__project_id==project.id
		else:
			raise TypeError('project argument must be id, code or Project instance')

		self.query = self.query.filter(condition)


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

##			self.query = find_shots_by_task(project, linked['Task'],
##				                       query=self.query, return_query=True)


	def print_(self):
		print '-'*80
		sqh.print_query(self.query)


class ShotQuery(QuerySet):
	def shot_add_sequences(self, all_seqs, seqnames):
		if not all_seqs:
			seqnames = seqnames or []
			if len(seqnames)==1:
				self.query = self.query.filter(m.Shot.seqname==seqnames[0])
			elif len(seqnames)>1:
				self.query = self.query.filter(or_(*[m.Shot.seqname==seqname for seqname in seqnames]))


def _add_filters(entity_class, query, filters):
	from qshot.sql._find.fancy_find import do_condition
	basj = do_condition(entity_class, filters)
	return query.filter(basj)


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

##print 'previous week',get_week(-1)
##print 'this week', get_week()
##print 'next week', get_week(1)


def get_days_in_month(year=None, month=None, offset=None):
	import calendar
	year = year or date.today().year
	month = month or date.today().month
	if offset>0 and month==12:
		# fix this in december
		print 'month offset error'
	days = calendar.monthrange(year,month+offset)
	return date(year, month+offset, days[0]), date(year, month+offset, days[1])

##print '-1', get_days_in_month(offset=-1)
##print ' 0', get_days_in_month()
##print ' 1', get_days_in_month(offset=1)
##print ' 1', get_days_in_month(offset=2)
##print ' 1', get_days_in_month(offset=3)
##print ' 1', get_days_in_month(offset=4)



##def find_shots_by_task(shot_query, task_filters):
##	import qshot.sql._find.find_tasks as f
##	reload(f)
##	return f.find_shots_by_task(shot_query, task_filters)


if __name__=='__main__':
	"""
	query = QuerySet(**{
	              'entity_type': 'Shot',
	              'project': 'solan',
	              'seqnames': [u'q012.0', u'q013.0'],
	              'all_seqs': False,
	              'comments': '',
	              'exclude_omitted': True,
	              'kwargs': {},
	              'linked': {'Task': [{'assignee': '', 'status': '', 'step': 'fx'},
	                                  {'assignee': 'Even', 'status': 'apr', 'step': 'comp'},
	                                  {'assignee': '', 'status': '', 'step': 'clean'}]},
	              'print_query': False,
	              'tm': 1369475702.8859999})
	"""
	query = QuerySet(**{
	    'all_seqs': False,
	    'comments': '',
	    'linked': {'Task': {
	        'conditions': [
	            {'conditions': [
	                ['status', 'is', [{'entity_type': 'Status', 'code': 'cmpt', 'id': 10}]],
	                ['step', 'is', 'light'],
	                ['projectname', 'is', 'big_buck_bunny'],
	                ['link_type', 'is', 'Shot']],
	             'operator': 'and'},
	            {'conditions': [['task_assignees', 'is', [{'id': 61, 'name': u'Klaus Sandvik', 'type': 'Shot'}]],
	                            ['status', 'is', [{'entity_type': 'Status', 'code': 'ip', 'id': 6}]],
	                            ['step', 'is', 'comp'],
	                            ['projectname', 'is', 'big_buck_bunny'],
	                            ['link_type', 'is', 'Shot']],
	             'operator': 'and'}],
	        'operator': 'or'}},
	    'project': 'big_buck_bunny',
	    'seqnames': []})
	result = query.all()
	result


