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
import qshot.sql.model as m
import qshot.sql.helpers as sqh


def do_condition(E, condition):
	sqa_clauses = []

	if isinstance(condition, dict):
#		print '\nCONDITION:', condition
		yet_anothers = []
		for cond in condition['conditions']:
#			print '    do_condition: ',cond
			yet_anothers.append(do_condition(E, cond))

		if len(yet_anothers)==1:
#			print 'a1'
			#if len(yet_anothers[0])==1:
			thing = yet_anothers[0]
			text = sqh.format_query(E._query_include_retired().filter(thing)).split('WHERE')[1].replace('\n',' ').replace('\t',' ')
		else:
			and_or = (or_, and_)[condition['operator']=='and']
			thing  = and_or(*yet_anothers)
#			print 'a2', and_or
			text = sqh.format_query(E._query_include_retired().filter(*thing)).split('WHERE')[1].replace('\n',' ').replace('\t',' ')

		print text
		return thing
	else:
		KLAUS_KNEGG = None
		field, fucktwad, value = condition

		field = getattr(E, field)

		if isinstance(value, (list,tuple)):
			if any([isinstance(v, (list, tuple)) for v in value]):
				raise TypeError('filters contain list inside a list')
			values = []
			for v in value:
				try:
					# sooooo hacky
					if v.code:
						v = v.code
				except:
					pass
				if isinstance(v, dict):
					values = v['code'] # haha
				else:
					values.append(v)

			if len(values)==1:
				KLAUS_KNEGG = field==values[0]
			else:
				KLAUS_KNEGG = field.in_(values)

		elif isinstance(value, dict):
			KLAUS_KNEGG = field==value['code'] # haha

		else:
			KLAUS_KNEGG = field==value

		return KLAUS_KNEGG

def fancy_find(entity_class, filters):
	ffilters = do_condition(entity_class, filters)
	return entity_class._query_include_retired().filter(ffilters)

if __name__=='__main__':
	import qshot.sql.session 
	import qshot.sql.model as m
	"""
	filters = do_condition(m.Task, {'conditions': [{'conditions': 
	                                                [['status', 'is', [{'entity_type': 'Status', 'code'='cmpt', 'id': 10}]],
                                                    ['step', 'is', 'light'],
                                                    ['projectname', 'is', 'big_buck_bunny'],
                                                    ['link_type', 'is', 'Shot']],
                                     'operator': 'and'},
                                    {'conditions': [['status', 'is', [{'entity_type': 'Status', 'code'='ip', 'id': 6}]],
                                                    ['step', 'is', 'comp'],
                                                    ['projectname', 'is', 'big_buck_bunny'],
                                                    ['link_type', 'is', 'Shot']],
                                     'operator': 'and'}],
                     'operator': 'or'})
	"""
	#query = m.Task._query_include_retired().filter(filters)#.all()
	#sqh.print_query(query)
	S, T = m.Shot, m.Task
	
	"""
	>>> from sqlalchemy.orm import aliased
	>>> adalias1 = aliased(Address)
	>>> adalias2 = aliased(Address)
	SQL>>> for username, email1, email2 in \
	...     session.query(User.name, adalias1.email_address, adalias2.email_address).\
	...     join(adalias1, User.addresses).\
	...     join(adalias2, User.addresses).\
	...     filter(adalias1.email_address=='jack@google.com').\
	...     filter(adalias2.email_address=='j25@yahoo.com'):
	...     print username, email1, email2      
	jack jack@google.com j25@yahoo.com
	"""
	from sqlalchemy.orm import aliased
	Task2 = aliased(m.Task)
	query = m.Shot().query().filter(S.projectname=='big_buck_bunny')
		
	A =  aliased(m.Task)
	query = query.join(A, S.tasks).filter(A.step=='anim', A.status=='fin')
	
	A =  aliased(m.Task)
	query = query.join(A, S.tasks).filter(A.step=='comp', A.status=='rdy')
	
	query = query.join(m.User, A.users).filter(m.User.shortname=='Rasmus')
	
	sqh.print_query(query)
	result = query.all() # 9.7, 8, 9
	for r in  result:
		print '\t', r.ID 
		

		
	#.join(Task1, S.tasks).filter(Task1.status=='cmpt', Task1.step=='light')\
	#.join(Task2, S.tasks).filter(Task2.status=='ip', Task2.step=='comp')
	result = query.all()
	
	sqh.print_query(query)

	task_query = m.Task.query(T.id).filter(m.or_(
	    m.and_(T.status=='cmpt', T.step=='light'),
	    m.and_(T.status=='ip', T.step=='comp')))
	tasks = task_query.all()
	sqh.print_query(task_query)
	'''
	Document.tags.any(Tag.id.in_([t.id for t in tag_list])).

	A join could be more performant, which would be:
	
	query.join(Document.tags).filter(Tag.id.in_([t.id for t in tag_list]))
	'''
	# more readable
	joined_query = query.filter(m.Shot.tasks.any(T.id.in_([t.id for t in tasks])))
	sqh.print_query(joined_query)
	aaa = joined_query.all()
	    
	#shotquery = m.Shot.query().filter(m.Shot.projectname=='big_buck_bunny').
	
	#task_query = m.Task.query().filter(m.Task.status=='fin',
	#sqh.print_query(query)
	
	123
