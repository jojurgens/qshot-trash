from __future__ import print_function
from qshot.sql.schema import SCHEMA
from qshot.qsix import basestring

def set_column_defaults(table):
	if isinstance(table, basestring):
		table = SCHEMA[table]

	for col, coldata in SCHEMA[table].items():
		if coldata['type'] in ('Unicode', 'String', 'VARCHAR', 'Text'):
			if coldata.get('default')=='':
				print("UPDATE `{table}` SET `{col}`='' WHERE `{col}` IS NULL; # {typ}"
			          .format(table=table, col=col, typ=coldata['type']))

		elif coldata.get('default') is not None:
			print("UPDATE `{table}` SET `{col}`={value} WHERE `{col}` IS NULL; # {typ}"
		          .format(table=table, col=col, value=coldata['default'], typ=coldata['type']))

if __name__=='__main__':
	for table in sorted(SCHEMA.keys()):
		set_schema_defaults(table)