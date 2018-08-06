import os
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

import unittest
from qshot.api import find, EntityList
import qshot.sql.model_sqlite as m
from  qshot.sql.helpers import print_query, execute
from  qshot.sql.model_sqlite import Shot, ShotData, Sequence, Project
from qshot.lib.helpers import assert_raises, run_test

import _setup_testdata
_setup_testdata.create_current_user()

#class test_Model_Note(unittest.TestCase):

proj = Project('my_project')
seq = Sequence('seq1', proj)
shot1 = Shot('s1', proj, sequence=seq)
shot2 = Shot('s2', proj, sequence=seq)
shot3 = Shot('s3', proj, sequence=seq)


shot1.properties = [
    ShotData(shot1, 'bool', 'yes_no', True),
    ShotData(shot1, 'str', 'things', 'thing1', multi=True)
]
shot2.properties = [
    ShotData(shot2, 'bool', 'yes_no', False),
    ShotData(shot2, 'str', 'things', 'thing2', multi=True)
]
shot3.properties = [
    ShotData(shot3, 'str', 'foo', 'bar'),
    ShotData(shot3, 'bool', 'yes_no', False),
    ShotData(shot3, 'str', 'things', 'thing2', multi=True)
]

proj.add_to_session(commit=True)


# Use api.find to compile the query, but without executing it
entitylist = find('Shot', project_id=proj.id)
isinstance(entitylist, EntityList)

# Get the query, so that we can modify it
api_query = entitylist._queryset.query

rel_columns = [ShotData.code, ShotData.datatype, ShotData.text_value, ShotData.bool_value]
rel_columns = [x.label('properties__'+x.name) for x in rel_columns]

new_query = api_query.add_columns(*rel_columns).outerjoin(ShotData)
entitylist._queryset.query = new_query
entitylist.print_query()

result = entitylist.execute_raw()

for ent in result: # ent=result[0]
	#if qshot.QGRID_ENTITY: fix later
	ent['entity_type'] = entity_type
	ent['project'] = ProjectCache.get(ent['project_id'])

	for rel in rel_columns: # rel=rel_columns[0]
		main_attr, child_attr = rel.name.split('__')
		ent.setdef
		id_column = ent[rel['labels']['id']]
		if id_column:
			data = {qshot.C.HASH_TYPE: rel['other_table_name']}
			for key, label in rel['labels'].items():
				data[key] = ent.pop(label)
			ent[rel['target_column']] = data

			if (entity_type=='Assetfile'
		        and rel['target_column'] != 'task'):
				# Gallery specific hack. We'll assume that each entity
				# is connected to a Seq, Shot or Asset (or Candidate).
				# Links to tasks are in addition to the main link and
				# not used on the link column
				ent['link'] = data
		else:
			ent[rel['target_column']] = None

res = query.all()
##print res
##data = []
##for rec in res:
##	extracted = rec[0].extract()
##res

##pgroup = PropertyGroup('time_of_day', project=proj)
##props = {
##    'dawn':    Property('dawn', pgroup, 'str'),
##    'morning': Property('dawn', pgroup, 'str'),
##    'noon':    Property('noon', pgroup, 'str'),
##    'afternoon': Property('afternoon', pgroup, 'str'),
##    'evening': Property('evening', pgroup, 'str'),
##    'night':   Property('night', pgroup, 'str')
##}
##
##bgroup = PropertyGroup('has_banana', proj)
##banana = {
##    False, Property('False', bgroup, 'bool'),
##    False, Property('False', bgroup, 'bool'),
##
##shot1.propertys = [props['dawn']]
##shot2.propertys = [props['night']]
##shot1