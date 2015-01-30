# -*- coding: utf-8-*-

from sqlalchemy.sql.expression import BooleanClauseList
from sqlalchemy import not_, or_, and_, or_
from qshot import ArgumentError, QueryError, FilterError
import qshot.sql.model as m

"""
api suggestions
find(['a','is','x'],['b','is','y'], operator='or')
find(a=x, b=y, operator='or')
find(a__lt=1, b__lt=2)
find({'a': {'lt': 1}})
find(tasks__status='ip')

find(tasks__users__firstname='jo')
find(['tasks.users.firstname','is','jo'])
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

		# eg field='usernames', comparision='is', value=['Jo']
		field, comparison , value = condition

##		# Values are expected to be passed as lists - if not, just fix quietly.
##		if not isinstance(value, list):
##			value = list(value)
		field = getattr(E, field)

		# https://groups.google.com/forum/#!topic/sqlalchemy/4SPZWup1-iY
		# april 2014 Assetfile, move to api
		# may 2014, moved to api
		if str(field.property.columns[0].type) == 'DATETIME':
			# temp Assetfile: only search by full date
			date = str(value) # for printing
			a = ' 00:00:00'
			b = ' 23:59:99'
			if comparison in ('>=', 'larger_or_equal'):
				clause =  field >= (date+a)
				return clause
			elif comparison == 'is':
				clause =  field == date
			else:
				raise FilterError('fancy date find')

		if isinstance(value, (list,tuple)):
			if any([isinstance(v, (list, tuple)) for v in value]):
				raise FilterError('filters contain list inside a list')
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
					raise FilterError("Unsupported comparison operator: '%s'"%comparison)

			else:
				if comparison == 'is':
					clause = field.in_(values)
				elif comparison == 'is_not':
					clause = not_(field.in_(values))

		elif isinstance(value, dict):
			if comparison != 'is':
				print 'comparision error on dict value'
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
				raise FilterError("Unsupported comparison operator: '%s'"%comparison)

		return clause



"""
		if isinstance(value, (list,tuple)):
			if any([isinstance(v, (list, tuple)) for v in value]):
				raise FilterError('filters contain list inside a list')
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
					raise FilterError("Unsupported comparison operator: '%s'"%comparison)

			else:
				if comparison == 'is':
					clause = field.in_(values)
				elif comparison == 'is_not':
					clause = not_(field.in_(values))
"""