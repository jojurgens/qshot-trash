import time
import pprint
import datetime as dt
from datetime import date, timedelta
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)
__debug = register_logger(_LOGNAME).debug
__critical = register_logger(_LOGNAME).critical

from sqlalchemy import or_, and_
import qshot.config2 as CONFIG2
import qshot.lib.helpers as h
import qshot.sql.helpers as sqh
import qshot.sql.model as m
from qshot.sql.session import SESSION
import qshot.sql._find.helpers as fh

import pprint



def find_seqs(project, columns=None):
	raise Exception('blah blah blah')
	return QuerySet('Sequence', project, columns)
find_sequences = find_seqs

def find_tasks(conditions=None,
               dates=None,
               columns=None,
               group_by=None,
               order_by=None,
               exclude_omitted=True,
               joinedload=None):
	if conditions and not dates: # TEMP HACK - DONT LOAD ALL
		if len(conditions['conditions'])==2\
		   and sorted([conditions['conditions'][0][0],conditions['conditions'][1][0]]):
			conditions['conditions'].append(['status', 'is', ['ip','rev','apr','rej']])

	queryset = QuerySet('Task', conditions,
	                    columns = columns,
	                    group_by = group_by,
	                    order_by = order_by,
	                    exclude_omitted = exclude_omitted,
	                    joinedload = joinedload)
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

	queryset.query = q
	return queryset


##	sqh.print_query(q)
##	print '\n\n'
##
##	rows = q.all()
##	if not fields:
##		result = [e.extract() for e in rows]
##	else:
##		result = []
##		for r in rows:
##			row_data = {}
##			for i, f in enumerate(fields):
##				#if isinstance(f, sqlalchemy.sql.functions
##				if hasattr(f, 'parententity'):
##					key = '%s.%s' % (f.parententity.mapped_table.key, f.key)
##				elif hasattr(f, 'name'):
##					key = str(f)
##				row_data[key] = r[i]
##			result.append(row_data)
##
##	result = {
##		    'size_total': len(result),
##		    'size_result': len(result),
##		    'rows': rows,
##		    'result': result,
##		    'limit': None,
##	        'query': q
##		    }
##	return result

##		return {
##		    'count': len(result)
##		    'returned': len(result)
##	rows = q.all()
##	result = [e.extract() for e in rows]
##	count = {'total': len(result), 'returned': len(result), 'limit': None} # not implemented
##	return count, result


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
		#print 'QuerySet(**%s)#2921' % pprint.pformat(self.args, width=666)

		if CONFIG2.print_calls['sql.find.find_shots - args']:
			print 'qshot.sql._find._FIND_SEQ_SHOT(**%s)' % pprint.pformat(locals())

		conditions = conditions or {}
##		if not isinstance(conditions, (list, tuple, dict)):
##			raise TypeError('conditions')

		CLS = self.entity_class = m.TABLES[entity_type]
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

		if conditions not in (None, -666, {}):
			self.query = _add_filters(self.entity_class, self.query, conditions)

		self.query = self.query.order_by(CLS.code)

		if group_by:
			self.query = self.query.group_by(group_by)

		if print_query or 1:
			print '-'*80
			print __file__ + ' # e30e4j'
			sqh.print_query(self.query)
			print '-'*80
		self.query

	def all(self):
		return self.query.all()

##	def exlude_omitted(self):
##		#if not exclude_omitted:
##		#	raise NotImplementedError('exclude_omitted')
##		#if hasattr(self.entity_class, 'status'):
##		self.query = self.query.filter(or_(self.entity_class.status!='omt')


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

		#	sqh.print_query(q)
	#print '\n\n'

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


##	rows = q.all()
##	if not columns:
##		result = [e.extract() for e in rows]
##	else:
##		result = []
##		for r in rows:
##			row_data = {}
##			for i, f in enumerate(columns):
##				key = '%s.%s' % (f.parententity.mapped_table.key, f.key)
##				row_data[key] = r[i]
##			result.append(row_data)

##	result = {
##		    'size_total': len(result),
##		    'size_result': len(result),
##		    'rows': rows,
##		    'result': result,
##		    'limit': None,
##	        'query': q
##		    }
##	return result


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
	from qshot.sql.model import Task, Note
	TASKS = find_tasks({'operator': 'and',
	                    'conditions': [
	                        ['projectname', 'is', [u'big_buck_bunny']],
	                        ['status', 'is', [u'rev']],
	                        ['step', 'is', [u'anim']]]},
	                   #columns=[m.Task.id, m.func.count(m.Note.id)],
	                   group_by = Task.id
	                   )

	def find_notes_by_linked_entity(entity_type, linked_ids, extract=False):
		#LOG('')
		if entity_type=='Note':
			return
		table = m.TABLES[entity_type]

		if isinstance(linked_ids, (int,long)):
			joinedquery = Note.query().join(table.notes)\
			    .filter(table.id==linked_id)
		else:
			joinedquery = Note.query().join(table.notes)\
			    .filter(table.id.in_(linked_ids))
		#sqh.print_query(joinedquery)

		result = joinedquery.all()
		if extract:
			result = [x.extract() for x in result]
		return result

	linked_notes = find_notes_by_linked_entity('Task', [t.id for t in TASKS.result()])
	linked_notes
"""
table actors
id  int  11  primary key auto_increment
name  varchar  30

table movies
id  int  11  primary key auto_increment
name  varchar  30

table actors_movies
actor_id  int  11
movie_id  int  11


select movies.id, movies.name
from movies inner join actors_movies
on actors_movies.movie_id=movies.id
where actors_movies.actor_id=$actor_id
"""

	#NOTES = Note.find(func.count(Note.id), Task.id).filter(Note.task
##	tits = TASKS.all()
##	from qshot.sql.model import Task, Note
##	qququq = TASKS.query.join(m.func.count(m.Note.id))
##	ka = qququq.all()
##	TASKS.print_()
##	ka

##	def find_linked_notes(owner_entity_type, owner_ids):
##		queryset = QuerySet('Note',



##	                        {'date': dt.date(2013, 11, 23),
##	                         'what': 'ip', 'when': 'on'},
##	task_query = find_tasks(None,
##	                        {'date': dt.date(2013, 11, 23),
##	                         'what': 'ip', 'when': 'on'},
##	                        columns = [m.func.count(m.Task.status),
##	                                  m.Task.status],
##	                        group_by = m.Task.status)
##	task_query.all()
####	.filter(
####	    Notes.task_id.in_(['keyword1', ...])
##	print task_query.time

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
##	query = QuerySet(**{
##	    'all_seqs': False,
##	    'comments': '',
##	    'linked': {'Task': {
##	        'conditions': [
##	            {'conditions': [
##	                ['status', 'is', [{'entity_type': 'Status', 'code': 'cmpt', 'id': 10}]],
##	                ['step', 'is', 'light'],
##	                ['projectname', 'is', 'big_buck_bunny'],
##	                ['link_type', 'is', 'Shot']],
##	             'operator': 'and'},
##	            {'conditions': [['task_assignees', 'is', [{'id': 61, 'name': u'Klaus Sandvik', 'type': 'Shot'}]],
##	                            ['status', 'is', [{'entity_type': 'Status', 'code': 'ip', 'id': 6}]],
##	                            ['step', 'is', 'comp'],
##	                            ['projectname', 'is', 'big_buck_bunny'],
##	                            ['link_type', 'is', 'Shot']],
##	             'operator': 'and'}],
##	        'operator': 'or'}},
##	    'project': 'big_buck_bunny',
##	    'seqnames': []})
##	result = query.all()
##	result


