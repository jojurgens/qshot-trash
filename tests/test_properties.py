# Set up a testing environment that uses an Sqlite database, rather than
# the standard Qshot database. This is so we can create database records
# and do whatever we like without messing up the real database
# Note that this must be done BEFORE importing any qshot scripts

import _qshot_bootstrap
_qshot_bootstrap.setup_test_environment()
# -----------------------------------------------------------------------------

# The rest of the code is the same whether we're running with a test
# database or the real thing

import qshot.api as api
import qshot.sql.model as m
import qshot.api.properties as col

### Create a few entities for testing
PROJECT = api.create_project('my_movie')
SEQ = api.create_sequence('seq1', PROJECT)
SHOTS = [
    api.create_shot('shot1', PROJECT, SEQ),
    api.create_shot('shot2', PROJECT, SEQ),
    api.create_shot('shot3', PROJECT, SEQ)
]

# Create a custom column schema named shading_look. If it already exists,
# the existing schema is returned instead
SCHEMA = col.get_schema(link_type = 'Shot',
                        project = PROJECT,
                        code = 'shading_look',
                        datatype = 'str',
                        name = 'Shading Look',
                        create_missing = True)

# Set values for the custom column on the first two shots
col.set_data(SHOTS[0], SCHEMA, 'dirty')
col.set_data(SHOTS[1], SCHEMA, 'wet')

"""
There are two ways to access custom columns - depending on whether we're using
SqlAlchemy records - with ``qshot.sql.model``, or api.Entity instances.

Here's SqlAlchemy: ::

    >>> SHOTS[0].customcolumns
    [CustomColumn('my_movie/Shot/shading_look'='dirty')]

And here's the api way: ::
"""
shotlist = api.find('Shot', project_id=PROJECT.id)
shotlist.fetch_custom_columns()

for s in shotlist:
	print "%s: '%s'" % (s.code, s.shading_look)


if __name__=='__main__':
	import datetime as dt
	NOW = dt.datetime.now()
	SHOTS = [36674, 36675]

	shot1 = m.Shot.find_one(m.Shot.id==SHOTS[0])
	shot2 = m.Shot.find_one(m.Shot.id==SHOTS[1])
	schema = get_schema('Shot', 'qshot_test_project', code = 'vagina',
	                    #datatype = 'str',
	                    #create_missing = True,
	                    #commit = True)
	                    )

	propt1 = create(shot1, schema, 'strutsekule-2392029')
	propt2 = create(shot2, schema, 'voldelig_sperm-6454')
	propt2.commit()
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