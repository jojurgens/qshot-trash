from qshot.qsix import basestring

__all__ = ['QuerySet']

import os
import warnings
from copy import deepcopy

import sqlalchemy
from sqlalchemy import or_
from sqlalchemy.orm.attributes import InstrumentedAttribute
from sqlalchemy.sql.elements import BinaryExpression, BooleanClauseList


import qshot
from qshot import ArgumentError, constants as c
from qshot import loggers
import qshot.sql.helpers as sqh
import qshot.sql.model as m
from . import query_debug
from . import scratch as api_scratch
from . import query_helpers
from ._base import Operators as op
if qshot._PY3:
	from .query_filters_clean import clean_filters
ALL, ANY, IS, IS_NOT, CONDITIONS, FILTER_OPERATOR = (
	op.ALL, op.ANY, op.IS, op.IS_NOT, op.CONDITIONS, op.FILTER_OPERATOR
)

if qshot.TYPE_CHECKING:
    import sqlalchemy.orm.query

_log = loggers.getLogger(__name__)

DEFAULT_ORDER_BY =  'code'
_PRINT_QUERIES = False

class QuerySet(object):

	def __init__(self,
	             entity_type = '',
	             conditions = None,   # type: dict | None
	             fancyfilters = None, # type: list | None
	             expressions = None,  # type: list | None
	             q_columns = None,    # type: list | None # ugly argument name used for debugging
	             qq_linked = None,    # type: list | None # ugly argument name used for debugging
	             q_order_by = None,   # type: list | None # ugly argument name used for debugging
	             q_group_by = None,   # type: list | None # ugly argument name used for debugging
	             caller = '',         # debug helper
	             query_name = '',     # debug helper
	             text_search = '',
	             include_retired = False,
	             **kwargs
				 ):
		#-----------------------------------------------------------------------
		args = {k: v for k, v in locals().copy().items() if k != 'self'}
		self._args = {}
		for k, v in args.items():
			if isinstance(k, InstrumentedAttribute):
				if qshot.__version__.startswith('3'):
					self._args[k] = v
				else:
					raise TypeError(k)
			elif v not in (None, [], {}, ''):
				if k in ('expressions', 'q_columns', 'q_order_by', 'q_group_by'):
					self._args[k] = v[:]
				else:
					self._args[k] = deepcopy(v)

		# The condition and fancyfilters args may be modified by the QuerySet
		# class, so deepcopy them so that the original value isn't changed upstairs

		if 'dev' in __file__.lower() and (conditions or fancyfilters) and qshot._PY3:
			# Trying out the new filter cleaner.
			# We will still tun the older filter cleanup fucntions until we're ceretain this one works
			if conditions:
				conditions = clean_filters(conditions)
			elif fancyfilters:
				fancyfilters = clean_filters(fancyfilters)
			#import pprint
			#pprint.pprint(conditions or fancyfilters)
			#print('-'*80)
		
		# Run various type checks and assert that no deprecated args are passed
		query_debug._validate_query_args(
			args, kwargs, conditions, fancyfilters, query_name, expressions
		)
		del args
		# -----------------------------------------------------------------------

		self.table = m.TABLES[entity_type]
		isinstance(self.table, m._b.EntityBase) # WingIDE helper

		self._query_name = query_name or caller
		self._entity_type = entity_type
		del caller

		fancyfilters, conditions, joins, joins2 = self._cleanup_fancyfilters(
		    fancyfilters, conditions, query_name
		)
		if conditions:
			query_debug.cleanup_and_validate_conditions(conditions)

		self._build_query(
			fancyfilters, query_name, q_columns, q_group_by, include_retired,
			expressions, qq_linked, text_search, entity_type, q_order_by,
			conditions, joins, joins2
		)

	# __init__() used to be one insanely large method, but it has been split up
	# into multiple methods. The order of the following methods may seem a
	# bit strange, but that is so that we can preserve Git Blame as much as
	# possible even after splitting the code

	def _cleanup_fancyfilters(self, fancyfilters, conditions, query_name = ''):
		# type: (list | None, dict | None, Optional[str]) -> tuple[list, dict, list, list]

		# FANCYFILTERS TO CONDITIONS -------------------------------------------
		# Cleanup fancyfilters and see if any joins are included (amazingly ugly hack)

		joins, joins2 = [], []
		if isinstance(fancyfilters, list) and fancyfilters:
			fancyfilters = deepcopy(fancyfilters)
			if not isinstance(fancyfilters[0], list): # pragma: no cover
				# fancyfilters should always be passed as a list containing
				# individual expressions - eg [['id', 'is', 1]]. If user passed a
				# single expression - eg ['id','is',1] just change it quietly
				fancyfilters = [fancyfilters]

			# look for any joins
			# old crappy code, including ugly backw compat ways
			for i, f in enumerate(fancyfilters[:]):
				if c.JOIN_OPERATOR in f[0]:
					# Used by EntityList._fetch_many_to_many()
					# Don't think it's used by gui
					if query_name not in ('q::fetch_many_to_many', 'q::load_takes'):
						qshot.RAISE_HELL('query joins2') # 3.5filters
					joins2.append(fancyfilters.pop(i))
			if not os.getenv('RUNNING_UNITTEST') and qshot.debug.EXCEPTIONS['api']: # pragma: no cover
				raise RuntimeError('conditions')

			if fancyfilters:
				conditions = {FILTER_OPERATOR: ALL, CONDITIONS: fancyfilters}
			else:
				assert joins or joins2

		elif isinstance(fancyfilters, dict): # pragma: no cover
			qshot.RAISE_HELL('fancyfilters argument is actu7ally conditions') # 2022-07
			conditions = fancyfilters

		elif fancyfilters:
			raise TypeError('fancyfilters') # pragma: no cover

		return fancyfilters, conditions, joins, joins2

	def _build_query(self,
					fancyfilters, # type: list | None
					query_name,   # type: str
					q_columns,    # type: list | None
					q_group_by,   # type: list | None
					include_retired, # type: bool
					expressions,  # type: list[BinaryExpression | BooleanClauseList] | None
					qq_linked,    # type: list | None
					text_search,  # type: str
					entity_type,  # type: str
					q_order_by,   # type: list | None
					conditions,   # type: dict | None
					joins,        # type: list | None
					joins2        # type: list | None
					):
		q_columns = query_helpers.cleanup_columns_argument(self.table, q_columns)

		self.query = self.table.query(
		    #group_by = q_group_by,
		    include_retired = include_retired,
		    precommit = c.precommit_false,
		    *(q_columns or [])
		) # type: sqlalchemy.orm.query.Query
		del q_columns, include_retired

		if expressions:
			_log.nag('Add expressions to query') # type: ignore
			self.add_expressions(query_name, *expressions)
		del expressions

		if qq_linked: # task filters only
			_log.debug('Add qq_linked to query')
			self.add_linked(qq_linked)
		del qq_linked

		if joins2: # covered, but is it used by gui?
			_log.debug('Add joins2 to query')
			self.add_joins(joins2)
		del joins2

		# Filthy text search hacks - resolve text search string such as
		# ids separated by line breaks, [lists], qshot://, id:, cut_duration: etc
		# FixMe: Move this to find()
		if text_search and text_search.strip():
			# -- missing coverage
			_log.debug('Add text_search to query')
			self.query = api_scratch.text_search(
				self, entity_type, text_search
			) # type: sqlalchemy.orm.query.Query
		del entity_type, text_search

		self.add_conditions(conditions, joins)
		del joins

		if q_group_by: # this should be in Base.query()  (task_sidebar_load)
			# -- missing coverage
			_log.debug('Add group_by to query')
			if isinstance(q_group_by, basestring):
				q_group_by = [q_group_by]
			self.group_by(*q_group_by)
		del q_group_by

		self.order_by(q_order_by)
		del q_order_by

		self._conditions = conditions
		self._fancyfilters = fancyfilters

		if _PRINT_QUERIES: # pragma: no cover
			print(('-' * 80) + '# 03ldkd')
			print(__file__.replace('.pyc', '.py') + ' # e30e4j')
			self.print_query()
			print('-' * 80)

	def add_conditions(self, conditions, joins):
		# type: (dict | None, list | None) -> None
		from . import query_condition

		if conditions and not conditions[CONDITIONS]:
			if not os.getenv('RUNNING_UNITTEST'):
				qshot.RAISE_HELL('Empty condition')
			return
		elif conditions:
			# Look for relational filters on the top level of the condition
			# and do those separately
			assert CONDITIONS in conditions
			##assert 'operator' in conditions
			assert isinstance(conditions[CONDITIONS], list)

			# Any relational clauses have already been removed from
			# condition dict. If there are *no* other conditions, ``do_condition``
			# will return None, instead of a BooleanClauseList
			# TODO: Remove any relational clauses from condition dict first
			cond_joins = []
			expression = query_condition.do_condition(
				self.table, conditions, cond_joins
			)

			##if expression is not None: - 3.5filters
			if (expression is not None
			   and not isinstance(expression, (BinaryExpression, BooleanClauseList))):
				qshot.RAISE_HELL(type(expression))
			#else:
			self.query = self.query.filter(expression)

			if joins:
				qshot.RAISE_HELL('query > joins')
			if cond_joins:
				for instr_attr in cond_joins:
					self.query = self.query.join(instr_attr)


			# Look for custom queries in conditions dict
			custom_queries = []
			for cond in conditions['conditions']:
				if isinstance(cond, dict):
					if 'custom_query' in cond:
						custom_queries.append(cond['custom_query'])
					elif cond['conditions']:
						for x in cond['conditions']:
							if isinstance(x, dict) and 'custom_query' in x:
								custom_queries.append(x['custom_query'])

			if custom_queries:
				# fuckit, improve later
				assert custom_queries[0]['what'] == 'shots_w_version_date_mismatch'
				from .query_custom import shots_w_version_date_mismatch
				self.query = shots_w_version_date_mismatch(
				    query=self.query, **custom_queries[0]['arguments']
				)

	def group_by(self, *criterions):
		"""
		Apply one or more GROUP BY criterias to the query and return
		the newly resulting `QuerySet`.
		"""
		criterions2 = []
		for entry in criterions:
			if isinstance(entry, basestring) and qshot.sql.SQA_1_4:
				entry = sqlalchemy.text(entry)
			criterions2.append(entry)
		self.query = self.query.group_by(*criterions2) # todo: Resolve columns
		return self

	def order_by(self, columns):
		"""
		Add an ``ORDER BY`` clause to the query.

		``columns`` may be a list of
		``InstrumentedAttribute`` instances - eg ``[table.column1,
		table.column2.asc()]``, column names or tuples of column names and sort
		direction. ::

		  api.find('Shot', qq_order_by=['title']))
		  api.find('Shot', qq_order_by=['title ASC']))
		  api.find('Shot', qq_order_by=['title ASC', 'project_id DESC']))
		  api.find('Shot', qq_order_by=[m.Shot.title]))
		  api.find('Shot', qq_order_by=[m.Shot.title]))
		  api.find('Shot', qq_order_by=[m.Shot.title.asc()]))
		"""
		if str(columns) in ('None', '', '[]', '()'):
			if DEFAULT_ORDER_BY and hasattr(self.table, DEFAULT_ORDER_BY):
				# Having default ordering is silly, but there's
				# many places where this is expected, so keep it for now
				columns = [getattr(self.table, DEFAULT_ORDER_BY)]
			else:
				return self
		instrumented_attributes = query_helpers.order_by(self.table, columns)
		self.query = self.query.order_by(*instrumented_attributes)
		return self

	def add_expressions(self, query_name, *expressions):
		self.query = self.query.filter(*expressions)
		return self

	def add_linked(self, linked):
		if linked and linked.get('Task'):
			self.query = _find_shots_by_task(
				entity_type  = self._entity_type,
				shot_query   = self.query,
				task_filters = linked['Task'],
			)
		else: # pragma: no cover
			raise NotImplementedError('tasks only')

	def add_joins(self, joins):
		if self._args['query_name'] not in ('q::fetch_many_to_many', 'q::load_takes'): # pragma: no cover
			qshot.RAISE_HELL('add_joins')
		if len(joins) > 1: # pragma: no cover
			raise ArgumentError('only one join for now')

		attr, other = joins[0][0].split(c.JOIN_OPERATOR)         # eg shots>#>Shot.id > Shot, notes
		attr = getattr(self.table, attr)                         #    Note.shots
		other_type, other_attr = other.split('.')                #    Shot, id
		other_attr =  getattr(m.TABLES[other_type], other_attr)

		comparison, value = joins[0][1:]                         #    'is', [123, 456, 789, 666]
		if comparison != IS:
			raise ArgumentError('only is')
		if not isinstance(value, (list, tuple)):
			raise ArgumentError('value must be list')

		_log.debug('Add join to query, on %s/%s' % (attr, other_attr))
		self.query = (
		    self.query.join(attr)
		              .filter(other_attr.in_(value))
		              .group_by(self.table.id)
		)
		# DISTINCT!
		return self.query # type: sqlalchemy.orm.query.Query

	def print_query(self, pretty=True, separator=''): # pragma: no cover
		if isinstance(pretty, basestring) or isinstance(separator, bool):
			raise TypeError('separator argument goes last')
		formatted = self.format_query()
		if separator:
			print(('-'*80) + '# 23452')
		print(formatted)

	def format_query(self, pretty=True):
		return sqh.format_query(self.query, pretty=pretty)

	def query_all(self): # pragma: no cover
		"""Execute all() on SqlAlchemy query instance."""
		# Only used by EntityList.records, but perhaps we want to support it and
		# use it more? Easier to debug with this, since we handle errors in a way
		# that is more useful in the error log.
		return self.query.all()

	def _debug_info(self):
		return {'ERRLOG:querystr': self.format_query()}


def _find_shots_by_task(entity_type, shot_query, task_filters):

	# TODO: This is INSANELY slow in some cases
	# TODO: Some kind'a subquery or something?

	from sqlalchemy.orm import aliased
	if qshot.TYPE_CHECKING:
		from sqlalchemy.orm.util import AliasedClass
	from . import query_condition
	table = m.TABLES[entity_type]

	clauses = [] ## type: list[BinaryExpression | BooleanClauseList]
	aliases = [] ## type: list[AliasedClass]

	for condition_group in task_filters[CONDITIONS]:
		for condition in condition_group[CONDITIONS]:
			# eg [['status', 'is', ['apr']],
			#     ['step', 'is', 'anim'],
			#     ['projectname', 'is', u'big_buck_bunny'],
			#     ['link_type', 'is', 'Shot']]
			if condition[0] == 'task_assignees':
				condition[0] = 'usernames'
				condition[2] = [condition[2][0]['shortname']]

		# We need to use aliases for Task table when filtering by status on
		# multiple steps. FixMe: Check if condition actually requires aliases
		aliases.append(aliased(m.Task))
		clause  = query_condition.do_condition(aliases[-1], condition_group, cond_joins=None)
		clauses.append(clause)

	if clauses:
		# none-Task table last, eg Shot
		aliases.append(table.tasks)

		if task_filters[FILTER_OPERATOR]==ANY:
			shot_query = shot_query.join(*aliases).filter(or_(*clauses))
		else:
			shot_query = shot_query.join(*aliases).filter(*clauses)
		shot_query = shot_query.group_by(table.id)## type: sqlalchemy.orm.query.Query
	return shot_query # type: sqlalchemy.orm.query.Query
