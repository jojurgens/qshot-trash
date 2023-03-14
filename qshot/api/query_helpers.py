from __future__ import print_function, absolute_import
from qshot.qsix import basestring

import sqlalchemy
import qshot
from . import _base

def order_by(table, *column_entries):
	"""
	Add an ``ORDER BY`` clause to the query.

	``column_entries`` may be a list of
	``InstrumentedAttribute`` instances - eg ``[table.column1,
	table.column2.asc()]``, column names or tuples of column names and sort
	direction.

	Any of the following arguments are valid: ::

	   order_by(<table>, 'code', 'asc')
	   order_by(<table>, 'seqname', 'shotname')
	   order_by(<table>, ('seqname', 'asc'), 'shotname')
	   order_by(<table>, (Version.seqname, 'asc'), 'shotname')
	   order_by(<table>, (Version.seqname.asc(), ('shotname', 'desc')
	"""
	table = _base.resolve_table(table)
	cols = []
	if (isinstance(column_entries, (list, tuple))
		and len(column_entries)==2
		and isinstance(column_entries[1], basestring)
		and column_entries[1].lower() in ('asc', 'desc')):
		column_entries = [column_entries]

	for entry in column_entries:
		if isinstance(entry, (list, tuple)):
			assert len(entry)==2
			column, order = entry
		else:
			column, order = entry, ''

		if isinstance(column, sqlalchemy.sql.elements.UnaryExpression):
			if order:
				raise qshot.exc.FilterError("Don't be silly")
			attr = column
		elif isinstance(column, sqlalchemy.orm.attributes.InstrumentedAttribute):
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
			raise qshot.exc.FilterError("Expected 'asc' or 'desc'")
		cols.append(attr)
	return cols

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
		return columns2