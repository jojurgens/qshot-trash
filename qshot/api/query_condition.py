# -*- coding: utf-8-*-

from sqlalchemy.sql.expression import BooleanClauseList
from sqlalchemy import not_, or_, and_, or_
import qshot.sql.model as m


def do_condition(self, E, condition):
	if isinstance(condition, dict):
		"""If dict, current entry is another condition dict - for example
		   {'operator': 'and',
		   'conditions': [['status', 'is', ['rdy']], ['usernames', 'is', [u'Jo']]]}
		"""
		more_conditions = []
		for cond in condition['conditions']:
			more_conditions.append(self.do_condition(E, cond))

		if len(more_conditions)==1:
			# it was only a single condition
			thing = more_conditions[0]
		else:
			# More than one, combine into one expression with and/or
			and_or = (or_, and_)[condition['operator']=='and']
			thing  = and_or(*more_conditions)
		return thing
	else:
		# Entry is a single STATEMENT, for exampele ['usernames', 'is', [u'Jo']
		clause = None

		# eg field='usernames', comparision='is', value=['Jo']
		field, comparison , value = condition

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
			else:
				raise NotImplementedError('fancy date find')

		if isinstance(value, (list,tuple)):
			if any([isinstance(v, (list, tuple)) for v in value]):
				raise TypeError('filters contain list inside a list')
			values = []
			for i, v in enumerate(value):
				# Slightly different in fancy_find
				# not sure which is correct - bug 938937
				if isinstance(v, m.Base):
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
				print 'comparision error on dict value'
			clause = field==value['code'] # haha

		else:
			if comparison=='is':
				clause = field==value
			elif comparison == 'is_not':
				clause = field != value
			elif comparison == 'like':
				if '*' in value:
					value = value.replace('*','%')
				if '%' in value:
					clause = field.like(value)
				else:
					clause = field.like(u'%'+value+u'%')
			else:
				raise Exception("Unsupported comparison operator: '%s'"%comparison)

		return clause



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