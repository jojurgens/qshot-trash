import os
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

import unittest
from qshot.api import find, EntityList
import qshot.sql.model_sqlite as m
from  qshot.sql.helpers import print_query, execute
from  qshot.sql.model_sqlite import Shot, Property, Sequence, Project
from qshot.lib.helpers import assert_raises, run_test

import _setup_testdata
_setup_testdata.create_current_user()

#class test_Model_Note(unittest.TestCase):

PROJ = Project('my_project')
SEQ1 = Sequence('seq1', PROJ)
SHOT1 = Shot('s1', PROJ, sequence=SEQ1)
SHOT2 = Shot('s2', PROJ, sequence=SEQ1)
SHOT3 = Shot('s3', PROJ, sequence=SEQ1)



if __name__=='__main__':
	import datetime as dt
	NOW = dt.datetime.now()
	#asset1 = m.Asset.find_one(m.Asset.id==6658)
	#asset2 = m.Asset.find_one(m.Asset.id==8833)
	schema = get_schema('Asset', asset1.project,
	                    code = '%s/%s/%s' % (asset1.project.code, 'Asset', 'foo'),
	                    datatype = 'datetime',
	                    create_missing = True,
	                    commit = True)

	propt1 = create(asset1, schema, NOW)
	propt2 = create(asset2, schema, NOW)
	print propt1



"""
SHOT1.properties = [
    Property(SHOT1, 'bool', 'yes_no', True),
    Property(SHOT1, 'str', 'things', 'thing1', multi=True)
]
SHOT2.properties = [
    Property(SHOT2, 'bool', 'yes_no', False),
    Property(SHOT2, 'str', 'things', 'thing2', multi=True)
]
SHOT3.properties = [
    Property(SHOT3, 'str', 'foo', 'bar'),
    Property(SHOT3, 'bool', 'yes_no', False),
    Property(SHOT3, 'str', 'things', 'thing2', multi=True)
]

PROJ.add_to_session(commit=True)


# Use api.find to compile the query, but without executing it
entitylist = find('Shot', project_id=PROJ.id)
isinstance(entitylist, EntityList)

# Get the query, so that we can modify it
api_query = entitylist._queryset.query

rel_columns = [Property.code,
               Property.id,
               Property.datatype,
               Property.value]
rel_columns = [x.label('properties__'+x.name) for x in rel_columns]

new_query = api_query.add_columns(*rel_columns).outerjoin(Property)
entitylist._queryset.query = new_query
entitylist.print_query()

result = entitylist.execute_raw()

##for ent in result: # ent=result[0]
##	print ent['code'], ent['properties__code']

def map_value(propty):
	if propty['datatype']=='int':
		propty['value'] = int(propty['value'])
	elif propty['datatype']=='float':
		propty['value'] = float(propty['value'])
	elif propty['datatype']=='bool':
		propty['value'] = propty['value']=='True'
	elif propty['datatype'] in ('date','datetime'):
		raise NotImplementedError('date/daatetime')
	return propty

entity_type = 'Shot'
merged = {}
for ent in result:
	if ent['id'] not in merged:
		merged[ent['id']] = ent

	entry = merged[ent['id']]
	entry.setdefault('_properties', [])
	entry.setdefault('properties', {})

	propty = {}
	for rel_attr in rel_columns:
		main_attr, child_attr = rel_attr.name.split('__')
		propty[child_attr] = ent.pop(rel_attr.name)

	propty = map_value(propty)
	entry['_properties'].append(propty)
	entry['properties'][str(propty['code'])] = propty['value']


assert sorted(merged[SHOT1.id]['_properties']) \
       == [{'code': u'things', 'datatype': u'str', 'id': 2, 'value': u'thing1'},
           {'code': u'yes_no', 'datatype': u'bool', 'id': 1, 'value': True}]
assert merged[SHOT1.id]['properties'] == {'things': u'thing1',
                                          'yes_no': True}


assert sorted(merged[SHOT2.id]['_properties']) \
       == [{'code': u'things', 'datatype': u'str', 'id': 4, 'value': u'thing2'},
           {'code': u'yes_no', 'datatype': u'bool', 'id': 3, 'value': False}]
assert merged[SHOT2.id]['properties'] == {'things': u'thing2',
                                          'yes_no': False}

assert sorted(merged[SHOT3.id]['_properties']) \
       == [{'code': u'foo', 'datatype': u'str', 'id': 5, 'value': u'bar'},
           {'code': u'things', 'datatype': u'str', 'id': 7, 'value': u'thing2'},
           {'code': u'yes_no', 'datatype': u'bool', 'id': 6, 'value': False}]
assert merged[SHOT3.id]['properties'] == {'foo': u'bar',
                                          'things': u'thing2',
                                          'yes_no': False}

"""