from __future__ import print_function, absolute_import
from qshot.qsix import basestring

import sqlalchemy
import qshot
import qshot.sql
from ._base import Operators as op
ALL, ANY, IS, IS_NOT, CONDITIONS, FILTER_OPERATOR = (
	op.ALL, op.ANY, op.IS, op.IS_NOT, op.CONDITIONS, op.FILTER_OPERATOR
)

def order_by(table, column_entries):
	"""
	Add an ``ORDER BY`` clause to the query.

	``column_entries`` may be a list of
	``InstrumentedAttribute`` instances - eg ``[table.column1,
	table.column2.asc()]``, column names or tuples of column names and sort
	direction.

	Any of the following arguments are valid GONNA DEPRECATE MOST!: ::

	   order_by(<table>, ('code', 'asc'))
	   order_by(<table>, ('seqname', 'shotname'))
	   order_by(<table>, ('seqname', 'asc'), 'shotname')
	   order_by(<table>, (Version.seqname, 'asc'), 'shotname')
	   order_by(<table>, (Version.seqname.asc(), ('shotname', 'desc')
	"""
	if not isinstance(column_entries, (list, tuple)):
		if qshot.__version__.startswith('3'):
			column_entries = [column_entries]
		else:
			# We tried to be flexible here and support different ways of passing
			# columns, but it just got way too complicated.
			raise TypeError('order_by: columns must be list')

	if len(column_entries)==2 and str(column_entries[1]).lower() in ('asc', 'desc'):
		raise TypeError('order_by: columns must be list')

	from sqlalchemy.sql.elements import UnaryExpression
	from sqlalchemy.orm.attributes import InstrumentedAttribute
	cols = []

	for entry in column_entries:
		if isinstance(entry, (list, tuple)):
			if all([isinstance(x, (UnaryExpression, InstrumentedAttribute))
					for x in entry]):
				cols.extend(entry)
				continue
			else:
				assert len(entry)==2
				column, order = entry
		elif isinstance(entry, basestring) \
			 and entry.split(' ')[-1].lower() in ('asc', 'desc'):
			column, order = entry.split(' ')
		else:
			column, order = entry, ''
		# edge case: User passing list of both expressions and strings
		# user shouldn't do that

		if isinstance(column, UnaryExpression):
			if order:
				raise qshot.exc.FilterError("Don't be silly")
			attr = column
		elif isinstance(column, InstrumentedAttribute):
			attr = column
		elif not column:
			raise qshot.exc.FilterError('order_by column is empty')
		elif isinstance(column, str):
			attr = getattr(table, column)
		else:
			raise TypeError('Expected string or InstrumentedAttribute - got %s' % type(column))

		if order.lower().startswith('asc'):
			attr = attr.asc()
		elif order.lower().startswith('desc'):
			attr = attr.desc()
		elif order:
			raise qshot.exc.QueryError("Expected 'asc' or 'desc'")
		cols.append(attr)
	return cols # list[UnaryExpression | InstrumentedAttribute]

def cleanup_columns_argument(table, columns):
	if not columns:
		return []
	else:
		columns2 = []
		for col in columns:
			if isinstance(col, basestring) and qshot.sql.SQA_1_4:
				columns2.append(sqlalchemy.text(col))
			else:
				columns2.append(col)

		# Make sure code and id column are included, or lots of things will break
		# FixMe: What about tables with composite keys only?
		for required in ('code', 'id'):
			if not any([str(c)==required for c in columns2]):
				columns2.append(sqlalchemy.text(required)
								if qshot.sql.SQA_1_4 else required)

		return columns2  # list[UnaryExpression | InstrumentedAttribute]



def equality(attr, operator, value):
	if isinstance(value, (list, tuple)):
		if len(value) == 1:
			return(
				attr == value[0]
				if operator=='is'
				else attr != value[0]
			)
		else:
			if None in value:
				value2 = [x for x in value if x is not None]
				if len(value2)==1:
					if operator=='is':
						return or_(attr==value2[0], attr==None)
					else:
						return and_(attr!=value2[0], attr!=None)
				else:
					if operator=='is':
						return or_(attr.in_(value2), attr==None)
					else:
						return and_(attr.notin_(value2), attr!=None)

					return or_(
						attr==value if operator=='is'  else attr!=value,
						attr==None
					)

				if operator=='is':
					return
			return(
				attr.in_(value)
				if operator=='is'
				else attr.notin_(value)
			)