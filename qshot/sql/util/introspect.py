import time
import qshot.sql.model as m
from sqlalchemy import inspect
import sqlalchemy.sql.schema
from sqlalchemy.orm import class_mapper, ColumnProperty, RelationshipProperty

def get_column_metadata(class_, colname, detailed=True):
	'''Returns dict with various info about a column.
	Adapted from http://stackoverflow.com/a/6040291/378409 ::

	    >>> get_column_metadata(m.Asset, 'code', False)
	    {'name': 'code', 'type': 'String'}
	    ...
	    >>> get_column_metadata(m.Asset, 'code')
	    {'collection': None,
	     'default': None,
	     'many_to_many': False,
	     'name': 'code',
	     'nullable': True,
	     'primaryjoin': {},
	     'type': 'String',
	     'uselist': False}
	    ...
	    >>> get_column_metadata(m.Asset, 'shots', False)
	    {'name': 'shots',
	     'primaryjoin': ['Asset.id', 'x_Shot_Asset.Asset_id'],
	     'type': 'many_to_many'}
	    ...
	    >>> get_column_metadata(m.Asset, 'project', False)
	    {'name': 'project',
	     'primaryjoin': ['Asset.project_id', 'Project.id'],
	     'type': 'one_to_many'}

	'''
	def _get_column_metadata(class_, colname):
		prop = class_mapper(class_).get_property(colname)
		name = prop.key
		m2m = False
		default = None
		nullable = None
		uselist = False
		collection = None
		proptype = type(prop)
		primaryjoin_str = ''
		relationship = {}

		if proptype is ColumnProperty:
			coltype = type(prop.columns[0].type).__name__
			default = prop.columns[0].default # this failed for a while. Then it didn't

			if default:
				#if isinstance(default.arg, int)
				default = default.arg
##				else:
##					default = default.arg(None)

			"""try:
				default = prop.columns[0].default
			except AttributeError:
				default = None
			else:
				if default is not None:
					if isinstance(default.arg, int):
						default = default.arg
					else:
						default = default.arg(None)
			"""
			nullable = prop.columns[0].nullable

		elif proptype is RelationshipProperty:
			coltype = RelationshipProperty.__name__
			m2m = prop.secondary is not None

			"""
			Appearently RelationshipProperty.local_side changed to local_columns
			somwhere between sqlalchemy 0.7 and 0.9 (no idea about 0.8).
			We expect to get
			   OrderedSet([Column('id', Integer(), table=<Asset>, primary_key=True, nullable=False),
			               Column('id', Integer(), table=<Sequence>, primary_key=True, nullable=False)])
			"""
			try:
				nullable = prop.local_side[0].nullable
			except:
				# not sure we're getting the right one here, or if we even need it
				nullable = list(prop.local_columns)[0].nullable

			uselist = prop.uselist

			#children = prop.primaryjoin.get_children(){
			primary_join_first, primary_join_second = \
			    _get_primary_join_both_sides(class_.__tablename__, prop)

			primaryjoin_str = '%s.%s>%s.%s' % (primary_join_first[0], primary_join_first[1],
			                                   primary_join_second[0], primary_join_second[1])

			relationship = {
				'primaryjoin': [primary_join_first, primary_join_second],
				'_primaryjoin': str(primaryjoin_str),
				'backref': None,
				'back_populates': str(prop.back_populates) if prop.back_populates else None,
				'secondary': str(prop.secondary) if prop.secondary is not None else None
			}
			if isinstance(prop.backref, tuple):
				relationship['backref'] = prop.backref[0]
			elif prop.backref:
				relationship['backref'] = prop.backref

			if prop.collection_class is not None:
				collection = type(prop.collection_class()).__name__
			else:
				collection = "list"
		else:
			return None

		info = {'type':        coltype,
	            'name':        str(name),
	            'default':     default,
	            'many_to_many':m2m,
	            'relationship':relationship,
	            'primaryjoin': primaryjoin_str,
	            'doc':         prop.__doc__,
	            'nullable':    nullable,
	            'uselist':     uselist,

	            'collection':  collection}
		if coltype != 'RelationshipProperty':
			info['info'] = prop.columns[0].info
			try:
				info['length'] = prop.columns[0].type.length
			except:
				info['length'] = None
		else:
			info.update({'info':{}, 'length': None})

		return info

	#prop = class_mapper(class_).get_property(colname)
	md = _get_column_metadata(class_, colname)
	if md is None:
		raise ValueError("Not a column name: %r." % (colname,))
	return md

def _get_primary_join_both_sides(this_side_tablename, prop):
	primaryjoin = prop.primaryjoin.get_children()
	assert len(primaryjoin) == 2

	if primaryjoin[0].table.key == this_side_tablename:
		primary_join_first = [primaryjoin[0].table.key, primaryjoin[0].key]
	else:
		primary_join_first= [primaryjoin[1].table.key, primaryjoin[1].key]

	if primaryjoin[1].table.key == this_side_tablename:
		primary_join_second = [primaryjoin[0].table.key, primaryjoin[0].key]
	else:
		primary_join_second = [primaryjoin[1].table.key, primaryjoin[1].key]
	return primary_join_first, primary_join_second

def get_table_metadata(table, detailed=True):
	result = {}
	for column_name in table.columns():
		result[column_name] = get_column_metadata(table, column_name, detailed)
	return result



"""
# attrs - a namespace of all mapped attributes. The attributes themselves are
# instances of MapperProperty, which contain additional attributes that can
# lead to the mapped SQL expression or column, if applicable.
attrs = mapper.attrs

# column_attrs - the mapped attribute namespace limited to column and SQL
# expression attributes. You might want to use Mapper.columns to get at the
# Column objects directly.
column_attrs = mapper.column_attrs

# relationships - namespace of all RelationshipProperty attributes.
relationships = mapper.relationships

# all_orm_descriptors - namespace of all mapped attributes, plus user-defined
# attributes defined using systems such as hybrid_property, AssociationProxy
# and others.
all_orm_descriptors = mapper.all_orm_descriptors

# columns - A namespace of Column objects and other named SQL expressions
# associated with the mapping.
columns = mapper.all_orm_descriptors

# mapped_table - The Table or other selectable to which this mapper is mapped.
mapped_table = mapper.mapped_table

# local_table - The Table that is "local" to this mapper; this differs
# from Mapper.mapped_table in the case of a mapper mapped using inheritance
# to a composed selectable.
local_table = mapper.local_table
"""
def table(schema):
	from qshot.lib.prettytable import PrettyTable
	headers = 'name type default length info uselist collection many_to_many primaryjoin nullable'.split(' ')
	tbl = PrettyTable(headers)
	tbl.sortby = "name"
	for h in headers:
		tbl.align[h] = 'l'
	tbl.align['length'] = 'r'

	for x in schema.values():
		row = [x[k] for k in headers]
		for i, c in enumerate(row):
			if c in (None,{},False):
				row[i] = ''
			if c is True:
				row[i] = 'x'
			if c=='RelationshipProperty':
				row[i] = 'Relationship'
		tbl.add_row(row)
	print(tbl)
##	x.reversesort = True
##	x.int_format["Area"] = "04d"
##	x.float_format = "6.1f"
##	x.align["City name"] = "l" # Left align city names
##	x.add_row(["Adelaide", 1295, 1158259, 600.5])
##	x.add_row(["Brisbane", 5905, 1857594, 1146.4])
##	x.add_row(["Darwin", 112, 120900, 1714.7])
##	x.add_row(["Hobart", 1357, 205556, 619.5])
##	x.add_row(["Sydney", 2058, 4336374, 1214.8])
##	x.add_row(["Melbourne", 1566, 3806092, 646.9])
##	x.add_row(["Perth", 5386, 1554769, 869.4])

def cleanup(data):
	for col,entry in data.items():
		#if entry['doc'].startswith('Describes an object attribute that corresponds'):
		del(entry['doc'])
		if entry['info'] == {}:
			del(entry['info'])
		if entry['nullable'] is True:
			del(entry['nullable'])
		if entry['many_to_many'] is False:
			del(entry['many_to_many'])
		if entry['uselist'] is False:
			del(entry['uselist'])
		if not entry['relationship']:
			del(entry['relationship'])
		if not entry['primaryjoin']:
			if entry['type'] == 'RelationshipProperty':
				entry
		else:
			for k,v in entry['relationship'].items():
				if v is None:
					del(entry['relationship'][k])
		del(entry['primaryjoin'])

		for k,v in entry.items():
			if v is None:
				del(entry[k])
	return data

if __name__=='__main__':
	import qshot.sql.model as m
	tm = time.time()
	asset = get_table_metadata(m.Asset)
	print 'introspect Asset', round(time.time()-tm, 3)
	#table(asset)
	data = {}
	for t in sorted(m.TABLES):
		if t == 'Recipient':
			continue
		if 1:
			entry = get_table_metadata(m.TABLES[t])
			data[t] = cleanup(entry)
	import pprint
	from qshot import Path
	text = ('# Run qshot.sql.util.introspect to update this file\n\n' +\
	        'SCHEMA = ' +\
	        pprint.pformat(data) +\
"""\n
if __name__ == '__main__':
	import sys
	def print_schema(schema):
		from qshot.lib.prettytable import PrettyTable
		headers = 'name type length info uselist collection many_to_many primaryjoin'.split(' ')
		tbl = PrettyTable(headers)
		tbl.sortby = "name"
		for h in headers:
			tbl.align[h] = 'l'
		tbl.align['length'] = 'r'

		for x in schema.values():
			row = [x.get(k, '') for k in headers[:-1]]
			for i, c in enumerate(row):
				if c in (None,{},False):
					row[i] = ''
				if c is True:
					row[i] = 'x'
				if c=='RelationshipProperty':
					row[i] = 'Relationship'
			if x['type'] == 'RelationshipProperty':
				row.append(x['relationship']['primaryjoin'])
			else:
				row.append('')

			tbl.add_row(row)
		print(tbl)
	if len(sys.argv)>1:
		print_schema(SCHEMA[sys.argv[1]])
	else:
		for k in sorted(SCHEMA.keys()):
			print_schema(SCHEMA[k])""")
	print Path(Path(__file__).up(2), 'schema.py').write(text)
##	shot = get_table_metadata(m.Shot)
##	task = get_table_metadata(m.Task)

##		import pprint
##		print pprint.pformat(get_column_metadata(m.Asset, 'code'))
##		print pprint.pformat(get_column_metadata(m.Asset, 'code', True))
##		print pprint.pformat(get_column_metadata(m.Asset, 'shots'))
##		print pprint.pformat(get_column_metadata(m.Asset, 'project'))
##		c
##
