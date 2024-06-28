import os, imp, time, pprint
import datetime as dt

if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x]))

import qshot
from qshot import Path
import qshot.sql.model as m
from qshot.sql.util.introspect import get_table_metadata, cleanup

TEMPLATE = """
# Run qshot.sql.util.write_schema to update this file
# Auto generated on {date}
# qshot {version}

from qshot import sdict

class Schema(sdict):
	def __init__(self, tablename, data):
		self.__dict__ = data.copy()
		self.__tablename__ = tablename

	def __repr__(self):
		return "<Schema '%s' (%i columns)>" % (self.__tablename__, len(self.keys()))

	def keys(self, lowercase=True):
		keys = super(Schema, self).keys()
		return [k for k in keys if k != '__tablename__']

SCHEMA = {schema_data}

# We don't save default data to schema.py, in order to save some space
# Restore any keys that have been removed
def restore_attrs(schema):
	for typ, columns in schema.items():
		for name, data in columns.items():
			if 'nullable' not in data:
				data['nullable'] = True

			if data.get('relationship'):
				for k in [
					'back_populates',
					'backref',
					'primaryjoin',
					'secondary'
				]:
					if k not in data['relationship']:
						data['relationship'][k] = None
			else:
				data['relationship'] = None
				data['relationship_type'] = None
			for k in ['column_info', 'default', 'length']:
				if k not in data:
					data[k] = None
	return schema
restore_attrs(SCHEMA)


if __name__ == '__main__':
	import sys
	def print_schema(name, schema):
		from qshot.lib.prettytable import PrettyTable
		headers = 'name type length uselist secondary primaryjoin doc'.split(' ')
		tbl = PrettyTable(headers)
		tbl.sortby = "name"
		for h in headers:
			tbl.align[h] = 'l'
		tbl.align['length'] = 'r'

		for entry in schema.values():
			rowdata = dict((k, entry.get(k) or '') for k in ('name', 'type', 'length', 'info'))
			if entry['relationship']:
				rowdata['uselist'] = entry['relationship']['uselist']
				if entry['relationship_type']=='m2m':
					pjoin = entry['relationship']['primaryjoin2']
				else:
					pjoin = entry['relationship']['primaryjoin']
				rowdata['primaryjoin'] = '%s.%s  %s.%s' % (
					     pjoin[0][0],  pjoin[0][1],  pjoin[1][0],  pjoin[1][1]
					)
				rowdata['secondary'] = entry['relationship']['secondary'] or ''
			row = [rowdata.get(k, '') for k in headers]
			tbl.add_row(row)
		print(name.upper())
		print(tbl)

	if len(sys.argv)>1:
		print_schema(sys.argv[1], SCHEMA[sys.argv[1].capitalize()])
	else:
		for k in sorted(SCHEMA.keys()):
			print_schema(k, SCHEMA[k])
""".strip()



def main():
	# Initiate database connection first, for more precise timing data
	m.Shot.find_by(id=0)

	tm = time.time()
	get_table_metadata(m.Shot)
	print('Introspected single table in {:3f}'.format(time.time()-tm))

	tm = time.time()
	data = {}
	for t in sorted(m.TABLES):
		if t == 'Recipient':
			continue
		if 1:
			entry = get_table_metadata(m.TABLES[t])
			data[t] = cleanup(entry)
	print('Introspected {} tables: {:.3f}s'.format(len(m.TABLES), time.time()-tm))

	tm = time.time()
	text = TEMPLATE.format(
		schema_data = pprint.pformat(data),
		date = dt.datetime.fromtimestamp(tm).strftime('%B %d, %Y %H:%M:%S'),
		version = qshot.__version__,
	).replace('\r', '\n')#.replace('\r\n', '\n').replace('\n\r', '\r')

	schemafile = Path(Path(__file__).up(2), 'schema.py')
	schemafile.write(text, linesep='\n')
	print('Wrote schema in {:.3f}s'.format(time.time()-tm))

if __name__=='__main__':
	main()
