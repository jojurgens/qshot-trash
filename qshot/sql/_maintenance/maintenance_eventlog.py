from __future__ import print_function
from qshot.sql.schema import SCHEMA
from qshot.sql.model import *
from qshot.sql.config import TABLE_IDS, ATTRIBUTE_KEYS

def update_table_ids():
	table_ids = []
	for table_name in sorted(TABLE_IDS):
		table_id = TABLE_IDS[table_name]
		if table_id in table_ids:
			print('DUPLICATED: %s' % table_name)
		table_ids.append(table_id)
		print("UPDATE EventLog SET table_id={table_id}"
			  " WHERE entity_type='{table_name}'"
			  " AND (table_id IS NULL OR table_id!={table_id});"
			  .format(**locals()))

def update_column_ids():
	attribute_ids = []
	for attribute_name in sorted(ATTRIBUTE_KEYS):
		attribute_id = ATTRIBUTE_KEYS[attribute_name]
		if attribute_id in attribute_ids:
			print('DUPLICATED: %s/%i' % (attribute_name, attribute_id))
		attribute_ids.append(attribute_id)
		print("UPDATE EventLog SET attribute_id={attribute_id}"
			  " WHERE attribute_name='{attribute_name}'"
			  " AND (attribute_id IS NULL OR attribute_id!={attribute_id});"
			  .format(**locals()))
		#  attribute_id IS NULL AND
		#from qshot.sql.helpers import execute
	assert len(attribute_ids) == len(ATTRIBUTE_KEYS)

if __name__=='__main__':
	update_table_ids()

# not sure what this does:
"""
columns_w_default = {}
for table, tableschema in SCHEMA.items():
	#columns_w_default = dict((col, colschema)
	#						 for col, 'colschema in tableschema.items()
	#						 if colschema['default'] is not None)
	##print(table+' '.join(sorted(columns_w_default.keys())))
	for col, colschema in tableschema.items():
		if colschema['default'] is not None:
			columns_w_default[(table, col)] = colschema['default']

for (table, col) in sorted(columns_w_default):
	if columns_w_default[(table, col)] not in ('', 0):
		print(("SELECT description FROM EventLog"
			  " WHERE table_id=%i"
			  " AND attribute_name='%s'"
			  " AND old_value IS NULL and new_value='%s';")
			  % (TABLE_IDS[table], col, columns_w_default[(table, col)]))
"""

"""
# what     name      value
table_id   Sequence  1
column_id     code      1


select e.id,
       e.old_value,
       e.new_value,
       t.attr
JOIN foo as t1 on e.table_id=t1.value and t1.what='table_id' and t1.name='sequence'
JOIN foo as t2 on e.attribute_id=t1.value and t1.what='column_id' and t1.name='code'
"""

# table    column         code   name           icon
# project  project_type   sm      Stop Motion   sm.png