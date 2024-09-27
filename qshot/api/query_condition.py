from __future__ import print_function, absolute_import
from qshot.qsix import basestring, long, map2

__all__ = ['DateQuery', '_any_or_none', 'date', 'do_condition', 'is_m2o', 'like',
           '_one_to_many', '_cleanup_condition', 'shotdata_get_filters',
           'tag_hack', 'get_days_in_week']

import datetime as dt
import sqlalchemy
from sqlalchemy.sql.expression import BooleanClauseList
import warnings

import qshot
from qshot import constants as c
from qshot.core.exceptions import FilterError
import qshot.lib
import qshot.sql.model as m
from qshot.sql.model import NOT, OR, AND
from qshot.sql.schema import SCHEMA
from ._base import Keywords as kw, Operators as op
from . import query as api_query


def do_custom_search(E, condition):
	if condition.get('name')=='filter_subshots':
		# Does this belong here? Old code that hadn't been merged
		criteria = condition['conditions'][0][2]
		if criteria=='Not Parent/SubShot':
			return AND(E.parent_id==None,
			           OR(E._cache_parent_child==None, E._cache_parent_child==''))

		elif criteria=='Not SubShot':
			return AND(E.parent_id==None)

		elif criteria=='Parent':
			return AND(E._cache_parent_child!=None, E._cache_parent_child!='', E.parent_id==None)

		elif criteria=='SubShots':
			return E.parent_id!=None

		elif criteria=='Parent+SubShots':
			return OR(E.parent_id!=None,
			          AND(E._cache_parent_child!=None, E._cache_parent_child!=''))

		else:
			raise Exception('ssdkjdkjfkdjf')
	else:
		#raise DeprecationWarning('Old Qube resolve')
		#return do_condition(m.Renderjob, condition, None)
		from _all import find, execute_query
		renderquery = find('Renderjob', condition, map_entity=True)
		querystr = renderquery._queryset.format_query()
		querystr = 'SELECT shot_id FROM '+querystr.split('FROM')[1]
		shot_ids = execute_query(querystr)
		shot_ids = set([x['shot_id'] for x in shot_ids if x['shot_id']])
		if qshot.debug.PRINTING.do_custom_search:
			print('393h3', '/.'*30, 'query_condition.do_custom_search()')
			print('%i fuckers:' % len(shot_ids))
			print(querystr)
		if not shot_ids:
			return E.code == 'DONT RETURN SHIT'
		return E.id.in_(shot_ids)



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

class NestedCondition(object):
	def __init__(self, condition):
		self.operator = condition['operator']
		self.conditions = condition['conditions']

class SingleCondition(object):
	def __init__(self, condition):
		self.column = condition[0]
		self.operator = condition[1]
		self.value = condition[2]

	def __repr__(self):
		# of course this is gonna fail if value contains nasty unicode characters
		if isinstance(self.value, basestring):
			return "<SingleCondition `%s` %s '%s'>" \
			       % (self.column, self.operator, self.value)
		else:
			return "<SingleCondition `%s` %s %s>" \
			       % (self.column, self.operator, self.value)

def do_condition(E, condition, cond_joins):
	"""
	``condition`` can either be a complete CONDITION group: ::

	    {'operator': 'and',
		'conditions': [['status', 'is', ['rdy']],
	                   ['usernames', 'is', [u'Jo']]]}

	Or just a single condition PREDICATE (what the hell do we call these different things): ::

	   ['usernames', 'is', [u'Jo']

	The latter only occurs when this function is called recursively by itself.
	"""

	if not isinstance(condition, dict):
		qshot.RAISE_HELL('condition aint dict, man')

	if isinstance(condition, dict):
		"""If dict, this is a complete ENTRY -
		eg {'operator': 'and', 'conditions':[...]}. Call this function recursively
		to go through all child conditions"""
		if condition['conditions'] is None:
			qshot.RAISE_HELL('condition is None')
			return None

		expr_list = []

		# Condition dict formatting really sucks bad
		# Try to avoid some common problems, and create completely new ones
		# at the same time.
		# This here is some damn ugly hacking to get Qube filter box to work
		clauses =  condition['conditions']
		if isinstance(clauses, dict):
			if clauses.get('custom_search'): # I hate myself
				clauses = [clauses]
			else:
				while isinstance(clauses, dict):
					clauses = clauses['conditions']

		for cond in clauses:
			if c.JOIN_PATH in cond:
				expression, join = _do_relational(E, cond)
				if expression is not None: # *Must* check against None!
					expr_list.append(expression)
				if join:
##					qshot.RAISE_HELL('shouldnt return anything, should it?')
					cond_joins.append(join)

			elif isinstance(cond, dict) and 'custom_query' in cond:
				# handled upstairs
				continue

			elif isinstance(cond, dict) and cond.get('custom_search'):
				# Hacky `custom_search` conditions
				# deprecated - used for searching for subshots and renderjobs
				custom_search_expression = do_custom_search(E, cond)
				expr_list.append(custom_search_expression)
			else:
				# RELATIONAL CONDITION HACK - some old ugly whatever from 2016
				##if (isinstance(cond, dict) and cond['conditions'] == 'RELATIONAL CONDITION HACK'):
				##	cond
				if isinstance(cond, list) and c.JOIN_OPERATOR in cond[0]: # join2
					# 9786976 -relational condition removed
					# Cheap hacks galore
					raise FilterError('deprecated operator: >#>')
				else:
					# What's this? Refactor? Ive completely forgotten!
					# no, wait, I know: it turns the condition into an instance
					# qshot.api.query_conditions - part of a refactor that was forgotten!
					condition.setdefault('refactor', [])

					# No filthy hacks - go on
					if isinstance(cond, list):
						condition['refactor'].append(SingleCondition(cond))
						expression = do_single_clause(E, condition['refactor'][-1])
					else:
						# Condition dict formatting is a bit... over sensitive If we somehow
						# got passed just a single condition entry (like from sidebar
						# Tags ListFilterBox), just deal with it here
						if (isinstance(cond['conditions'], (list, tuple))
						    and len(cond['conditions'])==3
						    and isinstance(cond['conditions'][0], basestring)
						    and isinstance(cond['conditions'][1], basestring)
						    and cond['conditions'][1] in kw._operators):
							cond['conditions'] = [cond['conditions']]
						expression = do_condition(E, cond, cond_joins=None) # cond_joins

					if expression is not None:
						assert isinstance(expression, (sqlalchemy.sql.elements.BinaryExpression,
						                               sqlalchemy.sql.elements.BooleanClauseList))
						expr_list.append(expression)
					else:
						expression # breakpoint 2018-07-12

		if any([x is None for x in expr_list]):
			raise qshot.exc.QueryError('predicate is None')

		if expr_list is None or expr_list == []:
			#qshot.RAISE_HELL('no expressions')
			return None

		if len(expr_list)==1:
			# it was only a single condition
			final_expression = expr_list[0]
		else:
			# match all expr_list, or any
			and_or = _get_and_or(condition)
			final_expression  = and_or(*expr_list)
		return final_expression

def _do_relational(E, cond):
	# Oh man, this is gonna be hard 2018-07-10
	tokens = cond[c.JOIN_PATH].split('.')
	join_column_name   = tokens[0]
	other_table = m.TABLES[tokens[1]]

	if len(tokens)==2 or tokens[2]=='id':
		# cheap one2many hack
		# we handle these further down as well - if condition is missing
		# c.JOIN_PATH, it won't be picked up here. Will be deprecated
		if is_m2o(E, join_column_name):
			assert len(cond['conditions'])==1
			if cond['operator']=='all':
				# using `all` rather than `any` on a m2o query makes no sense.
				# no entity can be linked to ALL on the other side, okay?
				# just ignore it
				pass
			expression = _one_to_many(E, join_column_name, 'shitboing',
			                          cond['conditions'][0][2])
			#expr_list.append(expression)
			return expression, None # print(expression)
		else:
			# We should be able to figure out what the table on the other side
			# is using the schema, but that isn't implemented satisfactorally yet.
			# So just use Shotgun style column names for now - we should support that anyway

			# Currently, the schema for a m2m column looks more or less like this:
			#   {'column_info': None,
			#    'default': None,
			#    'length': None,
			#    'name': 'assets',
			#    'nullable': False,
			#    'relationship': {'_primaryjoin': None,
			#                     'back_populates': 'shots',
			#                     'backref': None,
			#                     'primaryjoin': [['Shot', 'id'],
			#                                     ['x_Shot_Asset', 'Shot_id']],
			#                     'secondary': 'x_Shot_Asset',
			#                     'uselist': True},
			#    'relationship_type': 'm2m',
			#    'type': 'RelationshipProperty'}
			expression = do_condition(other_table, cond, cond_joins=None)
			##expr_list.append(expression)
			##
			### The join will be added to query upstairs
			##cond_joins.append(getattr(E, join_column_name))
			return expression, getattr(E, join_column_name)


def do_single_clause(E, condition):
		"""Single clause/predicate (not sure what to call it - for example
		['usernames', 'is', [u'Jo']; this is returned as a BinaryExpression"""
		clause = None

		# eg attr='usernames', comparison='is', value=['Jo']
		if isinstance(condition, SingleCondition):
			attr, comparison, value = condition.column, condition.operator, condition.value
		else:
			raise TypeError('condition')

		if attr=='projectname':
			warnings.warn('Using projectname in filter')
		elif attr=='project_id' and isinstance(value, basestring):
			raise TypeError('project_id')

		if is_m2o(E, attr):
			# if column is on the many side of a one to many relationship, call a
			# different function.
			qshot.RAISE_HELL('o2m')
			return _one_to_many(E, attr, comparison, value)

		# Make sure comparision argument is named correctly
		comparison = _check_comparision_argument(comparison)

		if attr == 'tagstr':
			# Hacky tag clause builder. Tags behave as if they were lists as far as
			# the gui is concerned, but are actually just strings where the tags are
			# separated by '#'
			return tag_hack(getattr(E, attr), comparison, value)

		attr = getattr(E, attr)

		if attr.key=='step' and E.__tablename__ in ('Version','Movie'):
			value = _terrible_version_light_render_step_hack(value)
		if E.__tablename__=='TaskWork':
			any_or_none_predicate = _any_or_none2(attr, comparison, value)
		else:
			any_or_none_predicate = _any_or_none(attr, comparison, value)
		if any_or_none_predicate is not None:
			return any_or_none_predicate

		#-----------------------------------------------------------------------
		# For a column-based attribute you can get at the column and its type
		# via attr.property.columns[0].type
		# https://groups.google.com/forum/#!topic/sqlalchemy/4SPZWup1-iY
		##if str(attr) != 'Shot.takes'\
		##   and str(attr.property.columns[0].type) == 'DATETIME':
		##	if E.__tablename__ != 'Version':
		##		return _date(attr, comparison, value)

		value = _get_rid_of_bobby(value) # hack, don't ask

		if isinstance(value, (list, tuple)) and len(value) == 1:
			# Slightly misformed value. Just fix it
			value = value[0]

		if isinstance(value, (list, tuple)):
			# TODO 2015-05-04: Merge this with the things in else clause
			#if len(value)==1 and isinstance(value[0], (list,tuple)):
			#	# Slightly misformed filters. Just fix it
			#	value = value[0]
			if any([isinstance(v, (list, tuple)) for v in value]):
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

			else:
				if isinstance(attr.property, sqlalchemy.orm.relationships.RelationshipProperty):
					"""
					The following produces a ridiculous query. What we want to do here is something like:

					Which would produce a query like this

					   SELECT Shot.*
					   FROM Shot
					   WHERE (Shot.retired != 1 OR Shot.retired IS NULL)
					   AND (EXISTS (SELECT 1
					                   FROM x_Shot_Take, Take
									   WHERE Shot.id = x_Shot_Take.Shot_id AND Take.id = x_Shot_Take.Take_id
									      AND Take.id IN (4548, 4691, 4520)));


					Instead we get

					   SELECT count(*) AS count_1
					   FROM (SELECT Shot.id AS Shot_id, Shot.code AS Shot_code, [...] Shot.scene_id AS Shot_scene_id
					   FROM Shot
					   WHeRE (Shot.retired != 1 OR Shot.retired IS NULL) AND (EXISTS (SELECT 1
					   FROM x_Shot_Take, Take
					   WHeRE Shot.id = x_Shot_Take.Shot_id AND Take.id = x_Shot_Take.Take_id AND Take.id IN (4548, 4691, 4520))) ORDER BY Shot.code) AS anon_1;
					   SELECT `Shot`.*
					   FROM `Shot`
					   WHeRE (`Shot`.retired != 1 OR `Shot`.retired IS NULL)
						   AND (EXISTS (SELECT 1
						   FROM `x_Shot_Take`, `Take`
						   WHeRE `Shot`.id = `x_Shot_Take`.`Shot_id`
							   AND `Take`.id = `x_Shot_Take`.`Take_id`
						   AND `Take`.id IN (4548, 4691, 4520)))
							   ORDER BY `Shot`.code

					Should definitively try to figure this out
					"""
					prop = attr.property
					other_side = prop.local_remote_pairs[1][0]
					other_class = m.TABLES[other_side.table.name]
					other_attr = getattr(other_class, other_side.key)
					if comparison == 'is':
						clause = attr.any(other_attr.in_(values))
					else:
						raise NotImplementedError('only is on m2m')
				else:
					if comparison == 'is':
						clause = attr.in_(values)
					elif comparison == 'is_not':
						clause = NOT(attr.in_(values))
					#elif comparison =='contains': # 2.6.9 alvaro's shotfilters - multiple LIKE clauses
					#	clause = OR(*[attr.like('%'+x+'%') for x in values])
					elif comparison in kw._like_operators:
						clause = OR(*[like(attr, comparison, v) for v in values])
					else:
						raise FilterError('skldjsjdiksjidjsiudi9su')

		elif isinstance(value, dict):
			#if comparison == 'is':
			#	clause = attr==value['code'] # haha
			#elif comparison == 'not_is':
			#	clause = attr==value['code'] # haha
			# what kind of horror is this, dict values from certain combos etc
			cond = SingleCondition([attr.name, comparison, value['code']])
			single_clause_oh_my_god_this_sucks = do_single_clause(E, cond)
			return single_clause_oh_my_god_this_sucks

		else:
			if isinstance(value, (dt.date, dt.datetime)):
				# oh my god what a hack - format_query may fail on datetime objects
				value = str(value)
			if comparison==kw.is_:
				clause = attr==value
			elif comparison == kw.isnot:
				clause = attr != value
			elif comparison in kw._like_operators:
				clause = like(attr, comparison, value)
			elif comparison == kw.smaller:
				# todo api.movie Movie.info_date < Movie.file_date
				clause = attr.__lt__(value)
			elif comparison == kw.smaller_or_equal:
				clause = attr.__le__(value)
			elif comparison == kw.larger:
				clause = attr.__gt__(value)
			elif comparison == kw.larger_or_equal:
				clause = attr.__ge__(value)
			elif comparison == kw.on_date:
				if str(attr.property.columns[0].type) not in ('DATE','DATETIME'):
					raise FilterError("'on' comparisions can only be used on date and datetime columns")
				else:
					clause = _on_date(attr, value)
			else:
				raise FilterError("Unsupported comparison operator: '%s'"%comparison)

		return clause

def _check_comparision_argument(comparison):
	# Todo: Merge this with find._sanitize_find_arguments
	op = comparison
	if op.startswith('!'):
		#op = op[1:]
		raise FilterError('Negating operators is disabled for the time being')

	if op not in kw._operators:
		if op in kw._allowed:
			warn = ("Filter operator name: '%s' should be '%s'"
	                % (op, kw._allowed[op]))
			raise FilterError(warn)
		else:
			raise FilterError("Unknown filter operator: '%s'" % op)

	return comparison

def like(field, operator, value): # contains, startswith, endswith
	if not isinstance(value, basestring):
		raise TypeError('LIKE predicate must be string')

	if '%' not in value:
		value = value.replace('*', '%')
		if '%' not in value:
			if operator in (kw.startswith, kw.not_startswith):
				value = value+'%'
			elif operator in (kw.endswith, kw.not_endswith):
				value = '%'+value
			else:
				value = '%'+value+'%'
	if operator in (kw.startswith, kw.endswith, kw.contains):
		return field.like(value)
	else:
		return field.notlike(value)



def _any_or_none(field, comparison, value):
	# This is waaay too much magic!
	# FixMe: Should we skip columns tyhat have default value ''?
	table, attrname = str(field).split('.')
	if table.startswith('AliasedClass_'):
		table = table.replace('AliasedClass_', '')
		if table != field.parent._target.__tablename__:
			qshot.RAISE_HELL('AliasedClass')

	schema = SCHEMA[table][attrname]
	if schema['type'] not in ('VARCHAR', 'String', 'Unicode', 'Text',
	                          'DateTime', 'Date'):
		#Integer, RelationshipProperty, PickleType, Boolean, Float, BigInteger, TIMESTAMP, DECIMAL
		return

	errormessage = ("Invalid operator '%s' for filtering by NULL/empty strings. "
	                "Only 'is' and 'is_not' are supported.") % comparison
	if value in (None,'','- None', 'None', 'NONE', 'NULL', '- All', '- Any', c.FILTER_ANY, c.FILTER_NONE):
		#raise FilterError("Use '$NULL' when filtering by NULL or empty strings")
		value = c.FILTER_NONE

	if isinstance(value, tuple):
		value = list(value)

	if isinstance(value, list) and len(value)==1:
		value = value[0]

	if isinstance(value, list):
		for i,x in enumerate(value):
			if x in (None, '', '- None', 'None', 'NONE', 'NULL', '- All', '- Any', c.FILTER_ANY, c.FILTER_NONE):
				value[i] = '$NULL'
		#if any([x in (None,'','- None','- All') for x in value]):
		#	raise FilterError("Use '$NULL' when filtering by NULL or empty strings")

		if '$NULL' in value:
			value = value[:]

			del(value[value.index('$NULL')])
			value.append('')
			if comparison=='is':
				return OR(field.in_(value), field == None)
			elif comparison=='is_not':
				return AND(field.notin_(value), field != None)
			else:
				raise FilterError(errormessage)
		return

	elif value == '$NULL':
		if comparison=='is':
			return OR(field==None, field=='')
		elif comparison=='is_not':
			return AND(field != None, field != '')
		else:
			raise FilterError(errormessage)

##	if value in ('- Any', ['- Any']):, c.FILTER_ANY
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



def _any_or_none2(field, comparison, value):
	# Better search for NULL/empty string. Not  fully tested yet, so only used on TaskWorks

	table, attrname = str(field).split('.')
	if table.startswith('AliasedClass_'):
		table = table.replace('AliasedClass_', '')
		if table != field.parent._target.__tablename__:
			qshot.RAISE_HELL('AliasedClass')

	schema = SCHEMA[table][attrname]
	if schema['type'] not in ('VARCHAR', 'String', 'Unicode', 'Text',
	                          'DateTime', 'Date'):
		#Integer, RelationshipProperty, PickleType, Boolean, Float, BigInteger, TIMESTAMP, DECIMAL
		return

	errormessage = ("Invalid operator '%s' for filtering by NULL/empty strings. "
	                "Only 'is' and 'is_not' are supported.") % comparison
	if value in (None,'','- None', 'None', 'NONE', 'NULL', '- All', '- Any'):
		#raise FilterError("Use '$NULL' when filtering by NULL or empty strings")
		value = c.FILTER_NONE

	if isinstance(value, tuple):
		value = list(value)

	if isinstance(value, list) and len(value)==1:
		value = value[0]

	if isinstance(value, list):
		valuelist = list(value[:])
		for i, x in enumerate(valuelist):
			if x in ('- None', 'None', 'NONE', 'NULL', '- All', '- Any', c.FILTER_ANY, c.FILTER_NONE):
				qshot.RAISE_HELL('nada')
			if x in (None, '', '- None', 'None', 'NONE', 'NULL', '- All', '- Any', c.FILTER_ANY, c.FILTER_NONE):
				valuelist[i] = '$NULL'

		if '$NULL' in valuelist:
			del(valuelist[valuelist.index('$NULL')])

			if comparison=='is':
				valuelist.append('')
				return OR(field.in_(valuelist), field==None)
			elif comparison=='is_not':
				return AND(field.notin_(valuelist), field > '')
			else:
				raise FilterError(errormessage)
		return

	elif value in ('$NULL', ''):
		if comparison=='is':
			return OR(field==None, field=='')
		elif comparison=='is_not':
			return field > ''
		else:
			raise FilterError(errormessage)


def _on_date(attr, value):
	if isinstance(value, basestring):
		if ' ' in value:
			value = dt.datetime.strptime(value, '%Y-%m-%d %H:%M:%S')
		else:
			value = dt.datetime.strptime(value, '%Y-%m-%d')
	start = dt.datetime(value.year, value.month, value.day, 0, 0, 0)
	end = start + dt.timedelta(days=1)
	#clause = m.and_(attr >= start, attr < end)
	start_str = start.strftime('%Y-%m-%d %H:%M:%S')
	end_str   = end.strftime('%Y-%m-%d %H:%M:%S')
	clause = m.and_(attr >= start_str, attr < end_str)
	return clause


def tag_hack(field, comparison, value):
	"""
    Constructs a SQLAlchemy expression to filter records based on tag conditions.

    Tags in the database are stored as concatenated strings separated by '#'. This function
    emulates list-like behavior for tag filtering in the GUI by translating tag conditions
    into appropriate SQLAlchemy expressions.

    **Examples:**

    1. **Single Tag Filter:**

        - **Condition:** `tagstr is ['a']`
        - **SQL Clause:**
            ```
            "Shot".tagstr = 'a'
            OR "Shot".tagstr LIKE '%#a#%'
            OR "Shot".tagstr LIKE '%#a'
            OR "Shot".tagstr LIKE 'a#%'
            ```

    2. **Multiple Tags with 'is':**

        - **Condition:** `tagstr is ['a', 'b']`
        - **SQL Clause:**
            ```
            ("Shot".tagstr = 'a' OR "Shot".tagstr LIKE '%#a#%' OR "Shot".tagstr LIKE '%#a' OR "Shot".tagstr LIKE 'a#%')
            AND
            ("Shot".tagstr = 'b' OR "Shot".tagstr LIKE '%#b#%' OR "Shot".tagstr LIKE '%#b' OR "Shot".tagstr LIKE 'b#%')
            ```

    3. **Multiple Tags with 'in':**

        - **Condition:** `tagstr in ['a', 'b']`
        - **SQL Clause:**
            ```
            "Shot".tagstr = 'a' OR "Shot".tagstr LIKE '%#a#%' OR "Shot".tagstr LIKE '%#a' OR "Shot".tagstr LIKE 'a#%'
            OR
            "Shot".tagstr = 'b' OR "Shot".tagstr LIKE '%#b#%' OR "Shot".tagstr LIKE '%#b' OR "Shot".tagstr LIKE 'b#%'
            ```

    **Parameters:**

    - `field` (`sqlalchemy.orm.attributes.InstrumentedAttribute`): The SQLAlchemy model field representing the tag string (e.g., `Shot.tagstr`).
    - `comparison` (`str`): The comparison operator. Supported operators:
        - `'is'`: Checks if the tag string contains **all** specified tags.
        - `'is_not'`: Checks if the tag string does **not** contain **any** of the specified tags.
        - `'in'`: Checks if the tag string contains **any** of the specified tags.
        - `'not_in'`: Checks if the tag string does **not** contain **any** of the specified tags.
    - `value` (`str` or `list` of `str`): The tag or list of tags to filter by.

    **Returns:**

    - `sqlalchemy.sql.elements.BooleanClauseList`: A SQLAlchemy expression that can be used in query filters to apply the tag conditions.

    **Raises:**

    - `UserWarning`: If an unsupported comparison operator is provided.
    - `FilterError`: If an invalid comparison operator is used or other filtering errors occur.

    **Notes:**

    - This function is considered a workaround due to the current tag storage mechanism.
	  It is recommended to refactor the tag system to use a separate tags table or JSON fields
	  for more efficient and scalable querying.
    - The function constructs multiple `LIKE` clauses to simulate list behavior,
	  which can lead to complex and potentially inefficient SQL queries.

	The above was written by ChatGPT. Let me just add that thisis one of the
	most embarassing turds that have been lying there stinking for years.
	"""
	## print(field.name, comparison, value)

	if comparison not in (op.IS, op.IS_NOT, op._IN, op._NOT_IN):
		warnings.warn('comparision must be is/is_not')
	if comparison=='contains':
		comparison = 'is'
	if isinstance(value, basestring):
		value = [value]

	clauses = []

	for v in value:
		tag_clause = []
		strings = [
			'%#{}#%'.format(v),
			'%#{}'.format(v),
			'{}#%'.format(v)
		]

		tag_clause.append(
			field.__eq__(v) if comparison in (op.IS, op._IN) else field.__ne__(v)
		)

		if comparison in (op.IS, op._IN):
			tag_clause.extend(map(field.like, strings))
			clauses.append(m.OR(*tag_clause))
		else:
			tag_clause.extend(map(field.notlike, strings))
			clauses.append(m.AND(*tag_clause))

	if comparison in (op.IS, op.IS_NOT, op._NOT_IN):
		final_clause = m.AND(*clauses)
	else:
		final_clause = m.OR(*clauses)

	##print(f"CONDITION: {field.name} {comparison} {value}")
	##print('TAG CLAUSE: ' + qshot.sql.format_query(final_clause))
	return final_clause


def __cleanup_condition(cond, prettyprint=True):
	def clean(c):
		if isinstance(c, dict):
			c.pop('_hello',None)
			if c.get('operator')=='all':
				c.pop('operator')
			if not c.get('custom_search'):
				clean(c['conditions'])
		elif isinstance(c, list) and c and isinstance(c[0], dict):
			for cc in c:
				clean(cc)
	import copy, pprint
	cond = copy.deepcopy(cond)
	clean(cond)
	if prettyprint:
		print(pprint.pformat(cond))
	return cond

def is_m2o(table, column):
	"""
	Checks if given column is on the many side of a one to many relationship.
	``table`` can be a model class, instance, or just the name::

	>>> is_m2o('Sequence', 'shots')
	False
	>>> is_m2o('Shot', 'sequence')
	True
	"""
	if not isinstance(table, basestring):
		table = table.__tablename__
	if not isinstance(column, basestring):
		column = column.key
	schema = SCHEMA[table][column]
	table = m.TABLES[table]
	column = getattr(table, column)
	#return schema.get('collection') and not schema.get('uselist')
	return schema['relationship_type']=='m2o'

def _one_to_many(table, colname, operator, value):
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
                                 'primaryjoin': [['Shot', 'sequence_id'],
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
                                 'primaryjoin': [['Sequence', 'id'],
                                                 ['Shot', 'sequence_id']],
                                 'secondary': None},
                'type': 'RelationshipProperty',

	"""
	ids = []
	if not isinstance(value, (list, tuple)):
		if isinstance(value, (int,long)):
			value = [value]
		else:
			ids = [value['id']]
	elif all([isinstance(q, (int, long)) for q in value]):
		ids = value
	elif all([isinstance(q, dict) for q in value]):
		ids = [q['id'] for q in value]
	else:
		raise TypeError('linked must be list of ints or dicts')

	schema = SCHEMA[table.__tablename__][colname]
	column = getattr(table,  schema['relationship']['primaryjoin'][0][1])
	return OR(*[column==id_column for id_column in ids])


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
	# Todo: this does NOT belomng here with the SqlAlchemy query stuff.
	# Should make it a helper function that can be used with api.find()
	# Only used by Task ListFilterBox, which is currently not in use
	def __init__(self, query, args):
		self.args = args
		self.query = query

		#date, what, when, custom = (
		#    self.args.get('date'), self.args.get('what'),
		#    self.args.get('when'), self.args.get('custom')
		#)
		date, what, when, custom = [
		    self.args.get(x) for x in ('date', 'what', 'when', 'custom')
		]

		# todo: make this work w others as well
		start = m.Task.start_date
		end   = m.Task.due_date
		q = self.query

		if custom:
			if custom=='Previous Week':
				days = get_days_in_week(offset=-1)
			elif custom=='This Week':
				days = get_days_in_week()
			elif custom=='Next Week':
				days = get_days_in_week(offset=1)
			elif custom=='Previous Month':
				days = self.get_days_in_month(offset=-1)
			elif custom=='This Month':
				days = self.get_days_in_month()
			elif custom=='Next Month':
				days = self.get_days_in_month(offset=1)

			first, last = map2(str, days)
			q = q.filter(start<=last, end>=first)

		elif date:
			date = str(date) # for printing
			a = ' 00:00:00'
			b = ' 23:59:99'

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
		start_date = _date(year, month, 1)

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
	import datetime as dt
	def get_week_days(year, week):
		d = dt.date(year,1,1)
		if(d.weekday()>3):
			d = d + dt.timedelta(7 - d.weekday())
		else:
			d = d - dt.timedelta(d.weekday())
		dlt = dt.timedelta(days = (week-1)*7)
		days = [d + dlt]
		return d + dlt,  d + dlt + dt.timedelta(days=6)

	year = year or dt.date.today().isocalendar()[0]
	week = week or dt.date.today().isocalendar()[1]
	return get_week_days(year, week+offset)


def _get_rid_of_bobby(value):
	"""
	Stupid hack to avoid query errors due to the Qshot gui passing Bobby
	instances. Don't ask"""
	if isinstance(value, (list, tuple)):
		# This will replace any list instances in conditions with new ones,
		# but never mind
		value = [_get_rid_of_bobby(x) for x in value]
	else:
		if hasattr(value, 'this_is_bobby'):
			value = value.value
			qshot.RAISE_HELL('Still Bobby!')
		elif hasattr(value, 'silly_billy'):
			raise FilterError('This is the wrong Bobby!')
	return value

def _terrible_version_light_render_step_hack(value):
	# More filthy hacking. This most certainly doesnt belong here
	if isinstance(value, (list,tuple)):
		value = [x.lower() for x in value]
		if 'light' in value and 'render' not in value:
			value.append('render')
		if 'render' in value and 'light' not in value:
			value.append('light')
	elif isinstance(value, basestring):
		if value in ('light','render'):
			value = ('light','render')
	return value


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


		condition = ComboFilterBox__getCondition(self, caller,
		                                         ignore=['textSearch','tagstr'],
		                                         returnEmpty = True)
		guiValues = self.getGuiValues()
		textSearch = guiValues['textSearch']
		tagstr = guiValues['tagstr']
		entries = []
		import qshot.s m.gui.shotform_config as dconfig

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
