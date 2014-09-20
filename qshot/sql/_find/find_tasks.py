# set sys.path
import os, imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import time
from sqlalchemy import or_, and_
import qshot.lib.helpers as h
import qshot.sql.model as m
import qshot.sql.api as api
import qshot.sql.config as config
import qshot.sql.helpers as sqh
#import qshot.sql._find.helpers as fh
import qshot.sql._find.fancy_find as ff

import qshot.loggers
_LOG = qshot.loggers.register_logger(qshot.loggers.get_logname(__file__))


def find_tasks(entity_type, project, task_filters,
               comments='',  # assignee=None, status='', start_date, due_date
               fields=None, return_query=False):
	_LOG.debug(h.unicode_hack(filters)) # breakpoint

	if not any([(t.get('status') or t.get('assignee')) for t in task_filters]):
		return []

	and_project_entity = None
	if project and entity_type:
		and_project_entity = and_(fh.filter_project(m.Task, project),
		                          getattr(m.Task, entity_type.lower()+'_id') != None)

	task_ids = []
	def assignee_condition(x):
		if isinstance(x, basestring):
			return m.Task.usernames==x
		elif isinstance(x, (list,tuple)):
			return m.Task.usernames.in_(x)#or_([m.Task.usernames==usr for usr in x])

	task_conditions = []
	for t in task_filters:
		if t.get('status') and t.get('assignee'):
			if t.get('step'):
				task_conditions.append(and_(m.Task.step==t['step'],
					                        m.Task.status==t['status'],
					                        assignee_condition(t['assignee'])))
			else:
				task_conditions.append(and_(m.Task.status==t['status'],
					                        assignee_condition(t['assignee'])))

		elif t.get('status'):
			if t.get('step'):
				task_conditions.append(and_(m.Task.step==t['step'],
			                            m.Task.status==t['status']))
			else:
				task_conditions.append(m.Task.status==t['status'])

		elif t.get('assignee'):
			if t.get('step'):
				task_conditions.append(and_(m.Task.step==t['step'],
				                            assignee_condition(t['assignee'])))
			else:
				task_conditions.append(assignee_condition(t['assignee']))

	if fields:
		fields = fh.get_query_fields(m.Task, fields)
		query = m.Task.query(*fields)
	else:
		query = m.Task.query()

	if and_project_entity is not None:
		query = query.filter(and_project_entity)
	if task_conditions:
		query = query.filter(or_(*task_conditions))
	if comments:
		query = query.filter(or_(*task_conditions))

	if return_query:
		return query

	return query.all()

def cleanup_task_filters(task_filters):
	'''Checks given filters to check if there' actually anything in each entry.
	This is mainly for use when queries are sent from guis, where filter
	values may actually be empty.'''
	return task_filters  # breakpoint
##	clean = []
##	for entry in task_filters:
##		entry2 = {}
##		if 'step' not in entry:
##			raise ValueError('step must be set for task row filters thingy')
##		entry2 = {'step': entry['step']}
##		# todo: Demand step w taskrowfilters. Need to pass global filters for general shit balooba
##		# oh and think of better terminology
##
##		for k in ('status', 'assignee', 'start_date', 'due_date', 'priority'):
##			if entry.get(k):
##				entry2[k] = entry[k]
##		if len(entry2)>1:
##			clean.append(entry2)
##
##	return clean


def _find_shots_by_task__aw_yeah(entity_type, shot_query, task_filters):
	_LOG.debug(h.unicode_hack(task_filters))  # breakpoint
##	import qshot.sql._find.find_tasks as f
##	#prinxt 'reload qshot.sql._find.find_tasks'
##	#re load(f)
##	#return f.find_shots_by_task(*args, **kwargs)
##	def find_shots_by_task(project, task_filters, shot_query=None, return_query=False):
##	#task_filters = cleanup_task_filters(task_filters)
##	if not task_filters:
##		raise ValueError('yo, dude. no task filters')
##		#return return_query and query or []
##	tm = time.time()

##	task_query = find_tasks('Shot', project, task_filters, return_query=True)
##	if not task_query:
##		if return_query:
##			return query
##		else:
##			return []
##
##	task_query2 = task_query.subquery()

##	if query is None:
##		query = m.Shot.query

	# if just one comdition, shouldnt need to do this as loop,
	# but hafta deal w user conditions. handle later
	# if len(task_filters['conditions'])==1:
	#ffilters = ff.do_condition(m.Task, task_filters)
	#task_query = m.Task.query().filter(ffilters)
	#shot_query = shot_query.join(task_query.subquery())
	#else:
	table = m.TABLES[entity_type]

	from sqlalchemy.orm import aliased
	for group_of_clauses in task_filters['conditions']:
		user_clause = None
		group_of_clauses_except_user = {'operator': group_of_clauses['operator'],
	                                    'conditions': []}
		for clause in group_of_clauses['conditions']:
			if clause[0] == 'task_assignees':
				user_clause = clause
			else:
				group_of_clauses_except_user['conditions'].append(clause)
		alias = aliased(m.Task)
		ffilters = ff.do_condition(alias, group_of_clauses_except_user)
		shot_query = shot_query.join(alias, table.tasks).filter(ffilters) # what if we want left outer and stuff like that

		if user_clause:
			if isinstance(user_clause[2][0]['id'], str):
				# solan breakdown hack 986598
				shot_query = shot_query.filter(alias.usernames==user_clause[2][0]['id'])
			else:
				user_alias = aliased(m.User)
				user_id = user_clause[2][0]['id']
				shot_query = shot_query.join(user_alias, alias.users)\
				                                 .filter(user_alias.id==user_id)
	#	raise Exception, 'KUKEN'

	#task_query = ff.fancy_find(m.Task, task_filters)
	#prinxt '*'*80
	#prinxt 'ff.fancy_find: ', sqh.print_query(task_query)

##	for fil in task_filters:
##		task_query = find_tasks('Shot', project, [fil], return_query=True)
	#shot_query = shot_query.join(task_query.subquery())
	#prinxt '='*80
	#prinxt 'ff.fancy_find2: ', sqh.print_query(shot_query)

	#if return_query:
	#	return task_query
	#result = task_query.all()
	#prinxt 'find_shots_by_task', time.time()-tm
	return shot_query

def find_shots_by_task(project, task_filters, query=None, return_query=False):
	_LOG.debug(h.unicode_hack(task_filters)) # breakpoint

	task_filters = cleanup_task_filters(task_filters)
	if not task_filters:
		return return_query and query or []
	tm = time.time()

##	task_query = find_tasks('Shot', project, task_filters, return_query=True)
##	if not task_query:
##		if return_query:
##			return query
##		else:
##			return []
##
##	task_query2 = task_query.subquery()

	if query is None:
		query = m.Shot.query()

	task_query = ff.fancy_find(m.Task, task_filters)
#	prinxt 'ff.fancy_find: ', sqh.print_query(task_query)

##	for fil in task_filters:
##		task_query = find_tasks('Shot', project, [fil], return_query=True)
	query = query.join(task_query.subquery())
#	prinxt 'ff.fancy_find2: ', sqh.print_query(query)

##	if return_query:
##		return task_query
##	result = task_query.all()
##	prinxt 'find_shots_by_task', time.time()-tm
##	return result


##def FIND_FUCKERS(entity_type, filters):
##	E = None
##	if entity_type=='Task':
##		E = m.Task
##
##	SHUTUP = []
##	for filt in filters:
##		sqa_conditions = do_condition(E, cond)#for cond in filt['conditions']
##	if filters['operator']=='and':
##		kuk = or_(sqa_conditions)
##	else:
##		kuk = and_(sqa_conditions)
##
##	query = E.query().filter(*SHUTUP)
##	sqh.print_query(query)
##
##	return query


##TAB = 0

##		if condition['operator']=='and':
##			sqa_clauses.append(and_(yet_another))
##		else:
##			sqa_clauses.append(or_(yet_another))

#		return sqa_clauses

	return sqa_clauses

def dilldall(attrs):
	_LOG.debug(h.unicode_hack(attrs))  # breakpoint
	KLAUS_KNEGG = None
	#prinxt '   b', condition
	for	field, fucktwad, value in attrs:
		#for clause in condition['conditions']:
		if field=='status':
			if len(value)==1:
				KLAUS_KNEGG = (E.status==value[0])
			else:
				KLAUS_KNEGG = (E.status.in_(value))
		if field=='project_id':
			KLAUS_KNEGG = (E.project_id==value)
		if field=='link_type':
			KLAUS_KNEGG = (E.shot_id!=None)

	return KLAUS_KNEGG



##		final_query = False
##		if isinstance(yet_anothers, list) \
##		   and isinstance(yet_anothers[0], dict):
##			final_query = True
##			anal_kuk = yet_anothers[:]
##			for i, kuk in enumerate(yet_anothers):
##				if isinstance(kuk['clause'], list) and len(kuk['clause'])==1:
##					yet_anothers[i] = kuk['clause'][0]
##				else:
##					yet_anothers[i] = kuk['clause']




def do_condition(E, condition):
	_LOG.debug(h.unicode_hack(condition)) # breakpoint
	sqa_clauses = []

	if isinstance(condition, dict):
		print '\nCONDITION:', condition
		yet_anothers = []
		for cond in condition['conditions']:
			print '    do_condition: ',cond
			yet_anothers.append(do_condition(E, cond))

		if len(yet_anothers)==1:
			print 'a1'
			#if len(yet_anothers[0])==1:
			thing = yet_anothers[0]
			text = sqh.format_query(E._query_include_retired().filter(thing)).split('WHERE')[1].replace('\n',' ').replace('\t',' ')

		else:
			and_or = (or_, and_)[condition['operator']=='and']
			thing  = and_or(*yet_anothers)
			print 'a2', and_or
			text = sqh.format_query(E._query_include_retired().filter(*thing)).split('WHERE')[1].replace('\n',' ').replace('\t',' ')

		print text
		#thing.TEXT = text
		return thing
		#prinxt text
##		thing.TEXT =  text
##		thing.CONDITION = condition
##		else:
##			or_thing = or_(yet_anothers)
##			text = sqh.format_query(E._query_include_retired().filter(*or_thing)).split('WHERE')[1].replace('\n',' ').replace('\t',' ')
##			prinxt 'a3', text
##			if final_query:
##				return or_thing
##			return {'text':text, 'condition': condition, 'clause': or_thing}

	else:
		KLAUS_KNEGG = None
		#prinxt '   b', condition
		field, fucktwad, value = condition
		field = getattr(E, field)
		#for clause in condition['conditions']:
		#if field=='status':
		if isinstance(value, (list,tuple)):
			if len(value)==1:
				KLAUS_KNEGG = (field==value[0])
			else:
				KLAUS_KNEGG = (field.in_(value))
		else:
			KLAUS_KNEGG = (field==value)
##		elif field=='project_id':
##			KLAUS_KNEGG = (E.project_id==value)
##		if field=='link_type':
##			KLAUS_KNEGG = (E.shot_id!=None)

		return KLAUS_KNEGG

if __name__=='__main__':
	import qshot.sql.model as m
	filters = do_condition(m.Task, {'operator': 'any',
	                                'conditions': [{
	                                    'operator': 'and',
	                                    'conditions': [['status', 'is', ['ip']],
	                                                   ['step', 'is', ['anim']]]
	                                   },{
	                                    'operator': 'and',
	                                    'conditions': [['status', 'is', ['fin']],
	                                                   ['step', 'is', ['comp']]]}]})
	query = m.Task._query_include_retired().filter(filters)#.all()
	sqh.print_query(query)
