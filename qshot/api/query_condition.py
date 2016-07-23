# -*- coding: utf-8-*-
import qshot
import datetime as dt
from sqlalchemy.sql.expression import BooleanClauseList
from qshot import ArgumentError, QueryError, FilterError
import qshot.sql.model as m
from qshot.sql.model import NOT, OR, AND
from qshot.sql.schema import SCHEMA
from _base import Keywords as kw
import query as api_query

__all__ = ['any_or_none', 'date', 'do_condition', 'execute',
           'm2m_query_hack', 'relational_clause', 'shotdata_get_filters', 'tag_hack']
#import qshot.api.query_condition as xx; print [x for x in dir(xx) if not x.startswith('_')]


def _get_and_or(condition):
	# More than one, combine into one expression with and/or
	# hmm... maybe all/any is more Pythonic; and/or is Sql'ic
	# Haven't decided yet, so allow both
	if 'operator' not in condition:
		condition['operator'] = kw.all_
	elif condition['operator'] in ('all','and'):
		condition['operator'] = kw.all_
	elif condition['operator'] in ('any','or'):
		condition['operator'] = kw.any_
	elif condition['operator'] not in (kw.all_,kw.any_):
		raise ValueError("Operator must be '%s' or '%s'" % (all_,kw.any_))
	and_or = (OR, AND)[condition['operator'] == kw.all_]
	return and_or


def do_condition(E, condition):
	"""
	``condition`` can either be a complete CONDITION group: ::

	    {'operator': 'and',
		'conditions': [['status', 'is', ['rdy']],
	                   ['usernames', 'is', [u'Jo']]]}

	Or just a single condition PREDICATE: ::

	   ['usernames', 'is', [u'Jo']

	The latter only occurs when this function is called recursively by itself.
	"""
	clean_cond = print_clean(condition, False)

	if isinstance(condition, dict):
		condition.pop('hello', None)
	#print '-----', condition
	if isinstance(condition, dict):
		"""If dict, this is a complete ENTRY -
		eg {'operator': 'and', 'conditions':[...]}. Call this function recursively to go through all child conditions"""
		more_conditions = []
		if condition['conditions'] is None:
			return None
		for cond in condition['conditions']:
			# recurse each entry
			# What a magnificent collection of cheap hacks:
			if (isinstance(cond, dict)\
			    and cond['conditions'] == 'RELATIONAL CONDITION HACK')\
			   or (isinstance(cond, list)\
			       and (cond[0] == 'SOLAN_QUCKLINK_HACK'\
			            or '>#>' in cond[0])): # join2
				# 9786976 -relational condition removed
				continue

			# No filthy hacks - go on
			more_conditions.append(do_condition(E, cond))

		if more_conditions is None or more_conditions == []:
			return None
		if len(more_conditions)==1:
			# it was only a single condition
			thing = more_conditions[0]
		else:
			# match all expressions, or any
			and_or = _get_and_or(condition)
			thing  = and_or(*more_conditions)
		return thing
	else:
		"""Single PREDICATE - for example ['usernames', 'is', [u'Jo']; this is
		returned as a BinaryExpression"""
		clause = None

		# eg attr='usernames', comparison='is', value=['Jo']
		attr, comparison, value = condition
		if is_m2o(E, attr):
			return one_to_many(E, attr, comparison, value)

		# make sure comparision argument is named correctly
		comparison = _check_comparision_argument(comparison)
		if attr == 'tagstr':
			return tag_hack(getattr(E, attr), comparison, value)
		if attr == 'playlist_id':
			attr = 'id' # hack
		attr = getattr(E, attr)

		if attr.key=='step' and E.__tablename__ in ('Version','Movie'):
			if isinstance(value, (list,tuple)):
				value = [x.lower() for x in value]
				if 'light' in value and 'render' not in value:
					value.append('render')
				if 'render' in value and 'light' not in value:
					value.append('light')
			elif isinstance(value, basestring):
				if value in ('light','render'):
					value = ('light','render')


		any_or_none_predicate = any_or_none(attr, comparison, value)
		if any_or_none_predicate is not None:
			return any_or_none_predicate

		#-----------------------------------------------------------------------
		# https://groups.google.com/forum/#!topic/sqlalchemy/4SPZWup1-iY
		# april 2014 Assetfile, move to api
		# may 2014, moved to api
		# july 2016 m2m Shot.takes hack
		if str(attr) != 'Shot.takes'\
		   and str(attr.property.columns[0].type) == 'DATETIME':
			if E.__tablename__ != 'Version':
				return date(attr, comparison, value)

		if isinstance(value, (list,tuple)) and len(value) == 1:
			value = value[0]
		if isinstance(value, (list,tuple)):
			# TODO 2015-05-04: Merge this with the things in else clause
# no, dont die yet
			if len(value)==1 and isinstance(value[0], (list,tuple)):
				# slightly misformed filters. Just fix it
				value = value[0]
			elif any([isinstance(v, (list, tuple)) for v in value]):
				raise FilterError('Filters contain list inside a list')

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
							values.append(OR(attr == '', attr == None))
						else:
							values.append(AND(attr != '', attr != None))
					else:
						values.append(v)

			if len(values)==1:
				raise DeprecationWarning('list with one member')
##				if isinstance(values[0], BooleanClauseList):
##					clause = values[0]
##				elif comparison =='is':
##					clause = attr==values[0]
##				elif comparison =='is_not':
##					clause = NOT(attr==values[0])
##				else:
##					raise FilterError("Unsupported comparison operator: '%s'"%comparison)

			else:
				if comparison == 'is':
					clause = field.in_(values)
					if comparison == 'is':
						clause = attr.in_(values)
				elif comparison == 'is_not':
						clause = NOT(attr.in_(values))
				elif comparison in kw.like_operators:
						clause = OR(*[like(attr, comparison, v) for v in values])

		elif isinstance(value, dict):
			if comparison != 'is':
				print 'comparison error on dict value'
			clause = attr==value['code'] # haha

		else:
			if isinstance(value, (dt.date, dt.datetime)):
				# oh my god what a hack - format_query may fail on datetime objects
				value = str(value)
			if comparison=='is':
				clause = attr==value

			elif comparison == 'is_not':
				clause = attr != value

			elif comparison == 'contains' and value == '*':
				# todo: Should we use * and / - or maybe * !, or *, !*, or...
				# only used by 	Box_SmVfx (I think)
				raise Exception("clause = AND(attr!='', attr!=None)")

			elif comparison in kw.like_operators:
				clause = like(attr, comparison, value)
##				in  'contains':
##				if '*' in value:
##					value = value.replace('*','%')
##				if '%' not in value:
##					value = '%{0}%'.format(value)
####				if not value.startswith('%'):
####					value = '%'+value
####				if not value.endswith('%'):
####					value += '%'
##				clause = attr.like(value)
##
##			elif comparison == 'not_contains':
##				if '*' in value:
##					value = value.replace('*','%')
##				if '%' not in value:
##					value = '%{0}%'.format(value)
####				if not value.startswith('%'):
####					value = '%'+value
####				if not value.endswith('%'):
####					value += '%'
##				clause = ~attr.like(value)
			elif comparison in ('smaller_or_equal', '<='):
				clause = attr.__le__(value)
			elif comparison in ('smaller','<'):
				clause = attr.__lt__(value)
			elif comparison in ('larger_or_equal', '>='):
				clause = attr.__ge__(value)
			elif comparison in ('larger', '>'):
				clause = attr.__gt__(value)
			else:
				raise FilterError("Unsupported comparison operator: '%s'"%comparison)

		return clause

def _check_comparision_argument(comparison):
	if comparison == '!is':
		comparison = 'is_not'
	elif comparison.startswith('!'):
		comparison = 'not_'+comparison[1:]
	if comparison=='like':
		print "WARNING: Search operator is 'contains', not 'like'"
		comparison = 'contains'
	elif comparison == 'is not':
		print "WARNING: Search operator is 'is_not', not 'is not'"
		comparison = 'is_not'
	return comparison


def like(field, operator, value): # contains, startswith, endswith
	if not isinstance(value, basestring):
		raise TypeError('LIKE predicate must be string')
	#if operator not in ('contains', 'not_contains') and '%s' in
	if '%' not in value:
		value = value.replace('*', '%')
		if '%' not in value:
			if operator in ('startswith', 'not_startswith'):
				value = value+'%'
			elif operator in ('endswith', 'not_endswith'):
				value = '%'+value
			else:
				value = '%'+value+'%'
	if operator in ('startswith','endswith','contains'):
		return field.like(value) # ilike
	else:
		return field.notlike(value) # ilike

##def equals(column, value): # NOT IMPLEMENTED
##	"""If we ever move to PostgreSQL, we'll end up with all kinds of pain since
##	PostgreSQL is case sensitive and MySQL isn't. (Who on earth thought case
##	sensitive string queries was a good idea?) This will replace normal = with
##	IIKE or wehatever it's called. Not imkplemented - this is just a
##	reminder."""
##	if 'mysql':
##		return column.equals(value)

def any_or_none(field, comparison, value):
	errormessage = ("Invalid operator '%s' for filtering by NULL/empty strings. "
	                "Only 'is' and 'is_not' are supported.") % comparison
	if value in (None,'','- None','None','NONE','NULL','- All','- Any'):
		#raise qshot.FilterError("Use '$NULL' when filtering by NULL or empty strings")
		value = '$NULL'
	if isinstance(value, tuple):
		raise TypeError('tuple')

	if isinstance(value, list) and len(value)==1:
		value = value[0]

	if isinstance(value, list):
		for i,x in enumerate(value):
			if x in (None,'','- None','None','NONE','NULL','- All','- Any'):
				value[i] = '$NULL'
		#if any([x in (None,'','- None','- All') for x in value]):
		#	raise qshot.FilterError("Use '$NULL' when filtering by NULL or empty strings")

		if '$NULL' in value:
			value = value[:]
			del(value[value.index('$NULL')])
			value.append('')
			if comparison=='is':
				return OR(field.in_(value), field == None)
			elif comparison=='is_not':
				return AND(field.notin_(value), field != None)
			else:
				raise qshot.FilterError(errormessage)
		return

	elif value == '$NULL':
		if comparison=='is':
			return OR(field==None, field=='')
		elif comparison=='is_not':
			return AND(field != None, field != '')
		else:
			raise FilterError(errormessage)

##	if value in ('- Any', ['- Any']):
##		if comparison in ('is','contains'):
##			return AND(field != '',  field != None) #1
##		elif comparison in ('is_not', 'not_contains'):
##			return OR(field == '',  field == None) #2
##		else:
##			raise FilterError(errormessage)

##	elif value in ('- None', ['- None']):
##		if comparison in ('is','contains'):
##			return OR(field == '',  field == None) #2
##		elif comparison in ('is_not', 'not_contains'):
##			return AND(field != '',  field != None) #1
##		else:
##			raise FilterError(errormessage)
##
##	elif value in ('- All', ['- All']):
##		raise FilterError("Use 'Any', not 'All'")
	return



##	format_query(q._queryset.query, pretty=False)
##
##	ka3 = any_or_none(m.Shot.code, 'is', ['gaga', '$NULL'])
##	#ka3.clauses[0].right.element.clauses[0].value

	1


def date(field, comparison, value):
	"""Old hack used on SOME queries, but NOT on Version."""
	# temp Assetfile: only search by full date
	date = str(value) # for printing
	a = ' 00:00:00'
	b = ' 23:59:99'
	if comparison in ('>=', 'larger_or_equal', 'before_or_on'):
		raise Exception('this is goddamn shit')
		return field >= (date+a)
	elif comparison == 'is':
		# todo? fuzzy dates - only deal with full dates, not time
		# maybe syntax: is, is_not, on, not_on, before, before_day
		# maybe just make it default and be done with it
		# or expect user to pass dates only?
		return field == date # breakpoint; wasn't returning before
	else:
		raise NotImplementedError('fancy date find')

if __name__=='__main__':
	import datetime
	field = m.Shot.created_at
	d = datetime.date(2015, 6, 12)
	dt= datetime.datetime(2015, 6, 12, 12, 22, 31)
	d1 = date(field, 'is', d)
	d2 = date(field, 'is', dt)
	assert str(d1), d1.right.value == ('"Shot".created_at = :created_at_1', '2015-06-12')
	assert str(d2), d2.right.value == ('"Shot".created_at = :created_at_1','2015-06-12 12:22:31')
	d2 = date(field, 'is', dt)
	d

def tag_hack(field, comparison, value):
	if not isinstance(value, (list,tuple)):
		value = [value]
	x = '%'
	if len(value)==1:
		v = value[0]
		return m.OR(field==v,
		            field.like(u'%#{0}#%'.format(v)),
		            field.like(u'%#{0}'.format(v)),
		            field.like(u'{0}#%'.format(v)))
	else:
		clauses = []
		for v in value:
			clauses.extend([field==v,
			                field.like(u'%#{0}#%'.format(v)),
			                field.like(u'%#{0}'.format(v)),
			                field.like(u'{0}#%'.format(v))])
	return m.OR(*clauses)

##def clean_condition(conditions):
##	if not conditions:
##		return conditions
##	if conditions == {'conditions': []}:
##		return conditions
##	if conditions == {'conditions': []}:
##		return conditions # dont empty yet - we might want to add more later
##	if conditions.keys() == ['conditions']:
##		conditions['operator'] = 'all'
##	#if 'conditions' in fliters:
##	cleaned = []
##	#if 'conditions' in conditions['conditions']:
##	for i, c2 in enumerate(conditions['conditions']):
##		if c2['conditions']:
##			cleaned.append(c2)
##	conditions['conditions'] = cleaned
##	return conditions
##
##if __name__=='__main__':
##	print id(clean_condition({'conditions': []}))
##	x = {'conditions': {'conditions': []}}
##	print id(clean_condition(x))
##	print id(x)


def print_clean(cond, prettyprint=True):
	def clean(c):
		if isinstance(c, dict):
			c.pop('_hello',None)
			if c.get('operator')=='all':
				c.pop('operator')
			clean(c['conditions'])
		elif isinstance(c, list) and c and isinstance(c[0], dict):
			for cc in c:
				clean(cc)
	import copy, pprint
	cond = copy.deepcopy(cond)
	clean(cond)
	if prettyprint:
		print pprint.pformat(cond)
	return cond

def is_m2o(table, column):
	"""Returns True if table.column is on the many side of a one to many
	relationship. For example, testing Sequence.shots will return False,
	while Shot.sequence is True"""
	if not isinstance(table, basestring):
		table = table.__tablename__
	if not isinstance(column, basestring):
		column = column.key
	schema = SCHEMA[table][column]
	table = m.TABLES[table]
	column = getattr(table, column)
	return schema.get('collection') and not schema.get('uselist')

def one_to_many(table, colname, operator, value):
	# cheap hacking - figure out a way to know if we should do a join or just filter by id
	# Doing this with Version is unstable
	# SELECT id,projectname,CODE FROM VERSION WHERE sequence_id IS NULL AND shot_id IS NOT NULL
	"""
        Shot.'sequence': {
                'collection': 'list',
                'name': 'sequence',
                'primaryjoin': ['Shot.sequence_id', 'Sequence.id'],
                'relationship': {'back_populates': 'shots',
                                 'backref': 'shots',
                                 'primaryjoin': [['Shot',
                                                  'sequence_id'],
                                                 ['Sequence', 'id']],
                                 'secondary': None},
                'type': 'RelationshipProperty'},
                'sequence_id': {'name': 'sequence_id', 'type': 'Integer'},

          Sequence.'shots': {
                'collection': 'list',
                'name': 'shots',
                'nullable': False,
                'primaryjoin': ['Shot.sequence_id', 'Sequence.id'],
                'relationship': {'back_populates': 'sequence',
                                 'backref': None,
                                 'primaryjoin': [['Sequence',
                                                  'id'],
                                                 ['Shot',
                                                  'sequence_id']],
                                 'secondary': None},
                'type': 'RelationshipProperty',

	"""
	#del(conditions['conditions'][i])
	ids = []
	if not isinstance(value, (list, tuple)):
		if isinstance(value, (int,long)):
			value = [value]
		else:
			ids = [value['id']]
	elif all([isinstance(q, int) for q in value]):
		ids = value
	elif all([isinstance(q, dict) for q in value]):
		ids = [q['id'] for q in value]
	else:
		raise TypeError('linked must be list of ints or dicts')

	schema = SCHEMA[table.__tablename__][colname]
	column = getattr(table,  schema['relationship']['primaryjoin'][0][1])
	return OR(*[column==id for id in ids])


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
							value.append(AND(field == '', field == None))
						else:
							value.append(AND(field != '', field != None))
					else:
						values.append(v)

		if len(values)==1:
			if comparison =='is':
				clause = field==values[0]
			elif comparison =='is_not':
				clause = NOT(field==values[0])
			else:
				raise FilterError("Unsupported comparison operator: '%s'"%comparison)

		else:
			if comparison == 'is':
				clause = field.in_(values)
			elif comparison == 'is_not':
				clause = NOT(field.in_(values))

	#sqh.print_query(shot_query)
"""

class DateQuery(api_query.QuerySet):
	"""Used for Task date queries -  change this to work with all tables"""
	def __init__(self, query, args):
		self.args = args
		self.query = query

		date, what, when, custom = (self.args.get('date'), self.args.get('what'),
		                            self.args.get('when'), self.args.get('custom'))

		# todo: make this work w others as well
		start = m.Task.start_date
		end   = m.Task.due_date
		q = self.query

		if custom:
			if custom=='Previous Week':
				days = self.get_days_in_week(offset=-1)
			elif custom=='This Week':
				days = self.get_days_in_week()
			elif custom=='Next Week':
				days = self.get_days_in_week(offset=1)
			elif custom=='Previous Month':
				days = self.get_days_in_month(offset=-1)
			elif custom=='This Month':
				days = self.get_days_in_month()
			elif custom=='Next Month':
				days = self.get_days_in_month(offset=1)

			first,last = map(str, days)
			#if what == 'ip':
			q = q.filter(start<=last, end>=first)


		elif date:
			date = str(date) # for printing
			a = ' 00:00:00'
			b = ' 23:59:99'
			#a,b = '',''

			if what == 'ip':
				if when == 'on':
					# between start and end
					q = q.filter(start <= date+b, end >= date+a)
				elif when == 'before':
					# in progress (start) before date (include date?)
					q = q.filter(start < date+a)
				elif when == 'after':
					# in progress (end) after date (include date?)
					q = q.filter(end > date+b)

			elif what == 'start':
				if when == 'on':
					q = q.filter(start >= date+a, start <= date+b)
				elif when == 'before':
					q = q.filter(start < date+a)
				elif when == 'after':
					q = q.filter(start > date+b)

			elif what == 'end':
				if when == 'on':
					#q = q.filter(end.like(date+'%s'))
					q = q.filter(end >= date+a, end <= date+b)
				elif when == 'before':
					q = q.filter(end < date+a)
				elif when == 'after':
					q = q.filter(end > date+b)

		self.query = q


	def get_days_in_month(year=None, month=None, offset=0):
		'''Returns tuple of first and last day in given month. Offsets may be
		applied as number of months. This takes into account 30/31 days per month
		and leap years. ::

		   self.get_days_in_month(2014, 1)
		   (1, 31)
		   self.get_days_in_month(2014, 1, -1)
		   (1, 31)
		   self.get_days_in_month(2014, 1, 1)
		   (1, 28)
		'''
		#import calendar
		year = year or date.today().year
		month = month or date.today().month
		start_date = date(year, month, 1)

		#from datetime import date
		if offset != 0:
			from dateutil.relativedelta import relativedelta
			offset_date = start_date + relativedelta(months=offset)
		else:
			offset_date = start_date

		# http://www.gossamer-threads.com/lists/python/python/712101#712101
		days_in_months = (None, 31, None, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)

		def _leap(y):
			if y % 4: return 0
			if y % 100: return 1
			if y % 400: return 0
			return 1

		if offset_date.month==2:
			last_day = 28 + _leap(offset_date.year)
		else:
			last_day = days_in_months[offset_date.month]

		return (1, last_day)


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



##def is_suck_so_bad_at_sql(filters):
##	asset_ids = [x['id'] for x in filters[0][2] if isinstance(x, dict)]
##	results = []
##	from qshot.api.db import execute
##	for asset_id in asset_ids:
##		querystr = ('SELECT Shot.id, Shot.code FROM `Shot` '
##		            'INNER JOIN `x_Shot_Asset` AS `x_Shot_Asset_1` ON `Shot`.id = `x_Shot_Asset_1`.`Shot_id` '
##		            'INNER JOIN `Asset` ON `Asset`.id = `x_Shot_Asset_1`.`Asset_id` '
##		            'WHERE `Shot`.retired = 0 AND `Asset`.id  = %i') % asset_id
##		result = sorted([x['id'] for x in execute(querystr)])
##		results.append(result)
##
##	id_count = {}
##	for result in results:
##		for id in result:
##			id_count.setdefault(id, 0)
##			id_count[id] += 1
##	#max_count = max(id_count.values())
##	shots_ids_with_max_count = [id for id, count in id_count.items()
##	                            if count==len(filters[0][2])]
##	babab = is_suck_so_bad_at_sql2(filters, shots_ids_with_max_count)
##	return shots_ids_with_max_count

"""


		condition = Box_FilterRows__getCondition(self, caller,
		                                         ignore=['textSearch','tagstr'],
		                                         returnEmpty = True)
		guiValues = self.getGuiValues()
		textSearch = guiValues['textSearch']
		tagstr = guiValues['tagstr']
		entries = []
		import qshot.gui.pages.details_config as dconfig

		if textSearch['value']:
			name = qth.getValue(self.textSearchColumns)
			code = [c for n,c in dconfig.TEXTSEARCH_COLUMNS if n==name][0]
			if textSearch['value']=='/':
				entries.append([code, 'is', '$NULL']) # i3ww-a21
			elif textSearch['value']=='*':
				entries.append([code, 'is_not', '$NULL']) # i3ww-a21
			elif textSearch['value']:
				entries.append([code, 'contains', textSearch['value']])

		if qth.getComboValue(self.f_tagstr):
			entries.append(['tagstr', 'contains',
			                qth.getComboValue(self.f_tagstr)])

		condition['_hello'] = self.objectName()+'/e271'
		condition['conditions'].extend(entries)

		if condition['conditions']:
			return condition
		else:
			return {}
"""

def shotdata_get_filters(self, caller):
	print '-shotdata_get_filters', caller
	import qshot.qt.qthelpers as qth
	if 1:
		guiValues = self.getGuiValues()
		entries = []
		for k in ('sm_prop_anim','sm_puppet','location'):
			if guiValues[k]['value']:
				entries.append(guiValues[k])
		if entries \
		   and caller == 'SideBar.getSidebarFilters':
			# should have and/or toggle here
			entries = m2m_query_hack(entries, self._project_id)

		searchText = self.textSearch.text()
		if searchText:
			name = qth.getValue(self.textSearchColumns)
			code = [c for n,c in self.dconfig.TEXTSEARCH_COLUMNS if n==name][0]

			if searchText=='/':
				entries.append([code, 'is', '$NULL']) # i3ww-a21
			elif searchText=='*':
				entries.append([code, 'is_not', '$NULL']) # i3ww-a21
			else:
				entries.append([code, 'contains', searchText])

		if qth.getComboValue(self.f_tagstr):
			entries.append(['tagstr', 'contains', qth.getComboValue(self.f_tagstr)])
		if entries:
			filters = {
				'operator': 'all',
				'hello': 'Box_SmShotData.filters',
				'conditions': entries
			}
		else:
			filters = {}

		if filters and caller not in ('has_filters','save_settings>setToolTip'):
			print 'Box_SmShotData.filters:'
			import pprint
			pprint.pprint(filters)
		return filters


from qshot.api.db import execute
def m2m_query_hack(filters, project_id, previous_result=None):
	#asset_ids = [x['id'] for x in filters[0][2] if isinstance(x, dict)]
	shots_include = []
	shots_exclude = []
	exlude_ids_bye_bye = []
	filter_count = 0

	if qshot.__version__.startswith('3'):
		"""
		2.5 and 3.0 use different format for filters - convert to 2.5 format

		2.5 examples:
		[['assets', 'contains',
		    [{u'code': u'BearFather', u'id': 5083, u'type': u'Char'},
		     {u'code': u'Bakery ext', u'id': 5102, u'type': u'Set'}]]]

		   [['assets', 'contains',     [{u'code': u'Bakery ext', u'id': 5102, u'type': u'Set'}]],
			['assets', 'not_contains', [{u'code': u'BearFather', u'id': 5083, u'type': u'Char'}]]]
		"""
		compat = [['assets','contains',[]],
		          ['assets','not_contains',[]]]
		for entry in filters:
			if entry['operator'] == 'is':
				if isinstance(entry['value'], list):
					compat[0][2].extend(entry['value'])
				else:
					compat[0][2].append(entry['value'])
			else:
				if isinstance(entry['value'], list):
					compat[1][2].extend(entry['value'])
				else:
					compat[1][2].append(entry['value'])
		filters = []
		if compat[0][2]:
			filters.append(compat[0])
		if compat[1][2]:
			filters.append(compat[1])

	print filters

	for flter in filters:
		for entry in flter[2]:
			operator = ['!=','='][flter[1]=='contains']
			querystr = ('SELECT Shot.id, Shot.code FROM Shot \n'
		                '   INNER JOIN x_Shot_Asset AS x_Shot_Asset_1 ON Shot.id = x_Shot_Asset_1.Shot_id \n'
		                '   INNER JOIN Asset ON Asset.id = x_Shot_Asset_1.Asset_id \n'
		                'WHERE Shot.retired = 0 \n'
		                '   AND Shot.project_id={project_id}  \n'
		                '   AND `Asset`.id = {asset_id}  \n'
		                'GROUP BY Shot.id ORDER BY Shot.code')\
			    .format(project_id = project_id,
			            asset_id = entry['id'])
			import time
			tm = time.time()
			result = execute(querystr)
##			print 'ASS QUERY', round(time.time()-tm, 3)

			if flter[1]=='contains':
				shots_include.extend(result)
				filter_count += 1
			else:
				shots_exclude.extend(result)

	esxclude_ids = set([x['id'] for x in shots_exclude])
	if not shots_include:
		if esxclude_ids:
			return  [['id','is_not', list(esxclude_ids)]]
		return None

	id_count = {}
	for shot in shots_include:
		id = shot['id']
		if id not in esxclude_ids:
			id_count.setdefault(id, 0)
			id_count[id] += 1

	shots_ids_with_max_count = [id for id, count in id_count.items()
	                            if count==filter_count]
	shots_ids_with_max_count = [x for x in shots_ids_with_max_count
	                            if x not in esxclude_ids]
	return  [['id','is',shots_ids_with_max_count]]

"""
If we have shots a b c
And assets x y
In a many to many relationship
And they're linked like this:

Shot(a).assets = [x   ]
Shot(b).assets = [x, y]
Shot(c).assets = [y   ]

Then how to do a join query that gives us ONLY the shot that contains BOTH x and y
(shot 2), and NOT those containing only one (shot 1 and 3). INNER JOIN gives us all shots
with match on either asset, so thats no good
"""