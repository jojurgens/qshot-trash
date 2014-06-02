##from qshot import Path
##fitte = Path(r"C:\Users\joju\Desktop\solan_hugo_local.csv").read()
##fitte = fitte.split('\n')
##headers =

import MySQLdb
import MySQLdb.cursors
db = MySQLdb.connect(host="localhost", port=3307, user="root", passwd="a", db="qshot3",
                     cursorclass=MySQLdb.cursors.DictCursor)
cursor = db.cursor()
sSKIIP_PROJECT = "projectname!='solan2' AND "
DAY = "created_at > '2014-05-01 00:00:00'"
#DAY = "created_at > '2014-05-02 00:00:00' AND created_at < '2014-05-02 23:59:59'"
cursor.execute("""SELECT * FROM eventlog
WHERE USER!='jo'
AND (entity_name NOT LIKE 'q002.0_%' AND projectname!='knustsen')
AND  {DAY}
AND entity_type = 'Shot'
ORDER BY ID DESC""".format(**locals()))
events = cursor.fetchall()

CHANGES = {}
for row in events:
	key = row['entity_id'], row['entity_type'], row['attribute_name']
	if key in CHANGES:
		continue
	else:
		new_value = row['new_value']
		if new_value:
			new_value = new_value.replace("'",'')
		CHANGES[key] =  row['entity_name'], new_value, row['old_value'], row

# ------------------------------------------------------------------------------
# set sys.path
import os, sys, imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import qshot
qshot.LoggedInUser.set_user('qshot repair')
import qshot.sql.model as m
i = 0
CHANGES2 = {}
for key in sorted(CHANGES.keys()):
	(entity_id, entity_type, attribute_name) = key
	entity_name, new_value, old_value, event = CHANGES[key]
	table = m.TABLES[entity_type]
	record = table.find_one(table.id==entity_id)

	if getattr(record, attribute_name) == new_value:
		continue

	DO_THING =  (entity_id, entity_type, attribute_name), entity_name, new_value, old_value
	CHANGES2[key] =  entity_name, new_value, old_value
	i += 1

CHANGES

for key in sorted(CHANGES2.keys()):
	(entity_id, entity_type, attribute_name) = key
	entity_name, new_value, old_value = CHANGES2[key]
	table = m.TABLES[entity_type]
	record = table.find_one(table.id==entity_id)

	if getattr(record, attribute_name) == new_value:
		continue
	setattr(record, attribute_name, new_value)

record.commit()
CHANGES