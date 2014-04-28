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
