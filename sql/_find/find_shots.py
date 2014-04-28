import time
import pprint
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
##
##def find_shots2(*args, **kwargs):
##	return _FIND_SEQ_SHOT('Shot', *args, **kwargs)
##
##def _FIND_SEQ_SHOT(entity_type, project, db_filters=None,
##                   exclude_omitted=True,
##                   return_query=False,
##                   print_query = CONFIG2.sql_prettyprint_select):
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
##
##	return db_entities

def find_shots(*args, **kwargs):
	tm = time.time()
	builder = QuerySet('Shot', *args, **kwargs)

	if kwargs.get('print_query'):
		builder.print_()

	if kwargs.get('return_query'):
		return builder

	db_entities = builder.query.all()

	message = ('found %i entities in %s seconds' \
	           % (len(db_entities), round(time.time()-tm, 3)))
	__debug(message)

	return db_entities




##import sqlalchemy.orm
###class QuerySet(sqlalchemy.orm.query.Query):
##class QuerySet(sqlalchemy.orm.query.Query):
####	def __new__(self, *args):
####		self.entity_class = [m.Sequence, m.Shot][args[0]=='Shot']
##		return super(QuerySet, self).__new__(self.entity_class)
##
##	def __init__(self,  entity_type):
##		#self.entity_class = [m.Sequence, m.Shot][entity_type=='Shot']
##		super(QuerySet, self).__init__(self.entity_class)
##		self.query = self
##
##	def add_filters(self,
##	             project = None,
##	             all_seqs = False,
##	             exclude_omitted = True,
##	             print_query = CONFIG2.sql_prettyprint_select,
##	             seqnames = None,
##	             comments = '', # kwargs!
##	             linked = None,
##	             **kwargs
##                ):




import sqlalchemy.orm
sqlalchemy.orm.query.Query
class QuerySet(object):

	def __init__(self,
	             entity_type,
	             project = None,
	             all_seqs = False,
	             exclude_omitted = True,
	             print_query = CONFIG2.sql_prettyprint_select,
	             seqnames = None,
	             comments = '', # kwargs!
	             linked = None,
	             **kwargs
                ):
		#__debug('1: %s, %s' % (projectname, seqname))
		self.args = locals().copy()
		tm = time.time()
		print 'QuerySet(**%s)'%pprint.pformat(self.args)
		del(self.args['self'])
		if CONFIG2.print_calls['sql.find.find_shots']:
			print 'qshot.sql._find._FIND_SEQ_SHOT(**%s)' % pprint.pformat(locals())
		#filter_linked = filter_linked or {}

		self.entity_class = [m.Sequence, m.Shot][entity_type=='Shot']
		self.query = self.entity_class.query()

		self.add_project(project)
		self.exlude_omitted(exclude_omitted)
		self.add_sequences(all_seqs, seqnames)
		self.add_linked(project, linked)

		if comments: # kwargs
			self.query = self.query.filter(m.Shot.comments==comments)

		self.query = self.query.order_by(m.Shot.code)

		#if print_query:
		print '-'*80
		print __file__#'-'*80
		sqh.print_query(self.query)
		print '-'*80

	def all(self):
		return self.query.all()


	def exlude_omitted(self, exclude_omitted):
		if not exclude_omitted:
			raise NotImplementedError('exclude_omitted')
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


	def add_sequences(self, all_seqs, seqnames):
		if not all_seqs:
			seqnames = seqnames or []
			if len(seqnames)==1:
				self.query = self.query.filter(m.Shot.seqname==seqnames[0])
			elif len(seqnames)>1:
				self.query = self.query.filter(or_(*[m.Shot.seqname==seqname for seqname in seqnames]))


	def add_linked(self, project, linked):
		if linked.get('Task'):
			import qshot.sql._find.find_tasks as f
			reload(f)
			self.query = f._find_shots_by_task__aw_yeah(self.query, linked['Task'])

##			self.query = find_shots_by_task(project, linked['Task'],
##				                       query=self.query, return_query=True)


	def print_(self):
		print '-'*80
		sqh.print_query(self.query)


class ShotQuery(QuerySet):
	def add_sequences(self, all_seqs, seqnames):
		if not all_seqs:
			seqnames = seqnames or []
			if len(seqnames)==1:
				self.query = self.query.filter(m.Shot.seqname==seqnames[0])
			elif len(seqnames)>1:
				self.query = self.query.filter(or_(*[m.Shot.seqname==seqname for seqname in seqnames]))




##def find_shots_by_task(shot_query, task_filters):
##	import qshot.sql._find.find_tasks as f
##	reload(f)
##	return f.find_shots_by_task(shot_query, task_filters)


if __name__=='__main__':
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
	result = query.all()
	result