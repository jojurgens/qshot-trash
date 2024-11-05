# pyright: reportGeneralTypeIssues=true
# The type checker goes insane when the above is true, as the filter values being passed
# around can be any number of different types. Addinhg 'type: ignore' everywhere is ugly
# as hell, and reportGeneralTypeIssues altogether risks hiding other errors.
# So we simply don't spescify type for filter value arguments. Life's too short.

from __future__ import absolute_import
from qshot.qsix import basestring, long, map2


import datetime as dt
import warnings
import sqlalchemy
import sqlalchemy.orm.util
import sqlalchemy.sql.elements
import sqlalchemy.orm.attributes
from sqlalchemy import and_, or_
from sqlalchemy.sql.elements import BinaryExpression, BooleanClauseList

import qshot
from qshot import constants as c
from qshot.core.exceptions import FilterError
import qshot.sql.model as m
from qshot.sql.schema import SCHEMA
from . import query as api_query
from ._base import Operators as op, Keywords as kw
ALL, ANY, IS, IS_NOT, CONDITIONS, FILTER_OPERATOR = (
	op.ALL, op.ANY, op.IS, op.IS_NOT, op.CONDITIONS, op.FILTER_OPERATOR
)

import qshot.loggers as loggers
LOG = loggers.getLogger(__name__)

if qshot.TYPE_CHECKING:
	import qshot._typing as t
	from sqlalchemy.orm.attributes import InstrumentedAttribute # type: ignore
	from qshot.sql.base import Base, DeclarativeBase

INCLUDE_NULL = True

def do_custom_search(table, condition):
	# type: (EntityBase, dict) -> stuff
	LOG.debug('do_custom_search(%s, %s)' % (table.__tablename__, condition))

	if condition.get('name')=='filter_subshots': # pragma: no cover
		qshot.RAISE_HELL('deprecated filter_subshots')
		# Does this belong here? Old code that hasn't been merged
		criteria = condition[CONDITIONS][0][2]
		if criteria=='Not Parent/SubShot':
			return and_(table.parent_id==None,
			           or_(table._cache_parent_child==None, table._cache_parent_child==''))

		elif criteria=='Not SubShot':
			return and_(table.parent_id==None)

		elif criteria=='Parent':
			return and_(table._cache_parent_child!=None, table._cache_parent_child!='', table.parent_id==None)

		elif criteria=='SubShots':
			return table.parent_id!=None

		elif criteria=='Parent+SubShots':
			return or_(table.parent_id!=None,
			          and_(table._cache_parent_child!=None, table._cache_parent_child!=''))

		else:
			raise Exception('ssdkjdkjfkdjf')
	else: # pragma: no cover
		##raise DeprecationWarning('Old Qube resolve')
		##return do_condition(m.Renderjob, condition, None)
		from .find import _fnd
		from .db import execute
		renderquery = _fnd('Renderjob', condition)
		querystr = renderquery._queryset.format_query()
		querystr = 'SELECT shot_id FROM '+querystr.split('FROM')[1]
		shot_ids = execute(querystr)
		shot_ids = set([x['shot_id'] for x in shot_ids if x['shot_id']])
		if qshot.debug.PRINTING.do_custom_search:
			print('393h3 ' + ('/.'*30) + ' query_condition.do_custom_search()')
			print('%i fuckers:' % len(shot_ids))
			print(querystr)
		if not shot_ids:
			return table.code == 'DONT RETURN SHIT'
		return table.id.in_(shot_ids)

def _get_column_schema(*x):
	if len(x)==1:
		attr = x[0]
	else:
		attr = getattr(*x)
	attr_parent = attr.parent # mapper

	if isinstance(attr.parent, sqlalchemy.orm.util.AliasedInsp):
		table = attr_parent._target
		table_name = attr_parent._target.__tablename__
		assert table_name=='Task' # let's see now...
	else:
		table = attr_parent.mapped_table
		table_name = table.name

	return SCHEMA[table_name][attr.key]

class SingleFilter(object):
	"""
	Unfinished refactor - use SingleFilter instead of lists for filters

	Still trying to figure out the naming for these different things, but it
	goes something like this...

	   filters = [
	       ['value1', 'is', 'foo'],
	       ['value2', 'is', 'bar'],
	   ]

	May be considered as...

	    <FilterGroup> # not implemented
	       <SingleFilter ['value1', 'is', 'foo']>,
	       <SingleFilter ['value2', 'is', 'bar']>,
	"""
	def __init__(self, condition):
		self.column   = condition[0] # type: str
		self.operator = condition[1] # type: str
		self.value    = condition[2] # usually str | int | float | dt.date | dt.datetime | list | tuple | bool | None

	def __repr__(self):
		# of course this is gonna fail if value contains nasty unicode characters
		if isinstance(self.value, basestring):
			return "<SingleFilter ['%s', '%s', '%s']>" \
				   % (self.column, self.operator, self.value)
		else:
			return "<SingleFilter ['%s', '%s', %s]>" \
				   % (self.column, self.operator, self.value)

def do_condition(table, condition, cond_joins, debug=None):
	# type: (m.EntityBase, dict, list | None, dict | None) -> BinaryExpression | BooleanClauseList
	"""
	``condition`` can either be a complete condition dict: ::

		{'filter_operator: 'all',
		'conditions': [['status', 'is', ['rdy']],
					   ['usernames', 'is', 'Bobby']]}

	Or just a single filter entry: ::

	   ['usernames', 'is', 'Bobby']

	The latter only occurs when this function is called recursively by itself.
	"""
	LOG.debug('do_condition(%s, %s, %s)' % (table.__tablename__, condition, cond_joins))
	if 1:
		if condition[CONDITIONS] is None:
			qshot.RAISE_HELL('condition is None')
			return None

		expr_list = [] # type: list[BinaryExpression | BooleanClauseList]

		# Condition dict formatting really sucks bad
		# Try to avoid some common problems, and create completely new ones
		# at the same time.
		# This here is some damn ugly hacking to get Qube filter box to work
		clauses =  condition[CONDITIONS]
		if isinstance(clauses, dict):
			if clauses.get(op.CUSTOM_SEARCH): # I hate myself
				clauses = [clauses]
			else:
				while isinstance(clauses, dict):
					clauses = clauses[CONDITIONS]

		if  (len(clauses)==3
	         and isinstance(clauses[0], basestring)
	         and clauses[1] in op._operators):
			# lazy bastard forgot extra brackets - [[x, is, y]]
			clauses = [clauses]

		for cond in clauses:
			if c.JOIN_PATH in cond:
				# Build the relational condition. If for example, `table` is Project
				# and we're filtering on Project.assets.type, expression will be
				# `"Asset".type = :type_1`, while we'll add `Project.assets` to the
				# list of columns to join on. `query.QuerySet` sets up the join after
				# all conditioons have been turned into query expressions.
				expression, join = _do_relational(table, cond)

				if expression is not None: # Just `if expression` won't work here - MUST test against None
					expr_list.append(expression)
				if join:
##					qshot.RAISE_HELL('shouldnt return anything, should it?')
					# Add table.column to list of joins, eg Shot.assets
					# FixMe: What if we get several joins to same table? Shot.assets, Shot.sequence
					cond_joins.append(join)
				#return expression
			elif isinstance(cond, dict) and 'custom_query' in cond:
				# handled upstairs
				continue

			elif isinstance(cond, dict) and cond.get(op.CUSTOM_SEARCH):
				# Hacky `custom_search` conditions
				# deprecated - used for searching for subshots and renderjobs
				custom_search_expression = do_custom_search(table, cond)
				expr_list.append(custom_search_expression)

			else:
				if isinstance(cond, list) and c.JOIN_OPERATOR in cond[0]: # join2
					# 9786976 -relational condition removed
					# Cheap hacks galore
					raise FilterError('deprecated operator: >#>')
				else:
					if isinstance(cond, list):
						expression = build_single_clause(table, SingleFilter(cond))
					else:
						# Condition dict formatting is a bit... over sensitive If we somehow
						# got passed just a single condition entry (like from sidebar
						# Tags ListFilterBox), just deal with it here
						if (isinstance(cond[CONDITIONS], (list, tuple))
					        and len(cond['conditions'])==3
					        and isinstance(cond['conditions'][0], basestring)
					        and isinstance(cond['conditions'][1], basestring)
					        and cond['conditions'][1] in op._operators):
							cond['conditions'] = [cond['conditions']]
						expression = do_condition(table, cond, cond_joins=cond_joins)

					if expression is not None:
						assert isinstance(expression, (
						    sqlalchemy.sql.elements.BinaryExpression,
						    sqlalchemy.sql.elements.BooleanClauseList
						)) # print(expression)
						expr_list.append(expression)

		if any([x is None for x in expr_list]):
			raise qshot.exc.QueryError('expression is None')

		# expr_list is list of all BinaryExpression/BooleanClauseList defined above
		## print('\n'.join([str(x) for x in expr_list]))
		if expr_list is None or expr_list == []:
			return None

		if len(expr_list)==1:
			# it was only a single condition
			final_expression = expr_list[0]
		else:
			# HACK - Deal with this elsewhere: Adding missing operator to condition
			if FILTER_OPERATOR not in condition:
				assert CONDITIONS in condition
				from copy import deepcopy
				condition = deepcopy(condition)
				condition[FILTER_OPERATOR] = ALL

			# Match all clauses in expr_list, or any
			if condition[FILTER_OPERATOR] in ('and', 'any'):
				warnings.warn("Wrong operator: %s use 'all'/'any'")

			and_or = and_ if condition[FILTER_OPERATOR] in (ALL, 'and') else or_
			final_expression  = and_or(*expr_list)
		return final_expression # type: BinaryExpression | BooleanClauseList

def _do_relational(table, cond):
	# type: (m.EntityBase, dict) -> tuple[BinaryExpression | BooleanClauseList, InstrumentedAttribute | None]

	# Oh man, this is gonna be hard 2018-07-10
	LOG.debug('do_condition(%s, %s)' % (table.__tablename__, cond))             # table = Shot
	"""
	The `join_path` tells us from which column to which table the join will happen
	Should be possible to figure this out from the column schema
	For example
	 tokens = ['assets', 'Asset']
	 join_column_name = 'assets'
	 other_table_name = 'Asset'
	 other_table = <qshot.sql.model.Asset>
	"""
	tokens = cond[c.JOIN_PATH].split('.')    # type: list[str] # ['assets', 'Asset']
	join_column_name   = tokens[0]           # type: str # 'assets'
	#other_table_name = tokens[1]            # type: str # 'Asset'
	other_table = m.TABLES[tokens[1]]        # type: Base | DeclarativeBase #<class 'qshot.sql.model.Asset'>
	#del tokens

	# Get the table schema for `join_column_name` (for example 'assets' on Project)
	schema = _get_column_schema(table, join_column_name)
	relationship_type = schema['relationship_type'] # eg 'm2m' for Shot <> Asset

	if len(tokens)==2 or tokens[2]=='id':
		if relationship_type == 'o2m':
			"""
			One to many relationship. For example Project > Asset
			"""
			expression = do_condition(
			    other_table, cond, cond_joins=None, debug={'rel': 'o2m'}
			)
			return expression, getattr(table, join_column_name)

		elif relationship_type == 'm2o':
			"""
            {
                'conditions': [{
                        'conditions': [
                            ['sequence', 'is', {'code': 'q045.0', 'entity_type': 'Sequence', 'id': 4774}]
                        ],
                        'join_path': 'sequence.Sequence.id',
                        'operator': 'all',
                    },
                    {'conditions': [['project_id', 'is', 1010]], 'operator': 'all'},
                ],
                'operator': 'all',
            }
			"""
			# leftover from clean branch:
			"""

			def _do_m2o(table, other_table, cond):
				if isinstance(cond[CONDITIONS][0][2], dict) and 'id' in cond[CONDITIONS][0][2]:
					# cheap one2many hack
					# we handle these further down as well - if condition is missing
					# c.JOIN_PATH, it won't be picked up here. Will be deprecated
					assert len(cond[CONDITIONS])==1

					if cond[FILTER_OPERATOR]==ALL:
						# using `all` rather than `any` on a m2o query makes no sense - just ignore it
						# qshot.RAISE_HELL('using `all` rather than `any` on a m2o query makes no sense')
						pass
					assert len(cond[CONDITIONS])==1
					expression = _one_to_many__entity_link(
						table, join_column_name, cond[CONDITIONS][0][1], cond[CONDITIONS][0][2]
					)
					return expression, None
				else:
					expression = do_condition(
						other_table, cond, cond_joins=None, debug={'rel': 'm2o'}
					)
					return expression, getattr(table, join_column_name)
			return _do_m2o(table, other_table, cond)
			"""
			# and another one:
			"""
			from .find import AGGRESSIVE_REFACTOR
			if (
				isinstance(cond[CONDITIONS][0][2], dict)
				and 'id' in cond[CONDITIONS][0][2]
			) or (
			    # ugly fix for a bug that happemed on the api-clean branch, and is
			    # gone with the filter refactor branch. Just to stop QShot from
			    # failing when we're at thispoint in the developmeng
				AGGRESSIVE_REFACTOR is False
				and isinstance(cond[CONDITIONS][0][2], list)
				and len(cond[CONDITIONS][0][2]) == 1
				and isinstance(cond[CONDITIONS][0][2][0], dict)
				and 'id'    in cond[CONDITIONS][0][2][0]
			):
			"""

			# cheap one2many hack
			# we handle these further down as well - if condition is missing
			# c.JOIN_PATH, it won't be picked up here. Will be deprecated
			assert len(cond[CONDITIONS])==1

			if cond[FILTER_OPERATOR]==ALL:
				# using `all` rather than `any` on a m2o query makes no sense - just ignore it
				# qshot.RAISE_HELL('using `all` rather than `any` on a m2o query makes no sense')
				pass
			expression = _one_to_many(
			    table, join_column_name, 'shitboing', cond[CONDITIONS][0][2]
			)
			return expression, None

		elif relationship_type == 'm2m':
			# We should be able to figure out what the table on the other side
			# is using the schema, but that isn't implemented satisfactorally yet.
			# So just use Shotgun style column names for now - we should support that anyway
			# Actually, I kind'a think it works 2019-11
			# table, condition, cond_joins, debug
			expression = do_condition(
			    table = other_table,  # eg qshot.sql.model.Asset
			    condition = cond,  # {'join_path': 'assets.Asset', 'operator': 'all', 'conditions': [['code', 'is', 'billy']]}
			    cond_joins = None,
			    debug = {'rel': 'm2m'}
			)
			return expression, getattr(table, join_column_name)


# Trying things out - this is redundant, since schema already knows this!
"""
	# Trying things out
	attr = getattr(table, join_column_name) # InstrumentedAttribute
	prop = attr.property                  # RelationshipProperty
	local_remote_pairs = prop.local_remote_pairs

	if len(prop.local_remote_pairs[0])==2:
		local_column = prop.local_remote_pairs[0][0]                            # (Column('id', Integer(), table=<Shot>, primary_key=True, nullable=False)
	else:
		qshot.RAISE_HELL('prop.local_remote_pairs')
		local_column = prop.local_remote_pairs[0]

	if len(prop.local_remote_pairs)==2:
		remote_column = prop.local_remote_pairs[1][0]                          # Column('id', Integer(), table=<Asset>, primary_key=True, nullable=False)
	else:
		assert len(prop.local_remote_pairs[0])==2 # o2m schema['relationship_type']=='o2m'
		#[(Column('id',       table=<Asset>, Integer(), primary_key=True, nullable=False),
		#  Column('asset_id', table=<Task>,  Integer(), ForeignKey('Asset.id')))]
		remote_column = prop.local_remote_pairs[0][1]

	C:\qvisten_pipeline\_GIGAPY\flask\flask-admin\flask_admin\contrib\sqla\view.py
	remote_model = prop.mapper.class_
	column = prop.local_remote_pairs[0][0]

	# If this relation points to local column that's not foreign key, assume
	# that it is backref and use remote column data
	if not column.foreign_keys:
		column = prop.local_remote_pairs[0][1]

	column.nullable or prop.direction.name != 'MANYTOONE'
"""


def build_single_clause(table, single_condition):
	"""
	Single clause - result is a BinaryExpression or BooleanClauseList
	"""

	LOG.nag('build_single_clause(%s, %s)' % (table.__tablename__, single_condition))
	# type: (m.EntityBase, SingleFilter) -> vaffelpiss
	if not isinstance(single_condition, SingleFilter):
		raise TypeError('single_condition')

	# A  SingleFilter represents a single entry in a list of filters.
	# For example, the filter entry ['email', 'is',  'jo@qvisten.no']
	# becomes <SingleFilter 'email' is 'jo@qvisten.no'>
	attr, comparison, value = (
		single_condition.column,
		single_condition.operator,
		single_condition.value,
	)

    # Note:`value` can be any valid database value, and is handled according to the db schema
    # Type checking needs to be off for `value`, or we'll just drown in false positives

	# Get the schema definition for attr (sql column) from qshot.sql.schema
	schema = _get_column_schema(table, attr)

	if attr=='projectname':
		# You really should use project_id, not projectname. But this is Qshot,
		# so anything goes
		warnings.warn('Using projectname in filter is slower than using project_id')
	elif attr=='project_id' and isinstance(value, basestring):
		# Hm... Seems there are some cases where passed `project_id` value
		# is actually a string (projectname, or simply wrong type?). Just
		# see if the string only contains number and keep on truckin', or
		# raise TypeError if that isn't the case. Not sure if this has ever
		# happened in the last few years though
		if all([x.isdigit() for x in value]):
			value = int(value)
		else:
			raise TypeError('project_id must be a number')

	if schema['relationship_type']=='m2o':
		# If column is on the many side of a one to many relationship, call a
		# different function. Kind'a deprecated?
		qshot.RAISE_HELL('o2m')
		return _one_to_many(table, attr, comparison, value)

	# Check if the comparison/operator argument is named correctly - eg 'is', 'is_not'
	# FixMe: Move this to SingleFilter
	comparison = _check_comparision_argument(comparison)

	if attr == 'tagstr':
		# Hacky tag clause builder. Tags behave as if they were lists as far as
		# the gui is concerned, but are actually just strings where the tags are
		# separated by '#'
		return tag_hack(getattr(table, attr), comparison, value) # type: BinaryExpression | BooleanClauseList

	# Get the attribute from the SQL table
	attr = getattr(table, attr)

	FILTER_EMPTY = False

	# qs 4 old

	if schema['nullable']:
		# For nullable columns, check if any of the filter values are None or ''.
		# Sql does silly things with NOT IN queries where the column value is
		# either NULL or empty string. We need to improve this - the current
		# hack may break in some cases
		if isinstance(value, (tuple, list)):
			if isinstance(value, tuple):
				value = list(value)
			if any([x in value for x in ('', None, '$NULL')]):
				FILTER_EMPTY = True
				for nada in ('', None, '$NULL'):
					if nada in value:
						value.pop(value.index(nada))

			"""
			value = list(value)
			if any([x in value for x in ('', None, '$NULL')]):
				FILTER_EMPTY = True
				for nada in ('', None, '$NULL'):
					if nada in value:
						value.pop(value.index(nada))
			"""
			#value = [x for x in value if x not in (None, '', '$NULL')]

		elif value in (None, '', '$NULL'):
			if schema['type'] in ('Unicode', 'String', 'VARCHAR', 'Text'):
				FILTER_EMPTY = True
				value = ''
			else:
				value = None
		#value = str(value)

	if table.__tablename__=='TaskWork':
		any_or_none_predicate = _any_or_none2(attr, comparison, value)
	else:
		any_or_none_predicate = _any_or_none(attr, comparison, value)
	if any_or_none_predicate is not None:
		return any_or_none_predicate # print(any_or_none_predicate)

	#-----------------------------------------------------------------------
	# For a column-based attribute you can get at the column and its type
	# via attr.property.columns[0].type
	# https://groups.google.com/forum/#!topic/sqlalchemy/4SPZWup1-iY
	##if str(attr) != 'Shot.takes'\
	##   and str(attr.property.columns[0].type) == 'DATETIME':
	##	if E.__tablename__ != 'Version':



	if comparison in (IS, IS_NOT):
		clause = make_is_isnot_expr(attr, comparison, value, FILTER_EMPTY)
	elif comparison in op._like_operators:
		clause = make_like_expr(attr, comparison, value, FILTER_EMPTY)
	elif comparison in op._size_operators:
		clause = make_smaller_larger_expr(attr, comparison, value, schema)
	elif comparison in (op.BETWEEN, op.NOT_BETWEEN):
		clause = make_between_expr(attr, comparison, value)
	elif comparison in (op.ON, op.ON_DATE):
		clause = make_on_date_expr(attr, value) #
	else:
		raise NotImplementedError('comparison operator {} is not supported'.format(comparison))
	# print(clause)   clause.__dict__
	return clause


def make_is_isnot_expr(
	attr,          # type: sqlalchemy.orm.attributes.InstrumentedAttribute
	comparison,    # type: str
	value,         # type: str | int | float | dt.date | dt.datetime | list | tuple | bool | None
	filter_empty,  # type: bool
	include_null = None # type: bool | bool
	):

	#def make_is_isnot_expr(attr, comparison, value, FILTER_EMPTY, include_null=None):

	"""
	Constructs an SqlAchemy `foo = 'bar'` or `foo != 'bar' expression.

	Generates a clause based on the comparison between an attribute and a
	value. The function takes four required arguments:

	:attr: the attribute to compare
	:comparison: the comparison operator to use (e.g., ==, !=, in, not in, etc.)
	:value: the value to compare the attribute against
	:FILTER_EMPTY: a flag indicating whether to include empty values ('' or None) in the comparison

	Additionally, the function has an optional argument `include_null` that,
	if set, indicates whether to include None values in the comparison.

	The function starts by calling _get_column_schema to retrieve the schema
	for the attribute. Then, based on the value of FILTER_EMPTY, it generates
	the clause in one of two ways.

	If FILTER_EMPTY is True, the clause is generated using the and_ or or_
	operator based on whether the comparison is 'is' or 'is_not', respectively.
	The clause will include None or an empty string ('') in the comparison.

	If FILTER_EMPTY is False, the clause is generated by checking the value
	of comparison. If the comparison is 'is', the clause is generated using
	the attr attribute directly. If the comparison is not 'is', the clause
	will be generated to include or exclude None values based on the value of
	include_null.

	Finally, the generated clause is returned by the function.

	Okay, boomer
	"""
	schema = _get_column_schema(attr)

	if isinstance(value, (list, tuple)) and len(value)==1:
		value = value[0]

	if filter_empty:
		# NULL or '' is included explicitely in filters
		## and_or = or_ if comparison==IS else and_

		if isinstance(value, (list, tuple)):
			if schema['type'] in ('Unicode', 'String', 'VARCHAR', 'Text'):
				value2 = [''] + value # type: ignore
				if comparison==IS:
					clause = or_(attr==None, attr.in_(value2))
				else:
					clause = and_(attr!=None, attr.notin_(value2))

			else:
				if comparison==IS:
					clause = or_(attr==None, attr.in_(value))
				else:
					clause = and_(attr!=None, attr.notin_(value))
		else:
			if schema['type'] in ('Unicode', 'String', 'VARCHAR', 'Text'):
				clause = (
					or_(attr == None, attr == '')
					if comparison == IS
					else and_(attr != None, attr != '')
				)
			else:
				if comparison==IS:
					clause = or_(attr==None, attr==value)
				else:
					clause = and_(attr!=None, attr!=value)
	else:
		if comparison==IS:
			clause = (
			    attr.in_(value) if isinstance(value, (list, tuple)) else attr==value
			)
		else:
			include_null = INCLUDE_NULL if include_null is None else include_null
			if schema['nullable'] and include_null:
				not_str__not_list = (
				    attr.notin_(value)
				    if isinstance(value, (list, tuple))
				    else attr!=value
				)
				clause = or_(attr==None, not_str__not_list)
			else:
				clause = (attr.notin_(value)
					      if isinstance(value, (list, tuple))
					      else attr!=value)

	return clause # type: BinaryExpression | BooleanClauseList

def make_like_expr(
    attr,          # type: sqlalchemy.orm.attributes.InstrumentedAttribute
    comparison,    # type: str
    value,         # type: str | int | float | dt.date | dt.datetime | list | tuple | bool | None
    filter_empty   # type: bool
    ):
	"""
	Generates an SQL LIKE expression.

	- `attr`: A SQL expression representing the column you want to filter on.
	- `comparison`: The type of comparison to perform, using the comparison operators.
					This can be one of "startswith", "endswith", "contains", not_startswith",
					"not_endswith", or "not_contains".
	- `value`: The value to compare the column to.
	- `FILTER_EMPTY`: A flag that determines how to handle NULL values.
	"""
	# todo: https://docs.sqlalchemy.org/en/13/core/sqlelement.html#sqlalchemy.sql.expression.ColumnElement.contains

	return _like(attr, comparison, value, filter_empty) # type: BinaryExpression | BooleanClauseList


def _like(
    attr,          # type: sqlalchemy.orm.attributes.InstrumentedAttribute
    comparison,    # type: str
    value,         # type: str | int | float | dt.date | dt.datetime | list | tuple | bool | None
    FILTER_EMPTY   # type: bool
    ):
	schema = _get_column_schema(attr)

	# Make sure the the passed string values have correctly placed % signs
	def make_likable(value):
		if value and '%' not in value:
			value = value.replace('*', '%')
			if '%' not in value:
				if comparison in (op.STARTSWITH, op.NOT_STARTSWITH):
					value = value+'%'
				elif comparison in (op.ENDSWITH, op.NOT_ENDSWITH):
					value = '%'+value
				else:
					value = '%'+value+'%'
		return value

	if isinstance(value, (list, tuple)):
		value = map2(make_likable, value)
		if len(value)==1:
			value = value[0]
		#else:
		#	value = map2(sqlalchemy.Text, value)
	else:
		value = make_likable(value)
	# .........................................................................

	# Perform the comparison operation specified by `comparison`
	# with the `LIKE` operator for the specified `value`

	if comparison in (op.STARTSWITH, op.ENDSWITH, op.CONTAINS):
		# Check if the comparison operator is one of "startswith", "endswith",
		# or "contains". If the value is a list return an OR expression containing
		# multiple LIKE clauses; else return a single LIKE expression.
		if isinstance(value, (list, tuple)):
			return or_(*map2(attr.like, value))# type: BinaryExpression | BooleanClauseList
		else:
			return attr.like(value)# type: BinaryExpression | BooleanClauseList

	elif comparison in (op.NOT_STARTSWITH, op.NOT_ENDSWITH, op.NOT_CONTAINS):
		# Check if the comparison operator is one of "not_startswith", "not_endswith",
		# or "not_contains", and return corresponding LIKE expressions
		if schema['nullable']:
			# If the column is nullable, return an OR clause that
			# allows for either a `NULL` value or a `NOT LIKE` expression.
			#
			# ToDo: This needs to be done in a better way!
			if isinstance(value, (list, tuple)):
				not_like_clauses = map2(attr.notlike, value)
				return or_(attr==None, and_(*not_like_clauses))
			else:
				return or_(attr==None, attr.notlike(value))

		elif isinstance(value, dict):
			# Some guis are passing dicts instead of strings for filter values.
			# Just deal with it quietly.
			raise TypeError('filter value is dict where it should be string')
			#cond = SingleFilter([attr.name, comparison, value['code']])
			#single_clause_oh_my_god_this_sucks = do_single_clause(table, cond)
			#return single_clause_oh_my_god_this_sucks
		else:
			if isinstance(value, (list, tuple)):
				return and_(map2(attr.notlike, value))
			else:
				return attr.notlike(value)

	elif comparison == kw.on_date: # 3.2
		# Do like operations on dates - is this bad?
		if str(attr.property.columns[0].type) not in ('DATE','DATETIME'):
			raise FilterError("'on' comparisions can only be used on date and datetime columns")
		else:
			return make_on_date_expr(attr, value)
	else:
		raise FilterError("Unsupported comparison operator: '%s'"%comparison)

def make_smaller_larger_expr(
        attr,        # type: t.InstrumentedAttribute
        operator,    # type: str
        value,       # type: t.DB_VALUE_TYPES # type: str | int | float | dt.date | dt.datetime | list | tuple | bool | None
        schema, # type: dict
        include_null = None # type: bool
    ):
	if operator == op.SMALLER:
		clause = attr.__lt__(value) # NULL
	elif operator == op.SMALLER_OR_EQUAL:
		clause = attr.__le__(value) # NULL
	elif operator == op.LARGER:
		clause = attr.__gt__(value)
	elif operator == op.LARGER_OR_EQUAL:
		clause = attr.__ge__(value)
	else:
		raise qshot.exc.ArgumentError('%s is not an operator supported by make_smaller_larger_expr()' % operator)

	if (
		schema['type'] in ('Integer', 'Float', 'Bool')
		and operator in (op.SMALLER, op.SMALLER_OR_EQUAL)
	):
		# Default in MySQL is to NOT include NULL in `smaller than` queries, but since
		# that has been QShot's behaviour so far, we're keeping it for now
		include_null = INCLUDE_NULL if include_null is None else include_null
		if include_null and operator in (op.SMALLER, op.SMALLER_OR_EQUAL):
			clause = or_(attr==None, clause)
	return clause

def make_between_expr(
	attr,          # type: sqlalchemy.orm.attributes.InstrumentedAttribute
	operator,       # type: str
	values,         ## type: str | int | float | dt.date | dt.datetime | list | tuple | bool | None
	include_null = None # type: bool
	):
	if len(values) != 2:
		raise FilterError("'on' comparisions can only be used on date and datetime columns")

	if operator == op.BETWEEN:
		clause = and_(attr >= values[0], attr <= values[1])
		clause
	elif operator == op.NOT_BETWEEN:
		clause = or_(attr < values[0], attr > values[1]) # NULL
	else:
		raise qshot.exc.ArgumentError('%s is not an operator supported by make_smaller_larger_expr()' % operator)

	include_null = INCLUDE_NULL if include_null is None else include_null
	if include_null and operator==op.NOT_BETWEEN:
		clause = or_(attr==None, clause)
	return clause

def _check_comparision_argument(
	comparison # type: str
	):
	# FixMe: Merge `find__sanitize_find_arguments`, `_check_comparision_argument`, `_validate_sub_condition`
	#op = comparison
	if comparison.startswith('!'):
		#op = op[1:]
		raise FilterError('Negating operators is disabled for the time being')

	if comparison not in op._operators:
		if comparison in kw._allowed:
			warn = ("Filter operator name: '%s' should be '%s'"
					% (comparison, kw._allowed[comparison]))
			raise FilterError(warn)
		else:
			print('Valid operators: %s' % ', '.join(op._operators))
			raise FilterError("Unknown filter operator:  '%s'" % comparison)

	return comparison
# ***/*/*/ *-/ */ */ */* /- /* */ -** /-* / /* /-/ */ */
"""
qs38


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
"""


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
				return or_(field.in_(value), field == None)
			elif comparison=='is_not':
				return and_(field.notin_(value), field != None)
			else:
				raise FilterError(errormessage)
		return

	elif value == '$NULL':
		if comparison=='is':
			return or_(field==None, field=='')
		elif comparison=='is_not':
			return and_(field != None, field != '')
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
	#if schema['type'] not in ('VARCHAR', 'String', 'Unicode', 'Text',
	#                          'DateTime', 'Date'):
	#	#Integer, RelationshipProperty, PickleType, Boolean, Float, BigInteger, TIMESTAMP, DECIMAL
	#	return

	errormessage = (
		"Invalid operator '%s' for filtering by NULL/empty strings. "
		"Only 'is' and 'is_not' are supported." % comparison
	)
	if value in (None,'','- None', 'None', 'NONE', 'NULL', '- All', '- Any'):
		#raise FilterError("Use '$NULL' when filtering by NULL or empty strings")
		value = c.FILTER_NONE

	if isinstance(value, tuple):
		value = list(value)

	if isinstance(value, list) and len(value)==1:
		value = value[0]

	if isinstance(value, list):
		# huh?
		## qshot.RAISE_HELL(errormessage, force=False, exception_class=None, echo=False)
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
			return or_(field==None, field=='')
		elif comparison=='is_not':
			return field > ''
		else:
			raise FilterError(errormessage)

def make_on_date_expr(
    attr,  # type: sqlalchemy.orm.attributes.InstrumentedAttribute
    value, ## type: str | dt.date | dt.datetime | None
    ):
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
	clause    = m.and_(attr >= start_str, attr < end_str)
	return clause # type: BinaryExpression | BooleanClauseList


def tag_hack(
    attr,          # type: sqlalchemy.orm.attributes.InstrumentedAttribute
    comparison,    # type: str
    value          # type: ignore # can be list or str, but just want to make the stupid typecheker shut up about it
    ):
	""" Constructs a SQLAlchemy expression to filter records based on tag conditions.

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
			attr.__eq__(v) if comparison in (op.IS, op._IN) else attr.__ne__(v)
		)

		if comparison in (op.IS, op._IN):
			tag_clause.extend(map(attr.like, strings))
			clauses.append(m.OR(*tag_clause))
		else:
			tag_clause.extend(map(attr.notlike, strings))
			clauses.append(m.AND(*tag_clause))

	if comparison in (op.IS, op.IS_NOT, op._NOT_IN):
		final_clause = m.AND(*clauses)
	else:
		final_clause = m.OR(*clauses)

	##print(f"CONDITION: {attr.name} {comparison} {value}")
	##print('TAG CLAUSE: ' + qshot.sql.format_query(final_clause))
	return final_clause

def _one_to_many(
    table,    # type: m.EntityBase
    colname,  # type: str
    operator, # type: str
    value     ## type: str | int | float | dt.date | dt.datetime | list | tuple | bool | None
    ):
	# cheap hacking - figure out a way to know if we should do a join or just filter by id
	# Doing this with Version is unstable
	# SELECT id,projectname,CODE FROM VERSION WHERE sequence_id IS NULL and_ shot_id IS NOT NULL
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
	return or_(*[column==id_column for id_column in ids]) # type: BinaryExpression | BooleanClauseList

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
		year = year or dt.date.today().year
		month = month or dt.date.today().month
		start_date = dt.date(year, month, 1) # type: ignore # stupid PyLance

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
		return days,  days + dt.timedelta(days=6) # type: ignore

	year = year or dt.date.today().isocalendar()[0]
	week = week or dt.date.today().isocalendar()[1]
	return get_week_days(year, week+offset)
