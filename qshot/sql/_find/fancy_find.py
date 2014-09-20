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
from sqlalchemy import or_, and_, not_
import qshot.sql.model as m
import qshot.sql.helpers as sqh


def expand_shotname(text):
	chunks = text.split('%') # breakpoint
	import re
	for i, chunk in enumerate(chunks): # chunk = chunks[0] # and ('q' in chunk or 's' in chunk)\
		if all([x in 'qs.0123456789' for x in chunk])\
	       and len([x for x in re.finditer(chunk, 'q')]) <= 1\
	       and len([x for x in re.finditer(chunk, 's')]) <=1\
	       and any([x in '01234567890' for x in chunk]):

			if 'q' in chunk and 's' in chunk and chunk.startswith('q'):
				seq = chunk.split('q')[1].split('s')[0]
				shot = chunk.split('s')[1]
				chunks[i] = 'q%03d.0_s%03d.0' % (int(seq), int(shot))
			elif chunk.startswith('q'):
				chunks[i] = 'q%03d.0' % (int(chunk[1:]))
			elif chunk.startswith('s'):
				chunks[i] = 's%03d.0' % (int(chunk[1:]))

	return '%'.join(chunks)



def TEXT_SEARCH(self, entity_type, text):
	q = self.query # breakpoint
	text = text.replace('*', '%').replace(' ', '%')
	if entity_type=='Asset':
		if all([x.isdigit() for x in text]):
			q = q.filter(m.or_(m.Asset.id==int(text), m.Asset.sg==int(text)))
		elif len(text) < 3:
			q = q.filter(m.Asset.code.like('{0}%'.format(text)))
		else:
			q = q.filter(m.Asset.code.like('%{0}%'.format(text)))

	elif entity_type=='Task':
		# ADDED AFTER API!!!
		text = text.replace('*','%')
		text = expand_shotname(text)
		text = '%{0}%'.format(text)
		text = text.replace('%%','%')
		q = q.filter(m.Task.code.like(text))

	elif entity_type=='Shot':
		text = text.replace('*','%').replace('%%','%')
		text = expand_shotname(text)
		text = '%{0}%'.format(text)
		text = text.replace('%%','%')
		# print 'TEXT SEARCH', text, (m.Shot.code.like(text))
		q = q.filter(m.Shot.code.like(text))


	elif entity_type=='Version':
		text = text.replace('*','%').replace('%%','%').replace('\\','/')
		text = expand_shotname(text)
		text = '%{0}%'.format(text)
		text = text.replace('%%','%')

		q = q.filter(m.or_(m.Version.code.like(text),
		                   m.Version.name.like(text),
		                   m.Version._errors.like(text),
		                   m.Version.comment.like(text),
		                   m.Version.path_root.like(text)))

	return q






def do_condition(E, condition):
	#{'operator': 'and', 'conditions': [['projectname', 'is', [u'knutsen']], ['status', 'is_not', ['wtg', 'rdy', 'omt', 'fin']], ['status', 'is', ['ip', 'rev', 'apr', 'rej']]]}
	sqa_clauses = []# breakpoint

	if isinstance(condition, dict):
#		prinxt '\nCONDITION:', condition
		yet_anothers = []
		for cond in condition['conditions']:
#			prinxt '    do_condition: ',cond
			yet_anothers.append(do_condition(E, cond))

		if len(yet_anothers)==1:
#			prinxt 'a1'
			#if len(yet_anothers[0])==1:
			thing = yet_anothers[0]
#			text = sqh.format_query(E._query_include_retired().filter(thing))
		else:
			and_or = (or_, and_)[condition['operator']=='and']
			thing  = and_or(*yet_anothers)
###			prinxt 'a2', and_or
##			text = sqh.format_query(E._query_include_retired().filter(*thing))
##		if 'WHERE' in text:
##			text = text.split('WHERE')[1].replace('\n',' ').replace('\t',' ')
##
##		#prinxt text
		return thing
	else:
		clause = None
		field, comparison , value = condition

		field = getattr(E, field)

		# https://groups.google.com/forum/#!topic/sqlalchemy/4SPZWup1-iY
		# april 2014 Assetfile, move to api
		if str(field.property.columns[0].type) == 'DATETIME':
			# temp Assetfile: only search by full date
			date = str(value) # for printing
			a = ' 00:00:00'
			b = ' 23:59:99'
			if comparison in ('>=', 'larger_or_equal'):
				clause =  field >= (date+a)
				return clause
			else:
				raise NotImplementedError('fancy date find')

		if isinstance(value, (list,tuple)):
			if any([isinstance(v, (list, tuple)) for v in value]):
				raise TypeError('filters contain list inside a list')
			values = []
			for v in value:
				# this is slight different in fancy_find
				# not sure which is correct - bug 938937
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
				if comparison =='is':
					clause = field==values[0]
				elif comparison =='is_not':
					clause = not_(field==values[0])
				else:
					raise Exception("Unsupported comparison operator: '%s'"%comparison)

			else:
				if comparison == 'is':
					clause = field.in_(values)
				elif comparison == 'is_not':
					clause = not_(field.in_(values))

		elif isinstance(value, dict):
			clause = field==value['code'] # haha

		else:
			clause = field==value

		return clause




# ONLY used by note_page_scratch.load (i think)
def fancy_find(entity_class, filters):
	ffilters = do_condition(entity_class, filters)# breakpoint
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
