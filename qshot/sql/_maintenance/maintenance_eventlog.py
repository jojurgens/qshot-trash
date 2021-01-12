def set_attribute_ids():
	from qshot.sql.events_record import ATTRIBUTE_KEYS
	for col, num in ATTRIBUTE_KEYS.items():
		print("UPDATE eventlog SET attribute_id=%i where attribute_id IS NULL and attribute_name='%s';"
			  % (num, col))
set_attribute_ids()
##from qshot.sql.schema import SCHEMA
##from qshot.sql.model import *
###from qshot.sql.helpers import execute
##
##columns_w_default = {}
##for table, tableschema in SCHEMA.items():
##	#columns_w_default = dict((col, colschema)
##	#						 for col, 'colschema in tableschema.items()
##	#						 if colschema['default'] is not None)
##	##print(table+' '.join(sorted(columns_w_default.keys())))
##	for col, colschema in tableschema.items():
##		if colschema['default'] is not None:
##			columns_w_default[(table, col)] = colschema['default']
##
##for (table, col) in sorted(columns_w_default):
##	if columns_w_default[(table, col)] not in ('', 0):
##		print(("SELECT description FROM EventLog"
##			  " WHERE table_id=%i"
##			  " AND attribute_name='%s'"
##			  " AND old_value IS NULL and new_value='%s';")
##			  % (TABLE_IDS[table], col, columns_w_default[(table, col)]))
##
##
###print('UPDATE EventLog SET table_id=%i WHERE table_id IS NULL AND entity_type="%s";' % (TABLE_IDS[table], table))