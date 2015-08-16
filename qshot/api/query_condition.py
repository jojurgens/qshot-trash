# -*- coding: utf-8-*-

from sqlalchemy.sql.expression import BooleanClauseList
from sqlalchemy import not_, or_, and_, or_
import qshot.sql.model as m
from qshot import FilterError
##from qshot.api.config import *

"""
api suggestions
find(['a','is','x'],['b','is','y'], operator='or')
find(a=x, b=y, operator='or')
find(a__lt=1, b__lt=2)
find({'a': {'lt': 1}})
find(tasks__status='ip')

find(tasks__users__firstname='jo')
find(['tasks.users.firstname','is','jo'])

clause:
   x=1, y=2
predicate:
   x=1
   column  comparison  value
   COLUMN   =     x
   COLUMN   LIKE  x
   COLUMN   IN    x

clause_operator
predicate_operator

"""
def do_condition(E, condition):
	"""
	``condition`` can either be a complete ENTRY: ::

	    {'operator': 'and',
		'conditions': [['status', 'is', ['rdy']],
	                   ['usernames', 'is', [u'Jo']]]}

	Or just a single condition EXPRESSION: ::

	   ['usernames', 'is', [u'Jo']

	The latter only occurs when this function is called recursively by itself.

	"""
	if isinstance(condition, dict):
		"""If dict, a complete ENTRY"""
		more_conditions = []
		for cond in condition['conditions']:
			# recurse each entry
			if isinstance(cond, list) and cond[0]=='SOLAN_QUCKLINK_HACK':
				continue
			more_conditions.append(do_condition(E, cond))

		if len(more_conditions)==1:
			# it was only a single condition
			thing = more_conditions[0]
		else:
			# More than one, combine into one expression with and/or
			if condition['operator'] == 'all':
				condition['operator'] = 'and' # fuck it for now
			if condition['operator'] == 'any':
				condition['operator'] = 'or' # fuck it for now
			if condition['operator'] not in ('and','or'):
				print ValueError("Operator must be 'and' or 'or'")
			and_or = (or_, and_)[condition['operator'] in ('and','all')]
			thing  = and_or(*more_conditions)
		return thing
	else:
		"""Single condition EXPRESSION - for example ['usernames', 'is', [u'Jo']"""
		clause = None

		# eg field='usernames', comparison='is', value=['Jo']
		field, comparison, value = condition

##		# Values are expected to be passed as lists - if not, just fix quietly.
##		if not isinstance(value, list):
##			value = list(value)
		if field == 'tagstr':
			return tag_hack(getattr(E, field), comparison, value)
		field = getattr(E, field)

		any_or_none_predicate = any_or_none(field, comparison, value)
		if any_or_none_predicate is not None:
			return any_or_none_predicate

		#-----------------------------------------------------------------------
		# https://groups.google.com/forum/#!topic/sqlalchemy/4SPZWup1-iY
		# april 2014 Assetfile, move to api
		# may 2014, moved to api
		if str(field.property.columns[0].type) == 'DATETIME':
			return date(field, comparison, value)
##			date = date_predicate(field, comparison, value)
##			def date_predicate(field, comparison, value)
##			# temp Assetfile: only search by full date
##			date = str(value) # for printing
##			a = ' 00:00:00'
##			b = ' 23:59:99'
##			if comparison in ('>=', 'larger_or_equal'):
##				clause =  field >= (date+a)
##				return clause
##			elif comparison == 'is':
##				return field == date # breakpoint; wasnt returning before
##			else:
##				raise NotImplementedError('fancy date find')

		if isinstance(value, (list,tuple)):
			if any([isinstance(v, (list, tuple)) for v in value]):
				raise TypeError('filters contain list inside a list')
			values = []
			for i, v in enumerate(value):
				# Slightly different in fancy_find
				# not sure which is correct - bug 938937
				if isinstance(v, m.DeclarativeBase):
					v = v.code # fuck no, man
				elif isinstance(v, dict):
					values = v['code'] # oh dear

				else:
					if v == 'none':
						if comparison == 'is':
							values.append(or_(field == '', field == None))
						else:
							values.append(and_(field != '', field != None))
					else:
						values.append(v)

			if len(values)==1:
				if isinstance(values[0], BooleanClauseList):
					clause = values[0]
				elif comparison =='is':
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
			if comparison != 'is':
				print 'comparison error on dict value'
			clause = field==value['code'] # haha

		else:
			if comparison == 'is not':
				print "WARNING: Search operator is 'is_not', not 'is not'"
				comparison = 'is_not'

			if comparison=='is':
				clause = field==value

			elif comparison=='is_null':
				clause = or_(field=='', field==None)

			elif comparison == 'is_not':
				clause = field != value

			elif comparison == 'contains' and value == '*':
					clause = and_(field!='', field!=None)

			elif comparison == 'contains':
				if '*' in value:
					value = value.replace('*','%')
				if not value.startswith('%'):
					value = '%'+value
				if not value.endswith('%'):
					value += '%'
				clause = field.like(value)

			elif comparison == 'not_contains':
				if '*' in value:
					value = value.replace('*','%')
				if not value.startswith('%'):
					value = '%'+value
				if not value.endswith('%'):
					value += '%'
				clause = ~field.like(value)
			else:
				raise Exception("Unsupported comparison operator: '%s'"%comparison)

		return clause


def any_or_none(field, comparison, value):
	if value in (None,''):
		if comparison=='is':
			return m.or_(field==None, field=='')
		elif comparison=='is_not':
			return m.and_(field==None, field=='')
		else:
			raise FilterError("Unsupported operator '%s' for filtering by NULL value"%operator)
	if value in ('- Any', ['- Any']):
		if comparison in ('is','contains'):
			return m.and_(field != '',  field != None) #1
		elif comparison in ('is_not', 'not_contains'):
			return m.or_(field == '',  field == None) #2
		else:
			raise FilterError("Cannot use operator '%s' on NULL query" % comparison)

	elif value in ('- None', ['- None']):
		if comparison in ('is','contains'):
			return m.or_(field == '',  field == None) #2
		elif comparison in ('is_not', 'not_contains'):
			return m.and_(field != '',  field != None) #1
		else:
			raise FilterError("Cannot use operator '%s' on NULL query" % comparison)

	elif value in ('- All', ['- All']):
		raise FilterError("Use 'Any', not 'All'")
	return


def date(field, comparison, value):
	# temp Assetfile: only search by full date
	date = str(value) # for printing
	a = ' 00:00:00'
	b = ' 23:59:99'
	if comparison in ('>=', 'larger_or_equal'):
		return field >= (date+a)
	elif comparison == 'is':
		return field == date # breakpoint; wasnt returning before
	else:
		raise NotImplementedError('fancy date find')


def tag_hack(field, comparison, value):
	x = '%'
	if isinstance(value, basestring):
		value = [value]
	if len(value)==1:
		v = value[0]
		return m.or_(field==v,
		             field.like('%#{0}#%'.format(v)),
		             field.like('%#{0}'.format(v)),
		             field.like('{0}#%'.format(v)))
	else:
		clauses = []
		for v in value:
			clauses.extend([field==v,
			               field.like('%#{0}#%'.format(v)),
			               field.like('%#{0}'.format(v)),
			               field.like('{0}#%'.format(v))])
	return m.or_(*clauses)



"""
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
					for v in values:
						if v == 'none':
							if comparison == 'is':
								value.append(and_(field == '', field == None))
							else:
								value.append(and_(field != '', field != None))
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
"""